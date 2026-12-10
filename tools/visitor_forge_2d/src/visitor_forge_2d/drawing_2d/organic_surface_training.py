"""CPU organic surface training on explicit Dataset Forge V0.7.6 batches.

Learns RGB appearance from geometry/albedo and authored light, not geometry
or hidden structure. No dependency on the Dataset Python package or runtime.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

MODEL = "A7_ORGANIC_SURFACE_MODEL_V1"
DATASET_REVISION = "d96ee6c0d17bf4a4521eee50896676f6ce35ac24"
LATEST_DATASET_REVISION = "0f047f14b868db324ab60c18585eefb96d73847d"
PROFILES = {
    "canopy": ("A7_ORGANIC_FOLIAGE_BATCH_V1", "A7_ORGANIC_FOLIAGE_SAMPLE_V1",
               "A7_ORGANIC_FOLIAGE_RECIPE_V1",
               {"rosette_cluster": "train", "rounded_shrub": "train",
                "fern_fronds": "validation", "branching_sapling": "test"}),
    "rock": ("A7_ORGANIC_ROCK_BATCH_V1", "A7_ORGANIC_ROCK_SAMPLE_V1",
             "A7_ORGANIC_ROCK_RECIPE_V1",
             {"weathered_oval": "train", "moss_cluster": "train",
              "stratified_rock": "validation", "fractured_mass": "test"}),
    "surface": ("A7_ORGANIC_BATCH_V1", "A7_ORGANIC_SAMPLE_V1",
                "A7_ORGANIC_RECIPE_V1",
                {"rock_round": "train", "leaf_lance": "train",
                 "leaf_round": "validation", "rock_faceted": "test"}),
    "wood": ("A7_ORGANIC_WOOD_BATCH_V1", "A7_ORGANIC_WOOD_SAMPLE_V1",
             "A7_ORGANIC_WOOD_RECIPE_V1",
             {"branch_curved": "train", "stump_radial": "train",
              "log_cut": "validation", "root_fork": "test"}),
}
DOMAINS = {"canopy": ("canopy", set(PROFILES["canopy"][3])),
           "weathered-rock": ("rock", set(PROFILES["rock"][3])),
           "wood": ("wood", {"branch_curved", "stump_radial", "log_cut", "root_fork"}),
           "foliage": ("surface", {"leaf_lance", "leaf_round"}),
           "stone": ("surface", {"rock_round", "rock_faceted"})}
MAPS = {"image": "RGBA", "mask": "L", "depth": "16bit", "normal": "RGBA",
        "materials": "L", "albedo": "RGB"}
FEATURES = ("albedo", "lambert", "depth", "secondary", "depth_lambert",
            "secondary_lambert")
EXTRA_MAPS = {"canopy": {"parts": "L"}, "rock": {"blend": "L"}}
MATERIAL_LABELS = {"surface": {"background": 0, "base": 1, "accent": 2},
                   "wood": {"background": 0, "bark": 1, "cut": 2},
                   "canopy": {"background": 0, "stem": 1, "leaf": 2, "vein": 3},
                   "rock": {"background": 0, "stone": 1, "moss": 2}}
RIDGE = 0.0001

def profile_for(recipe):
    for profile, contract in PROFILES.items():
        if recipe["schema"] == contract[2]:
            require(recipe["family"] in contract[3], "unknown recipe family")
            return profile
    raise ValueError("unknown organic recipe schema")


def maps_for(profile):
    return {**MAPS, **EXTRA_MAPS.get(profile, {})}


def feature_names(profile):
    if profile == "canopy":
        return FEATURES + ("vein", "vein_lambert")
    if profile == "rock":
        return ("albedo", "lambert", "depth", "moss_blend", "depth_lambert", "moss_blend_lambert")
    return FEATURES


def revision_for(profile):
    return LATEST_DATASET_REVISION if profile in EXTRA_MAPS else DATASET_REVISION

MAX_ROWS = 4096
MAX_FILE = 2 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def read(root, relative, limit=MAX_FILE):
    path = root / relative
    require(not path.is_symlink() and path.resolve().is_relative_to(root),
            "unsafe input path")
    require(path.stat().st_size <= limit, "input exceeds size limit")
    return path.read_bytes()


def png(raw, mode, size):
    with Image.open(BytesIO(raw)) as image:
        require(image.format == "PNG" and image.size == (size, size),
                "unexpected PNG shape")
        require(image.mode in ("I;16", "I;16B", "I") if mode == "16bit"
                else image.mode == mode, "unexpected PNG mode")
        return np.asarray(image).copy()


def batch_rows(path, expected, domain, split):
    """Only open the requested split. Never fit/evaluate the reserved test here."""
    require(domain in DOMAINS and split in ("train", "validation"), "unsupported request")
    profile, allowed = DOMAINS[domain]
    batch_schema, sample_schema, recipe_schema, families = PROFILES[profile]
    root = Path(path).resolve(strict=True)
    raw = read(root, "batch.json")
    require(digest(raw) == expected, "batch hash mismatch")
    report = json.loads(raw)
    require(report["schema"] == batch_schema and report["families"] == families
            and report["material_labels"] == MATERIAL_LABELS[profile]
            and report["recipes_only"] is False and report["art_approved"] is False
            and report["training_approved"] is False, "unsupported batch")
    require(set(report["splits"]) == {"train", "validation", "test"}, "invalid splits")
    size = report["size"]
    require(type(size) is int and 64 <= size <= 256, "invalid canvas")
    raw = read(root, split + ".jsonl", 16 * MAX_FILE)
    meta = report["splits"][split]
    require(digest(raw) == meta["sha256"], "split hash mismatch")
    lines = raw.splitlines()
    require(len(lines) == meta["count"] and len(lines) <= MAX_ROWS, "invalid split count")
    seen, pixels = set(), set()
    for line in lines:
        row = json.loads(line)
        recipe = row["target"]["recipe"]
        family = recipe["family"]
        key = digest(canonical(recipe))
        require(row["schema"] == sample_schema and recipe["schema"] == recipe_schema
                and row["split"] == split and families.get(family) == split
                and row["sample_id"] == key and recipe["size"] == size
                and row["input"] == {"kind": "organic", "family": family, "canvas": size}
                and row["art_approved"] is False and row["training_approved"] is False
                and row["provenance"]["source"] == "original_analytic_formula",
                "invalid sample contract")
        require(key not in seen, "duplicate recipe")
        seen.add(key)
        if family not in allowed:
            continue
        expected_maps = maps_for(profile)
        require(set(row["assets"]) == set(expected_maps), "missing supervision maps")
        arrays = {}
        for kind, mode in expected_maps.items():
            entry = row["assets"][kind]
            relative = f"assets/{key}-{kind}.png"
            require(entry["path"] == relative, "unexpected asset path")
            data = read(root, relative)
            require(digest(data) == entry["sha256"], "asset hash mismatch")
            arrays[kind] = png(data, mode, size)
        pixel = digest(arrays["image"].tobytes())
        require(pixel == row["rgba_sha256"] and pixel not in pixels,
                "raster mismatch or duplicate")
        pixels.add(pixel)
        yield key, pixel, family, recipe, arrays


def features(recipe, arrays):
    profile = profile_for(recipe)
    mask = arrays["mask"]
    require(np.all((mask == 0) | (mask == 255)) and np.any(mask), "invalid mask")
    active = mask == 255
    labels = arrays["materials"]
    normal = arrays["normal"]
    depth = arrays["depth"]
    albedo = arrays["albedo"]
    shape = mask.shape
    require(labels.shape == depth.shape == shape
            and normal.shape == (*shape, 4) and albedo.shape == (*shape, 3),
            "invalid map dimensions")
    require(np.array_equal(normal[..., 3], mask)
            and np.all(np.isin(labels[active], (1, 2, 3) if profile == "canopy" else (1, 2)))
            and np.all(labels[~active] == 0)
            and np.all((depth >= 0) & (depth <= 65535)), "invalid supervision")
    light = np.asarray(recipe["light"], dtype=np.float64)
    ambient = recipe["ambient"]
    require(light.shape == (3,) and np.all(np.isfinite(light))
            and light[2] > 0 and abs(float(light @ light) - 1) < 1e-5
            and type(ambient) in (float, int) and 0 <= ambient <= 1, "invalid light")
    n = normal[active, :3].astype(np.float64) / 127.5 - 1
    norm = np.linalg.norm(n, axis=1)
    require(np.all((norm > .97) & (norm < 1.03)), "invalid normals")
    n /= norm[:, None]
    lambert = ambient + (1 - ambient) * np.clip(n @ light, 0, 1)
    d = depth[active].astype(np.float64) / 65535
    m = (labels[active] == 2).astype(np.float64)
    if profile == "rock":
        blend = arrays["blend"]
        require(blend.shape == shape and blend.dtype == np.uint8
                and np.all(blend[~active] == 0), "invalid material blend")
        # Rounded blend at 127/128 may be ambiguous; preserve continuous weights.
        require(np.all(labels[active][blend[active] < 127] == 1)
                and np.all(labels[active][blend[active] > 128] == 2),
                "blend/material mismatch")
        m = blend[active].astype(np.float64) / 255
    basis_fields = [np.ones_like(d), lambert, d, m, d * lambert, m * lambert]
    if profile == "canopy":
        parts = arrays["parts"]
        require(parts.shape == shape and parts.dtype == np.uint8
                and np.array_equal(parts > 0, active), "invalid visible part map")
        vein = (labels[active] == 3).astype(np.float64)
        basis_fields.extend((vein, vein * lambert))
    basis = np.stack(basis_fields, axis=1)
    rgb = albedo[active].astype(np.float64) / 255
    return active, rgb[:, :, None] * basis[:, None, :], rgb, lambert


def target(arrays, active):
    image = arrays["image"]
    require(image.shape == (*active.shape, 4)
            and np.array_equal(image[..., 3], active.astype(np.uint8) * 255),
            "target alpha mismatch")
    return image[active, :3].astype(np.float64) / 255


def fit(batch, batch_sha, domain):
    profile = DOMAINS[domain][0]
    names = feature_names(profile)
    n = len(names)
    gram = np.zeros((3, n, n))
    rhs = np.zeros((3, n))
    families, ids, pixels = {}, [], []
    for key, pixel, family, recipe, arrays in batch_rows(batch, batch_sha, domain, "train"):
        active, x, _, _ = features(recipe, arrays)
        y = target(arrays, active)
        # Each sprite has equal weight; accumulate rather than storing the corpus.
        gram += np.einsum("pci,pcj->cij", x, x) / len(y)
        rhs += np.einsum("pci,pc->ci", x, y) / len(y)
        ids.append(key)
        pixels.append(pixel)
        families[family] = families.get(family, 0) + 1
    require(len(ids) >= 2, "at least two training sprites required")
    coefficients = np.linalg.solve(gram / len(ids) + RIDGE * np.eye(n),
                                   (rhs / len(ids))[..., None])[..., 0]
    return {"schema": MODEL, "domain": domain, "datasetContractRevision": revision_for(profile),
            "batchSha256": batch_sha, "features": list(names), "ridge": RIDGE,
            "coefficients": coefficients.tolist(), "trainingFamilies": families,
            "trainingIds": ids, "trainingRasterHashes": pixels,
            "artApproved": False, "runtimePromotion": False}


def weights(model):
    require(model["domain"] in DOMAINS, "unknown model domain")
    profile = DOMAINS[model["domain"]][0]
    names = feature_names(profile)
    require(model["schema"] == MODEL
            and model["datasetContractRevision"] == revision_for(profile)
            and model["features"] == list(names) and model["ridge"] == RIDGE
            and model["artApproved"] is False and model["runtimePromotion"] is False,
            "unsupported model")
    w = np.asarray(model["coefficients"], dtype=np.float64)
    require(w.shape == (3, len(names)) and np.all(np.isfinite(w)), "invalid weights")
    return w


def predict(model, recipe, arrays):
    """Candidate RGBA; input contains only authored maps, not target RGB."""
    profile, allowed = DOMAINS[model["domain"]]
    require(recipe["schema"] == PROFILES[profile][2] and recipe["family"] in allowed,
            "recipe outside model domain")
    active, x, _, _ = features(recipe, arrays)
    rgb = np.clip(np.einsum("pci,ci->pc", x, weights(model)), 0, 1)
    result = np.zeros((*active.shape, 4), dtype=np.uint8)
    result[active, :3] = np.rint(rgb * 255).astype(np.uint8)
    result[active, 3] = 255
    return result


def evaluate(model, batch, batch_sha):
    weights(model)
    errors, families = [], {}
    training_ids = set(model["trainingIds"])
    training_pixels = set(model["trainingRasterHashes"])
    for key, pixel, family, recipe, arrays in batch_rows(
            batch, batch_sha, model["domain"], "validation"):
        require(key not in training_ids and pixel not in training_pixels, "train/validation leakage")
        active, _, rgb, shade = features(recipe, arrays)
        y = target(arrays, active)
        pred = predict(model, recipe, arrays)[active, :3].astype(np.float64) / 255
        e = [float(np.mean(np.abs(v - y))) for v in (pred, rgb, rgb * shade[:, None])]
        errors.append(e)
        families[family] = families.get(family, 0) + 1
    means = np.mean(errors, axis=0).tolist() if errors else [None] * 3
    return {"schema": "A7_ORGANIC_SURFACE_EVALUATION_V1", "domain": model["domain"],
            "batchSha256": batch_sha, "modelSha256": digest(canonical(model)),
            "split": "validation", "samples": len(errors), "families": families,
            "status": "evaluated" if errors else "no_validation_family",
            "rgbMAE": means[0], "flatAlbedoMAE": means[1], "analyticLambertMAE": means[2],
            "artApproved": False, "runtimePromotion": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("fit", "evaluate"):
        p = sub.add_parser(name)
        p.add_argument("--batch", type=Path, required=True)
        p.add_argument("--batch-sha", required=True)
        p.add_argument("--output", type=Path, required=True)
        if name == "fit":
            p.add_argument("--domain", choices=tuple(DOMAINS), required=True)
        else:
            p.add_argument("--model", type=Path, required=True)
            p.add_argument("--model-sha", required=True)
    args = parser.parse_args()
    try:
        if args.command == "fit":
            result = fit(args.batch, args.batch_sha, args.domain)
        else:
            raw = args.model.read_bytes()
            require(digest(raw) == args.model_sha, "model hash mismatch")
            result = evaluate(json.loads(raw), args.batch, args.batch_sha)
        with args.output.open("xb") as output:
            output.write(canonical(result) + b"\n")
    except (OSError, ValueError, KeyError, TypeError, np.linalg.LinAlgError) as exc:
        parser.exit(2, f"organic training rejected: {exc}\n")


if __name__ == "__main__":
    main()
