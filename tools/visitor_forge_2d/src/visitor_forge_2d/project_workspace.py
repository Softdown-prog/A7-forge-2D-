"""A7 project workspace CLI. No implicit active project or remote writes."""
import argparse
import json
from pathlib import Path

from .project_store import create, resume, revise, checkpoint, list_projects, project_path
from .project_contract import project_id, fingerprint


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",required=True,type=Path)
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    init = sub.add_parser("create")
    init.add_argument("--profile",type=Path,required=True)
    show = sub.add_parser("resume")
    show.add_argument("id")
    edit = sub.add_parser("revise")
    edit.add_argument("id")
    edit.add_argument("--profile",type=Path,required=True)
    edit.add_argument("--expect",required=True)
    save = sub.add_parser("checkpoint")
    save.add_argument("id")
    save.add_argument("--handoff",type=Path,required=True)
    expected = save.add_mutually_exclusive_group(required=True)
    expected.add_argument("--expect")
    expected.add_argument("--first",action="store_true")
    job = sub.add_parser("render")
    job.add_argument("id")
    job.add_argument("--request",type=Path,required=True)
    animated = sub.add_parser("animate")
    animated.add_argument("id")
    animated.add_argument("--request",type=Path,required=True)
    from .project_context import add_arguments, from_arguments
    for command in (job, animated):
        command.add_argument("--delivery", type=Path, help="Package the completed job here")
        command.add_argument("--form", type=Path, help="Original authoring form (requires --delivery)")
        add_arguments(command)
    args = parser.parse_args(argv)
    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))
    try:
        if args.command=="list":
            result = list_projects(args.root)
        elif args.command=="create":
            result = create(args.root,read(args.profile))
        elif args.command=="resume":
            result = resume(args.root,args.id)
        elif args.command=="revise":
            result = revise(args.root,args.id,read(args.profile),args.expect)
        elif args.command in ("render", "animate"):
            if args.command == "render":
                from .project_render import execute
            else:
                from .project_animation import execute
            request = read(args.request)
            context = from_arguments(args)
            if (args.form or context is not None) and not args.delivery:
                raise ValueError("--form and context options require --delivery")
            if args.delivery:
                from .project_delivery import package
                profile = resume(args.root, args.id)["profile"]
                if fingerprint(profile) != request["profileSha256"]:
                    raise ValueError("Stale profile revision")
                project_id(request["recipe"]["assetId"])
                run = project_path(args.root, args.id) / "renders" / project_id(request["jobId"])
                if args.delivery.resolve().is_relative_to(run.resolve()):
                    raise ValueError("Delivery must be outside the render job")
                if args.delivery.exists() or args.delivery.is_symlink():
                    raise FileExistsError("Delivery already exists")
                form = read(args.form) if args.form else None
                if form is not None:
                    from .volume_design_form import compile_recipe
                    if fingerprint(compile_recipe(form)) != fingerprint(request["recipe"]):
                        raise ValueError("Authoring form does not compile to request recipe")
            result = execute(args.root, args.id, request)
            if args.delivery:
                try:
                    delivery = package(run, args.delivery, request, profile, form, context=context)
                except (ValueError, OSError, TypeError, KeyError) as exc:
                    # Keep the successful render for inspection/repackaging.
                    print(json.dumps({"error": str(exc), "render": result,
                                      "renderDirectory": str(run)}, ensure_ascii=False))
                    return 2
                result = {**result, "delivery": delivery}
        else:
            result = checkpoint(args.root,args.id,read(args.handoff),
                                None if args.first else args.expect)
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print(json.dumps({"error":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
