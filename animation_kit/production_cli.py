"""User-facing installed entry point for the durable production workflow."""
import argparse
import json
import sys
from pathlib import Path

from .contracts import KitError, read_json
from .production import RUN, deliver, prepare, read_run


def configure(parser):
    sub=parser.add_subparsers(dest="action",required=True)
    p=sub.add_parser("prepare",help="validate, render or resume the same authored scene")
    p.add_argument("--workspace",default=None)
    p.add_argument("--scene",required=True); p.add_argument("--project",required=True)
    p=sub.add_parser("revise",help="apply a revised scene to the same active production")
    p.add_argument("--run",required=True); p.add_argument("--scene",required=True)
    p=sub.add_parser("status",help="show the current checkpoint without approving anything")
    p.add_argument("--run",required=True)
    p=sub.add_parser("finish",help="submit your bound review and deliver to a new directory")
    p.add_argument("--run",required=True); p.add_argument("--review",required=True); p.add_argument("--output",required=True)
    p=sub.add_parser("export",help="retry delivery of an already rendered final")
    p.add_argument("--run",required=True); p.add_argument("--output",required=True)


def run(args):
    try:
        if args.action=="prepare":
            state=prepare(args.workspace or ".kit-workspace/productions",args.project,read_json(args.scene))
        elif args.action=="revise":
            api,path=read_run(args.run)
            state=prepare(api.store.root,path.name,read_json(args.scene),revise=True)
        elif args.action=="status":
            read_run(args.run)
            state=read_json(args.run)
        else:
            video=deliver(args.run,args.output,read_json(args.review) if args.action=="finish" else None)
            print(json.dumps({"stage":"complete","video":video},indent=2))
            return
        info={"stage":state["stage"],"revision":state["revision"],
              "run":str(Path(state["workspace"])/state["project_id"]/RUN)}
        if state.get("preview"):
            info.update(preview=state["preview"]["video_path"],storyboard=state["storyboard"],review_draft=state["draft"])
        if state.get("output"): info["video"]=state["output"]
        print(json.dumps(info,indent=2))
    except (KitError,OSError) as exc:
        detail=exc.as_dict() if isinstance(exc,KitError) else {"code":"filesystem_error","message":str(exc)}
        print(json.dumps({"ok":False,"error":detail},indent=2),file=sys.stderr)
        raise SystemExit(1) from None


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    configure(parser)
    run(parser.parse_args(argv))
