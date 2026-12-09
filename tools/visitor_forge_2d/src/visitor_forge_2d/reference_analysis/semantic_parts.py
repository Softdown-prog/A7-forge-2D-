"""Offline semantic-part corpus from exact, explicitly reviewed 2D candidates."""
import argparse
from collections import Counter
import json
from pathlib import Path

from PIL import Image

from . import knowledge_component_review as review
from . import knowledge_services as svc
from . import reference_recognition as rec
from . import reference_shape as shape
from . import semantic_knowledge as sem
from . import knowledge_composition as comp

MANIFEST = "A7_SEMANTIC_PART_MANIFEST_V1"
CONTRACT = "A7_SEMANTIC_PART_DATASET_V1"
MAX_SAMPLES = 512


def signature(image):
    """Measure procedural alpha only; never segment an original photograph."""
    alpha = image.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("Empty candidate alpha")
    alpha = alpha.crop(bounds)
    w, h = alpha.size
    scale = shape.SIZE / max(w, h)
    size = (max(1, round(w * scale)), max(1, round(h * scale)))
    small = alpha.resize(size, Image.Resampling.BOX)
    ox, oy = (shape.SIZE - size[0]) // 2, (shape.SIZE - size[1]) // 2
    points = {(x + ox, y + oy) for y in range(size[1]) for x in range(size[0])
              if small.getpixel((x, y)) >= 128}
    if not points:
        raise ValueError("Candidate silhouette disappears at descriptor resolution")
    return shape.encode(points)


def build(manifest, load):
    """load(row) returns (form, original_bytes); no network or database writes."""
    comp.fields(manifest, {"contract", "projectId", "examples"})
    if manifest["contract"] != MANIFEST:
        raise ValueError("Unsupported semantic-part manifest")
    project = comp.name(manifest["projectId"])
    rows = manifest["examples"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_SAMPLES:
        raise ValueError("Expected 1..512 reviewed examples")
    examples = []
    families, sources, signatures, vectors, seen = {}, {}, {}, {}, set()
    for row in rows:
        comp.fields(row, {"family", "split", "form", "source", "receiptSha256"})
        family = comp.name(row["family"])
        split = row["split"]
        if split not in ("train", "validation"):
            raise ValueError("Invalid split")
        if families.setdefault(family, split) != split:
            raise ValueError("Family leakage")
        form, raw = load(row)
        if form["projectId"] != project:
            raise ValueError("Cross-project sample")
        # Recompute the original bytes, authored candidate and exact acceptance hash.
        reviewed = review.review(form, raw, row["receiptSha256"])
        _, receipt, _, _, candidate = review.prepare(form, raw)
        source = reviewed["sourceSha256"]
        if sources.setdefault(source, (family, split)) != (family, split):
            raise ValueError("Source/family leakage")
        revision = sem.record(reviewed)["revision"]
        region = (source, reviewed["evidence"]["sourceRegion"])
        if region in seen:
            raise ValueError("Duplicate source region")
        seen.add(region)
        mask = signature(candidate)
        measured = rec.descriptor(mask)
        vector = measured["vector"]
        role = reviewed["geometry"]["role"]
        label = (reviewed["category"], role)
        for table, key in ((signatures, mask), (vectors, sem.digest(vector))):
            if key in table:
                old_split, old_label = table[key]
                if old_split != split:
                    raise ValueError("Duplicate silhouette/descriptor across splits")
                if old_label != label:
                    raise ValueError("Conflicting labels for identical shape")
                raise ValueError("Duplicate silhouette/descriptor within split")
            table[key] = (split, label)
        examples.append({
            "sourceSha256": source, "sourceRegion": reviewed["evidence"]["sourceRegion"],
            "sourceBox": reviewed["evidence"]["sourceBox"],
            "knowledgeId": reviewed["knowledgeId"], "revision": revision,
            "receiptSha256": row["receiptSha256"],
            "candidateRgbaSha256": receipt["candidateRgbaSha256"],
            "family": family, "split": split, "category": label[0], "role": role,
            "mask24Hex": mask, "vector": vector,
        })
    examples.sort(key=lambda x: (x["split"], x["family"], x["sourceSha256"], x["sourceRegion"]))
    data = {"contract": CONTRACT, "projectId": project, "descriptorModel": rec.MODEL,
            "featureOrigin": "reviewed-procedural-candidate-alpha", "examples": examples,
            "sourceSegmentationInferred": False, "artApproved": False, "runtimePromotion": False}
    return {**data, "datasetSha256": sem.digest(data)}


def benchmark(data):
    """Conservative non-neural nearest-exemplar baseline; unknowns are abstentions."""
    train = [x for x in data["examples"] if x["split"] == "train"]
    hold = [x for x in data["examples"] if x["split"] == "validation"]
    label = lambda x: (x["category"], x["role"])
    known = {label(x) for x in train}
    covered = known & {label(x) for x in hold}
    counts = Counter()
    per_role = {}
    for row in hold:
        expected = label(row)
        key = "/".join(expected)
        tally = per_role.setdefault(key, {"total": 0, "correct": 0, "wrong": 0, "abstained": 0})
        tally["total"] += 1
        scores = {}
        for example in train:
            k = label(example)
            scores[k] = max(scores.get(k, 0), rec.cosine(row["vector"], example["vector"]))
        ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
        if len(ranked) < 2 or ranked[0][1] < rec.MIN_SIMILARITY or (
                ranked[0][1] - ranked[1][1] < rec.MIN_MARGIN):
            result = "abstained"
        else:
            result = "correct" if ranked[0][0] == expected else "wrong"
        counts[result] += 1
        tally[result] += 1
    total = len(hold)
    decided = counts["correct"] + counts["wrong"]
    return {"datasetSha256": data["datasetSha256"], "baseline": "nearest-reviewed-part-v1",
            "status": "measured" if len(covered) >= 2 else "insufficient_role_coverage",
            "trainSamples": len(train), "validationSamples": total,
            "trainRoles": len(known), "sharedRoles": len(covered),
            "correct": counts["correct"], "wrong": counts["wrong"],
            "abstained": counts["abstained"],
            "accuracyAll": counts["correct"] / total if total else None,
            "coverage": decided / total if total else None,
            "accuracyDecided": counts["correct"] / decided if decided else None,
            "perRole": dict(sorted(per_role.items())), "artApproved": False,
            "runtimePromotion": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(svc.read_file(args.manifest))
        root = args.manifest.resolve().parent

        def local_path(value):
            if not isinstance(value, str) or not value or Path(value).is_absolute():
                raise ValueError("Expected relative local path")
            path = (root / value).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Input outside manifest directory")
            return path

        def load(row):
            return json.loads(svc.read_file(local_path(row["form"]))), svc.read_file(local_path(row["source"]))

        data = build(manifest, load)
        report = {"dataset": data, "benchmark": benchmark(data)}
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, ensure_ascii=False, indent=2, allow_nan=False)
            out.write("\n")
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, "Semantic parts failed (" + type(exc).__name__ + "); check reviewed inputs.\n")


if __name__ == "__main__":
    main()
