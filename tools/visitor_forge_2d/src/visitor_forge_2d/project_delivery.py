"""CH-inspired, project-neutral handoff of an existing A7 render job."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from PIL import Image
from .project_contract import fingerprint, project_id


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False,
                               allow_nan=False) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_file(root, name):
    rel = Path(name)
    if rel.is_absolute() or not rel.parts or ".." in rel.parts:
        raise ValueError("Invalid artifact path")
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlink in artifact path")
    if not path.is_file():
        raise ValueError("Missing artifact: " + name)
    return path


def package(run, output, request, profile, form=None, *, context=None):
    """Package existing bytes, never rerender, recolor or promote an asset."""
    run, output = Path(run).resolve(), Path(output).absolute()
    if output.resolve().is_relative_to(run):
        raise ValueError("Delivery must be outside the render job")
    reports = [n for n in ("project-render.json", "project-animation.json")
               if (run / n).exists()]
    if len(reports) != 1:
        raise ValueError("Expected exactly one project render result")
    report_name = reports[0]
    report = read(source_file(run, report_name))
    animated = report_name == "project-animation.json"
    expected = "A7_PROJECT_ANIMATION" if animated else "A7_PROJECT_RENDER"
    if report["contract"] != expected + "_RESULT_V1" or request["contract"] != expected + "_V1":
        raise ValueError("Unsupported render contract")
    if (fingerprint(request) != report["requestSha256"]
            or fingerprint(profile) != report["profileSha256"]
            or request["profileSha256"] != report["profileSha256"]
            or profile["id"] != report["projectId"]
            or request["projectId"] != report["projectId"]
            or request["jobId"] != report["jobId"]
            or request["format"] != report["format"]):
        raise ValueError("Request or profile does not match the render")
    if report.get("budgetAccepted") is not True:
        raise ValueError("Render budget not accepted")
    recipe = request["recipe"]
    asset = project_id(recipe["assetId"])
    directions = report["rowOrder"]
    if (not directions or len(set(directions)) != len(directions)
            or not set(directions) <= {"south", "east", "north", "west"}
            or directions != profile["export"]["directions"]):
        raise ValueError("Invalid direction order")
    if form is not None:
        from .volume_design_form import compile_recipe
        if fingerprint(compile_recipe(form)) != fingerprint(recipe):
            raise ValueError("Authoring form does not compile to request recipe")
    size = report["scale"]["size"]
    if type(size) is not int or not 1 <= size <= 1024:
        raise ValueError("Invalid frame size")
    output.mkdir(parents=True, exist_ok=False)
    files, views, actions = [], [], {}
    try:
        for folder in ("source", "sprites", "review", "evidence"):
            (output / folder).mkdir()
        def record(name, role):
            path = output / name
            files.append({"file": name, "role": role, "bytes": path.stat().st_size,
                          "sha256": digest(path)})
        def copy(name, dest, role, dimensions=None, expected_hash=None):
            src = source_file(run, name)
            if expected_hash is not None and digest(src) != expected_hash:
                raise ValueError("Artifact hash mismatch: " + name)
            if dimensions is not None:
                with Image.open(src) as img:
                    if img.format != "PNG" or img.size != dimensions:
                        raise ValueError("Invalid PNG dimensions: " + name)
                    img.verify()
            target = output / dest
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
            record(dest, role)
            return target
        def board(name, previews):
            # Bounded review thumbnails only. Original sprites are untouched.
            tile = min(size, 256)
            canvas = Image.new("RGBA", (tile * len(previews), tile))
            for i, preview in enumerate(previews):
                with Image.open(preview) as im:
                    thumb = im.convert("RGBA")
                    thumb.thumbnail((tile, tile), Image.Resampling.NEAREST)
                    canvas.paste(thumb, (i * tile, 0))
            canvas.save(output / name, optimize=True)
            record(name, "direction-review")
        for name, value in (("request", request), ("recipe", recipe), ("profile", profile)):
            dest = "source/" + name + ".json"
            write(output / dest, value)
            record(dest, "source")
        if form is not None:
            write(output / "source/ficha.json", form)
            record("source/ficha.json", "authoring-form")
        copy(report_name, "evidence/" + report_name, "render-report")
        if not animated:
            for direction in directions:
                entry = report["views"][direction]
                dest = "sprites/" + asset + "_" + direction + ".png"
                path = copy(entry["file"], dest, "candidate-sprite", (size, size),
                            entry["sha256"])
                views.append(path)
            board("review/" + asset + "_4view.png", views)
        else:
            qa = read(source_file(run, report["colorQa"]))
            if (qa["assetId"] != asset or qa["size"] != size
                    or qa["rowOrder"] != directions
                    or set(qa["actions"]) != set(report["actions"])):
                raise ValueError("Animation QA does not match render")
            copy(report["colorQa"], "evidence/color-qa.json", "color-qa")
            for action in report["actions"]:
                project_id(action)
                entry = qa["actions"][action]
                count = entry["frameCount"]
                if type(count) is not int or count < 1:
                    raise ValueError("Invalid frame count")
                shape = (size * count, size * len(directions))
                fmt = entry["formats"][report["format"]]
                dest = "sprites/" + asset + "_" + action + ".png"
                path = copy(fmt["file"], dest, "candidate-atlas", shape)
                if path.stat().st_size != fmt["bytes"]:
                    raise ValueError("Atlas byte count mismatch")
                actions[action] = {"atlas": dest, "frameCount": count,
                                   "frameDurationMs": entry["frameDurationMs"],
                                   "loop": entry["loop"], "masks": {}}
                mask_sources = [("part_ids", entry["partIds"])]
                for family, entries in entry["maskFamilies"].items():
                    for group, file in entries.items():
                        mask_sources.append((family + "/" + group, file))
                for i, (label, file) in enumerate(mask_sources):
                    mask = "evidence/masks/" + action + "/" + str(i) + ".png"
                    copy(file, mask, "aligned-mask", shape)
                    actions[action]["masks"][label] = mask
                # One representative frame per direction, without loading
                # any additional full-sized atlas simultaneously.
                tile = min(size, 256)
                with Image.open(path) as im:
                    canvas = Image.new("RGBA", (tile * len(directions), tile))
                    for row in range(len(directions)):
                        frame = im.crop((0, row*size, size, (row+1)*size)).convert("RGBA")
                        frame.thumbnail((tile, tile), Image.Resampling.NEAREST)
                        canvas.paste(frame, (row*tile, 0))
                    review = "review/" + asset + "_" + action + "_4view.png"
                    canvas.save(output / review, optimize=True)
                    record(review, "direction-review-frame-0")
        manifest = {"contract": "A7_ASSET_DELIVERY_V1", "assetId": asset,
                    "projectId": report["projectId"], "jobId": report["jobId"],
                    "profileSha256": report["profileSha256"],
                    "requestSha256": report["requestSha256"],
                    "effectiveRecipeSha256": report["effectiveRecipeSha256"],
                    "format": report["format"], "frameSize": size,
                    "directionOrder": directions, "scale": report["scale"],
                    "budgetBytes": report["budgetBytes"],
                    "candidateSpriteBytes": report["totalBytes"],
                    "budgetException": report.get("budgetException"),
                    "actions": actions, "authoringFormIncluded": form is not None,
                    "artApproved": False, "runtimePromotion": False,
                    "status": "pending-art-review", "files": files}
        if context is not None:
            from .project_context import build
            manifest["contextReview"] = build(output, asset, report, actions, views, context, record)
        write(output / "manifest.json", manifest)
        return manifest
    except Exception:
        shutil.rmtree(output)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("run", "output", "request", "profile"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--form", type=Path)
    from .project_context import add_arguments, from_arguments
    add_arguments(parser)
    args = parser.parse_args()
    try:
        result = package(args.run, args.output, read(args.request), read(args.profile),
                         read(args.form) if args.form else None, context=from_arguments(args))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
