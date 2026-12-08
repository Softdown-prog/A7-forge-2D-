"""Third reference fixture, deliberately independent of the existing wizard."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from visitor_forge_2d.reference_detail import pack, unpack
from visitor_forge_2d.reference_extract import extract

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"
REF = ROOT / "wizard_fire_reference"


def read(name):
    return json.loads((REF / name).read_text(encoding="utf-8"))


def test_fire_wizard_reference_reproducible(tmp_path):
    layout = read("reference.layout.json")
    report = read("reference.summary.json")
    detail = read("reference.detail.json")
    notes = read("reference.review-notes.json")
    source = REF / "source.webp"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == report["sourceSha256"]
    assert report["sourceSha256"] == detail["sourceSha256"] == notes["sourceSha256"]
    for other in ("knight", "wizard"):
        previous = json.loads((ROOT / other / "reference.summary.json").read_text())
        assert report["sourceSha256"] != previous["sourceSha256"]
    assert Counter(f["action"] for f in report["frames"]) == {
        "idle":6, "walk":8, "attack":8, "get_hit":4, "death":6}
    output = tmp_path / "fire_reference"
    measured = extract(source, layout, output)
    assert measured["sourceSha256"] == report["sourceSha256"]
    assert measured["size"] == report["size"]
    assert measured["segmentation"] == report["segmentation"]
    assert [{k:v for k,v in f.items() if k != "mask"} for f in measured["frames"]] == report["frames"]
    rebuilt = pack(output)
    assert rebuilt["maskSha256"] == detail["maskSha256"]
    decoded = unpack(detail)
    assert decoded == unpack(rebuilt)
    assert len(decoded) == 32 and all(decoded.values())
    assert list(decoded) == [(f["action"], f["index"]) for f in layout["frames"]]
    assert not report["rigInferred"] and not report["artApproved"]
    assert not notes["semanticMasksApproved"] and notes["idleContainsVfx"]
    assert set(notes["geometryFitExcludedActions"]) == {"attack","get_hit","death"}
    for f,d in zip(report["frames"],notes["componentDiagnostics"],strict=True):
        assert (f["action"],f["index"]) == (d["action"],d["index"])
        assert sum(c["pixels"] for c in d["components"]) == f["pixels"]
