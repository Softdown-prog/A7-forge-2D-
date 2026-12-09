from copy import deepcopy
import io

import pytest
from PIL import Image
from visitor_forge_2d import knowledge_component_review as review
from visitor_forge_2d import knowledge_composition as comp
from visitor_forge_2d import knowledge_services as svc
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import semantic_parts as parts


def corpus():
    rows, inputs = [], {}
    # Distinct procedural geometries and explicit families; synthetic CI only.
    for i, (role, split, bounds) in enumerate([
        ("plank", "train", [2, 10, 30, 15]),
        ("shield", "train", [8, 2, 24, 30]),
        ("plank", "validation", [2, 10, 30, 17]),
        ("shield", "validation", [7, 2, 25, 30]),
    ]):
        stream = io.BytesIO()
        Image.new("RGB", (32, 32), (i + 20, 80, 120)).save(stream, format="PNG")
        raw = stream.getvalue()
        form = {"contract": review.FORM, "projectId": "test", "knowledgeId": f"part/p{i}",
                "category": "objects", "label": role, "tags": [role],
                "sourceSha256": svc.sha256(raw), "sourceSize": [32, 32],
                "sourceRegion": "part", "sourceBox": [0, 0, 32, 32],
                "geometry": {"contract": comp.COMPONENT, "role": role, "canvas": [32, 32],
                             "layers": [{"name": "base", "paletteSlot": "base",
                                         "shapes": [{"type": "ellipse", "box": bounds}]}]},
                "palette": {"base": {"top": "#778899"}}}
        receipt = review.prepare(form, raw)[1]
        key = f"p{i}"
        inputs[key] = (form, raw)
        rows.append({"family": f"family-{i}", "split": split, "form": key,
                     "source": key, "receiptSha256": sem.digest(receipt)})
    return {"contract": parts.MANIFEST, "projectId": "test", "examples": rows}, inputs


def test_reviewed_dataset_and_baseline():
    manifest, inputs = corpus()
    load = lambda row: inputs[row["form"]]
    data = parts.build(manifest, load)
    reversed_manifest = {**manifest, "examples": manifest["examples"][::-1]}
    assert parts.build(reversed_manifest, load) == data
    assert data["datasetSha256"] == sem.digest({k: v for k, v in data.items() if k != "datasetSha256"})
    assert data["featureOrigin"] == "reviewed-procedural-candidate-alpha"
    assert not data["sourceSegmentationInferred"] and not data["runtimePromotion"]
    assert all(len(x["vector"]) == 36 and len(x["mask24Hex"]) == 144 for x in data["examples"])
    result = parts.benchmark(data)
    assert result["status"] == "measured"
    assert result["trainSamples"] == result["validationSamples"] == result["sharedRoles"] == 2
    assert result["correct"] + result["wrong"] + result["abstained"] == 2
    assert not result["artApproved"]


def test_reject_unreviewed_and_family_leakage():
    manifest, inputs = corpus()
    load = lambda row: inputs[row["form"]]
    bad = deepcopy(manifest)
    bad["examples"][0]["receiptSha256"] = "0" * 64
    with pytest.raises(ValueError, match="exact recomputed"):
        parts.build(bad, load)
    bad = deepcopy(manifest)
    bad["examples"][2]["family"] = bad["examples"][0]["family"]
    with pytest.raises(ValueError, match="Family leakage"):
        parts.build(bad, load)


def test_reject_duplicate_shape_and_source():
    manifest, inputs = corpus()
    load = lambda row: inputs[row["form"]]
    bad = deepcopy(manifest)
    bad["examples"][2].update(form="p0", source="p0",
                              receiptSha256=bad["examples"][0]["receiptSha256"])
    with pytest.raises(ValueError, match="Source/family leakage"):
        parts.build(bad, load)
    form, raw = inputs["p2"]
    form["geometry"]["layers"] = deepcopy(inputs["p0"][0]["geometry"]["layers"])
    bad = deepcopy(manifest)
    bad["examples"][2]["receiptSha256"] = sem.digest(review.prepare(form, raw)[1])
    with pytest.raises(ValueError, match="across splits"):
        parts.build(bad, load)


def test_incomplete_dataset_does_not_claim_validation():
    manifest, inputs = corpus()
    manifest["examples"] = manifest["examples"][:1]
    result = parts.benchmark(parts.build(manifest, lambda row: inputs[row["form"]]))
    assert result["status"] == "insufficient_role_coverage"
    assert result["accuracyAll"] is None
    assert result["accuracyDecided"] is None
