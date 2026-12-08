"""Reproduce the composite wizard/griffin reference without inferring a rig."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from visitor_forge_2d.reference_extract import extract
from visitor_forge_2d.reference_detail import pack, unpack

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania" / "wizard_griffin"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def test_wizard_griffin_reference_reproducible(tmp_path):
    layout = read("reference.layout.json")
    summary = read("reference.summary.json")
    detail = read("reference.detail.json")
    notes = read("reference.review-notes.json")
    source = ROOT / "source.webp"
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == summary["sourceSha256"] == detail["sourceSha256"] == notes["sourceSha256"]
    assert Counter(f["action"] for f in summary["frames"]) == {
        "idle":6, "walk":8, "run":8, "attack":8, "get_hit":4, "death":6}
    output = tmp_path / "reference"
    actual = extract(source, layout, output)
    assert actual["sourceSha256"] == sha
    assert actual["size"] == summary["size"] == [1536,864]
    assert actual["segmentation"] == summary["segmentation"]
    assert [{k:v for k,v in f.items() if k != "mask"} for f in actual["frames"]] == summary["frames"]
    rebuilt = pack(output)
    assert rebuilt["maskSha256"] == detail["maskSha256"]
    assert unpack(rebuilt) == unpack(detail)
    assert len(unpack(detail)) == 40
    assert all(unpack(detail).values())
    assert not notes["semanticMasksApproved"]
    assert not summary["rigInferred"] and not summary["artApproved"]
    assert notes["mountedMotionCandidateActions"] == ["idle","walk","run"]
    assert notes["geometryFitExcludedActions"] == ["attack","get_hit","death"]
    assert sum(d["touchesInset"] for d in notes["diagnostics"]) == 6
