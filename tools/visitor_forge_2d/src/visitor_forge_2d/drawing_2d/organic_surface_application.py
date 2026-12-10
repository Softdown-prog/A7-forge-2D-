"""Explicit offline application of a trained organic RGB surface model."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
from io import BytesIO

import numpy as np
from PIL import Image

from . import organic_surface_training as training

SCHEMA = "A7_ORGANIC_SURFACE_APPLICATION_V1"
INPUT = "A7_ORGANIC_SURFACE_INPUT_V1"
MAPS = {k: v for k, v in training.MAPS.items() if k != "image"}


def load_manifest(path, expected):
    path = Path(path).resolve(strict=True)
    root = path.parent
    raw = training.read(root, path.name)
    training.require(training.digest(raw) == expected, "input manifest hash mismatch")
    manifest = json.loads(raw)
    training.require(set(manifest) == {"schema", "recipe", "recipeSha256", "maps"}
                     and manifest["schema"] == INPUT, "unknown input contract")
    recipe = manifest["recipe"]
    training.require(training.digest(training.canonical(recipe)) == manifest["recipeSha256"],
                     "recipe hash mismatch")
    size = recipe["size"]
    training.require(type(size) is int and 64 <= size <= 256, "invalid canvas")
    expected_maps = {k: v for k, v in training.maps_for(training.profile_for(recipe)).items()
                     if k != "image"}
    training.require(set(manifest["maps"]) == set(expected_maps), "unexpected input map set")
    arrays = {}
    for kind, mode in expected_maps.items():
        item = manifest["maps"][kind]
        training.require(set(item) == {"path", "sha256"}
                         and isinstance(item["path"], str) and item["path"]
                         and not Path(item["path"]).is_absolute(), "invalid map entry")
        raw = training.read(root, item["path"])
        training.require(training.digest(raw) == item["sha256"], "input map hash mismatch")
        arrays[kind] = training.png(raw, mode, size)
    return manifest, arrays


def apply(model, manifest, arrays):
    recipe = manifest["recipe"]
    candidate = training.predict(model, recipe, arrays)
    active, _, albedo, lambert = training.features(recipe, arrays)
    baseline = np.zeros_like(candidate)
    baseline[active, :3] = np.rint(np.clip(albedo * lambert[:, None], 0, 1) * 255).astype(np.uint8)
    baseline[active, 3] = 255
    training.require(np.array_equal(candidate[..., 3], arrays["mask"])
                     and np.array_equal(baseline[..., 3], arrays["mask"]), "alpha changed")
    delta = np.abs(candidate[active, :3].astype(float) - baseline[active, :3])
    report = {"schema": SCHEMA, "domain": model["domain"],
              "family": recipe["family"], "modelSha256": training.digest(training.canonical(model)),
              "recipeSha256": manifest["recipeSha256"],
              "mapSha256": {k: v["sha256"] for k, v in manifest["maps"].items()},
              "alphaPreserved": True, "targetImageUsed": False,
              "meanRGBDifferenceFromLambert": float(delta.mean()) / 255,
              "maxRGBDifferenceFromLambert": float(delta.max()) / 255,
              "status": "review_required", "artApproved": False,
              "runtimePromotion": False}
    return report, {"candidate.png": candidate, "analytic-baseline.png": baseline}


def write(output, report, images):
    output = Path(output)
    training.require(not output.exists(), "output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".a7-organic-apply-", dir=output.parent))
    try:
        hashes = {}
        for name, array in images.items():
            stream = BytesIO()
            Image.fromarray(array).save(stream, format="PNG")
            raw = stream.getvalue()
            (stage / name).write_bytes(raw)
            hashes[name] = training.digest(raw)
        (stage / "report.json").write_bytes(training.canonical({**report, "outputs": hashes}) + b"\n")
        training.require(not output.exists(), "output already exists")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("model", "input", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    for key in ("model-sha", "input-sha"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        model_path = args.model.resolve(strict=True)
        raw = training.read(model_path.parent, model_path.name)
        training.require(training.digest(raw) == args.model_sha, "model file hash mismatch")
        model = json.loads(raw)
        training.weights(model)
        manifest, arrays = load_manifest(args.input, args.input_sha)
        report, images = apply(model, manifest, arrays)
        write(args.output, {**report, "modelFileSha256": args.model_sha,
                            "inputFileSha256": args.input_sha}, images)
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        parser.exit(2, f"organic application rejected: {exc}\n")


if __name__ == "__main__":
    main()
