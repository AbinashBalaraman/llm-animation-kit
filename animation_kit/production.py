"""Recoverable local production orchestration. The normal Tools gates remain authoritative."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from .contracts import KitError, read_json, require_valid
from .direction import as_markdown
from .render import artifact_valid, engine_fingerprint, ffmpeg_path, file_hash
from .store import atomic_json, digest
from .story_review import QUALITY_DIMENSIONS
from .tools import Tools

RUN = "production-run.json"


def checked(response):
    if not response["ok"]:
        e=response["error"]
        raise KitError(e["code"], e["message"], e.get("pointer",""), e.get("repair_hint",""))
    return response["result"]


@contextmanager
def locked(path):
    """Serialize CLI lifecycle updates separately from the engine's project write lock."""
    path.mkdir(parents=True,exist_ok=True)
    lock=path/".production-lock"
    try:
        stream=lock.open("x")
    except FileExistsError as exc:
        raise KitError("production_busy","Another production command is running; check the lock PID before retrying.") from exc
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        lock.unlink(missing_ok=True)


def step(api,run,tool,**arguments):
    return checked(checked(api.call("workflow_step",{
        "workflow_id":run["workflow_id"],"tool":tool,"arguments":arguments}))["response"])


def binding(run):
    return {"project_id":run["project_id"],"revision":run["revision"],"scene_hash":run["scene_hash"],
            "preview_job_id":run["preview"]["job_id"],"video_sha256":run["preview"]["artifacts"]["video.mp4"]}


def review_draft(scene,run):
    return {"source":binding(run), "review":{
        "accepted":False, "reviewer":None, "playback_reviewed":False, "notes":"",
        "coverage":[{"requirement_id":r["id"],"status":"unreviewed","frames":[],"observation":""}
                    for r in scene["brief"]["requirements"]],
        "quality":[{"dimension":d,"status":"unreviewed","frames":[],"observation":""}
                   for d in QUALITY_DIMENSIONS]}}


def current(api,run):
    snap=api.store.load(run["project_id"])
    if (snap["revision"],snap["scene_hash"]) != (run["revision"],run["scene_hash"]):
        raise KitError("stale_run","The checkpoint does not match the current project revision; do not submit this review.")
    return snap


def read_run(path):
    run=read_json(path)
    api=Tools(run["workspace"]); project=api.store.project(run["project_id"])
    if (project/RUN).resolve()!=Path(path).resolve():
        raise KitError("wrong_run_path","Open the original run file inside its project, not a copied checkpoint.")
    if run.get("version")!=1:
        raise KitError("legacy_run","For a v0.3 run, use production prepare with the original workspace, project ID and unchanged scene to migrate an active preview.")
    return api,project


def prepare(workspace,project_id,scene,*,revise=False):
    require_valid(scene)
    if scene.get("schema_version")!="kit.story/2.0":
        raise KitError("story_required","Production requires an authored v2 story.")
    Tools._require_plan(scene)
    api=Tools(workspace); project=api.store.project(project_id); path=project/RUN
    target=digest(scene)
    with locked(project):
        if path.exists():
            run=read_json(path)
            if "version" not in run and "preview" in run:
                # A v0.3 checkpoint can be adopted only from verified, active history.
                wf=read_json(api.store.project("workflow-"+run["workflow_id"])/"workflow.json")
                preview=run["preview"]; snap=api.store.load(project_id)
                recorded=any(h["tool"]=="preview" and h["arguments"].get("project_id")==project_id
                             and h["response"]["ok"] and h["response"]["result"]["job_id"]==preview["job_id"]
                             for h in wf["history"])
                if not (run["project_id"]==project_id and Path(run["workspace"]).resolve()==api.store.root
                        and wf["status"]=="active" and wf["purpose"]=="production" and recorded
                        and wf["brief"]==scene["brief"]["prompt"] and target==snap["scene_hash"]==preview["scene_hash"]
                        and snap["revision"]==preview["revision"]):
                    raise KitError("legacy_run","Cannot migrate a closed or mismatched v0.3 run; use a new project ID.")
                run={"version":1,"workspace":str(api.store.root),"project_id":project_id,"workflow_id":wf["workflow_id"],
                     "brief":wf["brief"],"stage":"preparing","prior_revision":None,
                     "revision":snap["revision"],"scene_hash":target}
                atomic_json(path,run)
            if run.get("version")!=1:
                raise KitError("legacy_run","Unsupported run version; the original file was not modified.")
            if run["brief"]!=scene["brief"]["prompt"]:
                raise KitError("brief_mismatch","Keep the original brief or start a new project.")
            if run["scene_hash"]!=target:
                if not revise:
                    raise KitError("revision_required","The authored source changed. Use production revise --run RUN --scene SOURCE.")
                if run["stage"]=="complete":
                    raise KitError("workflow_closed","The production is complete. Start a new project for a different edition.")
                current(api,run)
                run={k:run[k] for k in ("version","workspace","project_id","workflow_id","brief","revision","scene_hash")}
                run.update(stage="preparing",prior_revision=run["revision"],revision=run["revision"]+1,scene_hash=target)
                atomic_json(path,run)
        else:
            if revise or (project/"current.json").exists():
                raise KitError("unowned_project","Cannot take over an existing project or revise without its run.")
            wf=checked(api.call("start_workflow",{"brief":scene["brief"]["prompt"],"max_calls":50,"max_previews":12}))
            run={"version":1,"workspace":str(api.store.root),"project_id":project_id,
                 "workflow_id":wf["workflow_id"],"brief":scene["brief"]["prompt"],"stage":"preparing",
                 "prior_revision":None,"revision":0,"scene_hash":target}
            atomic_json(path,run)
        if run["stage"]!="preparing":
            current(api,run)
            if run["stage"]=="complete": return run
            if run["preview"]["engine_hash"]==engine_fingerprint(ffmpeg_path()[1]):
                try:
                    job=run["preview"]["job_id"]
                    api.inspect_artifact(project_id,job)
                    folder=project/"renders"/job
                    frames=read_json(folder/"manifest.json")["frames"]
                    if all(artifact_valid(folder/"frames"/f"{i:06d}.png",frames.get(f"{i:06d}.png",""))
                           for i in range(scene["frames"])) and Path(run["storyboard"]).is_file() and Path(run["draft"]).is_file():
                        return run
                except KitError as exc:
                    if exc.code not in ("corrupt_artifact","corrupt_frame","missing_job"): raise
            # Stale engine: never carry a draft or verdict across renderers.
            for key in ("preview","accepted_review","final","draft","review_hash","output"):
                run.pop(key,None)
            run.update(stage="preparing")
            atomic_json(path,run)
        planned=step(api,run,"plan_story",plan=scene["direction"])
        if not planned["ready_for_storyboard"]:
            raise KitError("invalid_plan",str(planned["issues"]))
        if not (project/"current.json").exists():
            if run["revision"]!=0: raise KitError("missing_snapshot","Cannot resume: project snapshot is missing.")
            step(api,run,"create_project",project_id=project_id,scene=scene)
        else:
            snap=api.store.load(project_id)
            if snap["revision"]==run["prior_revision"]:
                step(api,run,"apply_revision",project_id=project_id,expected_revision=run["prior_revision"],
                     operations=[{"type":"replace_story","story":scene}])
        current(api,run)
        diagnostic=step(api,run,"check_story",project_id=project_id)
        if not diagnostic["passed"]:
            raise KitError("invisible_evidence","Fix the failing story beats, then run production revise: "+str(diagnostic["checks"]))
        board=step(api,run,"preview_frames",project_id=project_id)
        preview=step(api,run,"preview",project_id=project_id)
        run.update(stage="needs_review",storyboard=board["image_path"],preview=preview)
        draft=project/f"review-draft-r{run['revision']}-{preview['job_id']}.json"
        if not draft.exists(): atomic_json(draft,review_draft(scene,run))
        run["draft"]=str(draft)
        atomic_json(path,run)
        return run


def portable_export(api,run,output):
    """Stage the complete delivery on the destination filesystem; never merge directories."""
    final=run["final"]; project=run["project_id"]
    verified=api.inspect_artifact(project,final["job_id"])
    manifest=verified["manifest"]
    if (manifest["profile"],manifest["scene_hash"],manifest["artifacts"])!=("final",run["scene_hash"],final["artifacts"]):
        raise KitError("stale_export","The final artifact no longer matches the verified production.")
    destination=Path(output).absolute()
    if destination.is_symlink(): raise KitError("output_exists","Choose a new directory, not a symlink.")
    # Refuse any destination inside the live store. A delivery must be portable.
    if destination.resolve().is_relative_to(api.store.root):
        raise KitError("output_in_workspace","Choose a delivery directory outside the production workspace.")
    destination.parent.mkdir(parents=True,exist_ok=True)
    folder=Path(verified["source_path"]).parent
    with TemporaryDirectory(prefix=".animation-export-",dir=destination.parent) as tmp:
        stage=Path(tmp)/"delivery"; stage.mkdir()
        files={name:sha for name,sha in manifest["artifacts"].items() if name!="trace.json"}
        for name,sha in files.items():
            shutil.copyfile(folder/name,stage/name)
            if file_hash(stage/name)!=sha: raise KitError("copy_mismatch","A copied output failed verification: "+name)
        review=run["accepted_review"]; plan=read_json(stage/"scene.json")["direction"]
        atomic_json(stage/"review.json",review); atomic_json(stage/"direction.json",plan)
        (stage/"story.md").write_text(as_markdown(plan),encoding="utf-8",newline="\n")
        for name in ("review.json","direction.json","story.md"): files[name]=file_hash(stage/name)
        portable={k:manifest[k] for k in ("status","backend","job_id","revision","scene_hash","engine_hash","profile","width","height","fps","frame_count","decoded_frame_count")}
        portable.update(artifacts=files,review_scope="playback" if review["playback_reviewed"] else "sampled_frames")
        atomic_json(stage/"manifest.json",portable)
        if destination.exists():
            same=(destination.is_dir() and {f.name for f in destination.iterdir()}=={*files,"manifest.json"} and
                  all(not (destination/n).is_symlink() and (destination/n).is_file() and
                      file_hash(destination/n)==file_hash(stage/n) for n in (*files,"manifest.json")))
            if not same: raise KitError("output_exists","The output already exists and differs. Choose a new directory; nothing was overwritten.")
        else: stage.rename(destination)
    return str(destination/"video.mp4")


def deliver(path,output,submission=None):
    api,project=read_run(path)
    with locked(project):
        run=read_json(path)
        current(api,run)
        if not run.get("preview"): raise KitError("preview_required","Prepare a preview before finishing.")
        if submission is not None:
            if submission.get("source")!=binding(run): raise KitError("stale_review","Use the draft bound to this preview and revision.")
            payload=submission.get("review",{}); h=digest(payload)
            if run.get("review_hash")!=h:
                if run["stage"]=="complete": raise KitError("workflow_closed","This delivery is complete; use export to copy it.")
                identity={"project_id":run["project_id"],"expected_revision":run["revision"],"preview_job_id":run["preview"]["job_id"]}
                review=step(api,run,"review_story",**(payload|identity))
                run.pop("final",None); run.pop("accepted_review",None)
                run.update(stage="needs_revision",review_hash=h)
                if review["accepted"]: run.update(stage="accepted",accepted_review=review)
                atomic_json(path,run)
        if "accepted_review" not in run:
            raise KitError("review_required","No accepted review for this preview. Inspect it and finish, or revise the source.")
        if not run.get("final"):
            if submission is None: raise KitError("final_required","Finish the accepted review before exporting.")
            run.update(final=step(api,run,"render_final",project_id=run["project_id"]),stage="ready_to_export")
            atomic_json(path,run)
        video=portable_export(api,run,output)
        if run["stage"]!="complete":
            wf=read_json(api.store.project("workflow-"+run["workflow_id"])/"workflow.json")
            if wf["status"]!="complete":
                checked(api.call("finish_workflow",{"workflow_id":run["workflow_id"],"outcome":"complete",
                    "summary":"Exported verified package after an explicit review ("+("playback" if run["accepted_review"]["playback_reviewed"] else "sampled frames only")+")."}))
            run.update(stage="complete",output=video); atomic_json(path,run)
        return video
