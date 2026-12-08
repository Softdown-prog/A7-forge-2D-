"""Reference regression for three related spell sheets."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest
from visitor_forge_2d.reference_extract import extract
from visitor_forge_2d.reference_detail import pack, unpack

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"
CASES = [
    ("wizard_fire_area", "area", 11),
    ("wizard_green", "projectile", 7),
    ("wizard_gold", "projectile", 7),
]


def read(folder, name):
    return json.loads((folder / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name,attack_type,edge_count", CASES)
def test_spell_reference_reproducible(tmp_path, name, attack_type, edge_count):
    folder = ROOT / name
    source = folder / "source.webp"
    report = read(folder, "reference.summary.json")
    detail = read(folder, "reference.detail.json")
    layout = read(folder, "reference.layout.json")
    notes = read(folder, "reference.review-notes.json")
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == report["sourceSha256"] == detail["sourceSha256"] == notes["sourceSha256"]
    assert notes["attackType"] == attack_type
    assert notes["idleContainsVfx"] and not notes["semanticMasksApproved"]
    assert set(notes["geometryFitExcludedActions"]) == {"attack", "get_hit", "death"}
    assert not report["rigInferred"] and not report["artApproved"]
    assert Counter(f["action"] for f in report["frames"]) == {
        "idle": 6, "walk": 8, "attack": 8, "get_hit": 4, "death": 6}
    assert len(report["frames"]) == 32
    actual = extract(source, layout, tmp_path / "extracted")
    assert actual["sourceSha256"] == sha
    assert actual["size"] == report["size"] == [1536, 864]
    assert actual["segmentation"] == report["segmentation"]
    assert [{k:v for k,v in f.items() if k != "mask"}
            for f in actual["frames"]] == report["frames"]
    rebuilt = pack(tmp_path / "extracted")
    assert rebuilt["maskSha256"] == detail["maskSha256"]
    decoded = unpack(detail)
    assert decoded == unpack(rebuilt)
    assert len(decoded) == 32 and all(decoded.values())
    inset = layout["inset"]
    border = []
    for f, diagnostic in zip(actual["frames"], notes["componentDiagnostics"], strict=True):
        assert (f["action"], f["index"]) == (diagnostic["action"], diagnostic["index"])
        assert sum(c["pixels"] for c in diagnostic["components"]) == f["pixels"]
        x0,y0,x1,y1 = f["box"]
        a,b,c,d = f["bounds"]
        touches = a == inset or b == inset or c == x1-x0-inset or d == y1-y0-inset
        assert touches == diagnostic["touchesInset"]
        if touches:
            border.append((f["action"], f["index"]))
    assert len(border) == edge_count
    print("A7_SPELL_REFERENCE", name, "frames=32", "border=", border)


def test_spell_variants_have_distinct_sources_and_shared_layout():
    folders = [ROOT / name for name, _, _ in CASES]
    hashes = [read(f, "reference.summary.json")["sourceSha256"] for f in folders]
    assert len(set(hashes)) == 3
    layouts = [read(f, "reference.layout.json") for f in folders]
    assert layouts[0] == layouts[1] == layouts[2]
