"""Exercise production across boundaries instead of simulating an approved renderer."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from animation_kit.contracts import KitError, read_json
from animation_kit.production import RUN, binding, deliver, prepare
from animation_kit.render import file_hash
from animation_kit.tools import Tools
from test_story import tiny_story, test_quality


class ProductionTests(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.root=Path(d.name); self.ws=self.root/"studio"
        self.source=tiny_story(); self.path=self.ws/"project"/RUN
        self.out=self.root/"export"
    def make(self,s=None,**kw):
        return prepare(self.ws,"project",s if s is not None else self.source,**kw)
    def review(self,state):
        return {"source":binding(state),"review":{"accepted":True,"reviewer":"model",
                "notes":"Mechanical integration fixture only, not a human review.",
                "playback_reviewed":False,"quality":test_quality(),
                "coverage":[{"requirement_id":"satellite","status":"pass","frames":[0,11],
                             "observation":"Mechanical test fixture with a rotating orange panel."}]}}
    def assert_code(self,code,func,*args,**kwargs):
        with self.assertRaises(KitError) as e: func(*args,**kwargs)
        self.assertEqual(e.exception.code,code)
    def workflow(self,state):
        return read_json(self.ws/("workflow-"+state["workflow_id"])/"workflow.json")

    def test_preparation_is_repeatable_and_unfilled_draft_is_not_approval(self):
        first=self.make(); calls=self.workflow(first)["calls"]
        self.assertEqual(self.make(),first)
        self.assertEqual(self.workflow(first)["calls"],calls)
        self.assert_code("tool_arguments",deliver,self.path,self.out,read_json(first["draft"]))
        self.assertFalse(self.out.exists())
        self.assert_code("review_required",deliver,self.path,self.out)
        self.assertEqual(read_json(self.path)["stage"],"needs_review")

    def test_resume_after_render_failure_retains_workflow_and_revision(self):
        with patch.object(Tools,"preview",side_effect=KitError("encode_failed","Injected encode failure")):
            self.assert_code("encode_failed",self.make)
        pending=read_json(self.path)
        self.assertEqual(pending["stage"],"preparing")
        resumed=self.make()
        self.assertEqual((resumed["workflow_id"],resumed["revision"]),(pending["workflow_id"],0))
        self.assertEqual(resumed["stage"],"needs_review")

    def test_repair_preflight_or_rejection_rejects_stale_submissions(self):
        bad=copy.deepcopy(self.source); bad["shots"][0]["nodes"][0]["x"]=4000
        self.assert_code("invisible_evidence",self.make,bad)
        good=self.make(revise=True)
        self.assertEqual(good["revision"],1)
        rejected=self.review(good); rejected["review"].update(accepted=False)
        rejected["review"]["coverage"][0]["status"]="fail"
        self.assert_code("review_required",deliver,self.path,self.out,rejected)
        self.assertEqual(read_json(self.path)["stage"],"needs_revision")
        changed=copy.deepcopy(self.source); changed["title"]="Improved edition"
        self.assert_code("revision_required",self.make,changed)
        new=self.make(changed,revise=True)
        self.assertEqual((new["revision"],new["workflow_id"]),(2,good["workflow_id"]))
        self.assert_code("stale_review",deliver,self.path,self.out,self.review(good))
        alien=copy.deepcopy(changed)
        alien["brief"]["prompt"]=alien["direction"]["brief"]="This brief belongs to a different job."
        self.assert_code("brief_mismatch",self.make,alien,revise=True)

    def test_copy_failure_leaves_no_partial_output_and_export_retries_without_review(self):
        ready=self.make()
        with patch("animation_kit.production.shutil.copyfile",side_effect=OSError("injected copy failure")):
            with self.assertRaises(OSError): deliver(self.path,self.out,self.review(ready))
        self.assertFalse(self.out.exists()); self.assertFalse(list(self.root.glob(".animation-export-*")))
        run=read_json(self.path)
        self.assertEqual(run["stage"],"ready_to_export")
        self.assertEqual(self.workflow(run)["status"],"active")
        # Preserve an unrelated or tampered destination.
        self.out.mkdir(); (self.out/"mine.txt").write_text("keep")
        self.assert_code("output_exists",deliver,self.path,self.out)
        self.assertEqual((self.out/"mine.txt").read_text(),"keep")
        output=self.root/"clean"
        self.assertEqual(Path(deliver(self.path,output)),output/"video.mp4")
        done=read_json(self.path); self.assertEqual(done["stage"],"complete")
        self.assertEqual(self.workflow(done)["status"],"complete")
        manifest=read_json(output/"manifest.json")
        for name,sha in manifest["artifacts"].items(): self.assertEqual(file_hash(output/name),sha)
        self.assertEqual(manifest["review_scope"],"sampled_frames")
        calls=self.workflow(done)["calls"]
        deliver(self.path,output) # A repeated export verifies; it never overwrites.
        self.assertEqual(self.workflow(done)["calls"],calls)
        (output/"story.md").write_text("user change")
        self.assert_code("output_exists",deliver,self.path,output)
        self.assertEqual((output/"story.md").read_text(),"user change")
        self.assert_code("output_in_workspace",deliver,self.path,self.ws/"oops")

    def test_repair_corrupt_preview_frame_and_migrate_legacy_active_run(self):
        run=self.make()
        frame=Path(run["preview"]["video_path"]).parent/"frames"/"000002.png"
        expected=file_hash(frame); frame.write_bytes(b"damaged")
        repaired=self.make()
        self.assertEqual(file_hash(frame),expected)
        self.assertEqual(binding(repaired),binding(run))
        legacy={k:run[k] for k in ("workspace","project_id","workflow_id","preview")}
        self.path.write_text(json.dumps(legacy))
        migrated=self.make()
        self.assertEqual(migrated["stage"],"needs_review")
        self.assertEqual(migrated["workflow_id"],run["workflow_id"])
        self.assertEqual(migrated["revision"],0)

    def test_refuses_external_revisions_and_does_not_adopt_existing_projects(self):
        api=Tools(self.ws); api.create_project("project",self.source)
        self.assert_code("unowned_project",self.make)
        self.assertFalse(self.path.exists())
        state=prepare(self.ws,"other",self.source)
        api.apply_revision("other",0,[{"type":"replace_story","story":self.source}])
        self.assert_code("stale_run",deliver,self.ws/"other"/RUN,self.out,self.review(state))

if __name__=="__main__": unittest.main()
