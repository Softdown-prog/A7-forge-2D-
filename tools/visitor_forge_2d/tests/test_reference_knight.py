"""Independent knight fixture: re-extract from the original source."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from visitor_forge_2d.reference_detail import pack, unpack
from visitor_forge_2d.reference_extract import extract
from visitor_forge_2d.reference_fit import reference_mask

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"
KNIGHT = ROOT / "knight"


def read(name):
    return json.loads((KNIGHT / name).read_text(encoding="utf-8"))


def test_knight_reference_reproducible(tmp_path):
    report = read("reference.summary.json")
    layout = read("reference.layout.json")
    detail = read("reference.detail.json")
    source = KNIGHT / "source.webp"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == report["sourceSha256"]
    assert report["sourceSha256"] == detail["sourceSha256"]
    wizard = json.loads((ROOT / "wizard/reference.summary.json").read_text())
    assert report["sourceSha256"] != wizard["sourceSha256"]
    expected = {"idle":6, "walk":8, "attack":8, "get_hit":4, "death":6}
    assert Counter(f["action"] for f in report["frames"]) == expected
    assert len(report["frames"]) == 32
    output = tmp_path / "knight"
    measured = extract(source, layout, output)
    assert measured["sourceSha256"] == report["sourceSha256"]
    assert measured["size"] == report["size"]
    assert measured["segmentation"] == report["segmentation"]
    assert [{k:v for k,v in f.items() if k != "mask"} for f in measured["frames"]] == report["frames"]
    rebuilt = pack(output)
    assert rebuilt["maskSha256"] == detail["maskSha256"]
    decoded = unpack(detail)
    assert decoded == unpack(rebuilt)
    assert list(decoded) == [(f["action"], f["index"]) for f in layout["frames"]]
    for frame in report["frames"]:
        action,index = frame["action"],frame["index"]
        assert decoded[action,index]
        with reference_mask(report,action,index,detail=detail) as mask:
            assert mask.size == (frame["box"][2]-frame["box"][0],
                                 frame["box"][3]-frame["box"][1])
            assert mask.getbbox()
    assert not report["rigInferred"] and not report["artApproved"]
