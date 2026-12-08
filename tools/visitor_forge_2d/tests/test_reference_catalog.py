"""Versioned legacy catalog and archive verifier regressions."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

import pytest
from PIL import Image

from visitor_forge_2d.reference_catalog import load_catalog, verify_archive

ROOT = Path(__file__).resolve().parents[1] / "projects/terrania/references/legacy"


def test_legacy_catalog_contract():
    data, records = load_catalog(ROOT)
    assert data["sourceCount"] == 16
    assert data["regionCount"] == 481
    assert data["sourceBytesVersioned"] is False
    assert len(data["duplicates"]) == 4
    totals = {}
    for entry, evidence in records:
        category = entry["id"].split("/")[0]
        totals[category] = totals.get(category, 0) + len(evidence)
        for region in evidence:
            assert len(region["meanRgb"]) == 3
            assert 1 <= len(region["paletteRgb"]) <= 4
            assert len(region["edgeMeanRgbNESW"]) == 4
            assert 0 <= region["meanAbsGradient"] <= 255
    assert totals == {"mounts":112, "terrain":328, "vegetation":27,
                      "objects":12, "creatures":1, "scenes":1}


def test_external_archive_roundtrip_and_tampering(tmp_path):
    image = Image.new("RGB", (8,8), (30,90,120))
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    raw = buf.getvalue()
    sha = lambda b: hashlib.sha256(b).hexdigest()
    name = "objects/example"
    box = [1,1,7,7]
    region = {"id":"one","box":box}
    row = {"id":name,"sourceSha256":sha(raw),"sourcePath":name+"/source.png",
           "evidencePath":name+"/evidence.json","sourceSize":[8,8],"sourceBytes":len(raw),
           "regionCount":1,"regions":[region]}
    data = {"contract":"A7_LEGACY_REFERENCE_CATALOG_V1","sourceCount":1,"regionCount":1,
            "artApproved":False,"runtimePromotion":False,"datasets":[row]}
    (tmp_path/name).mkdir(parents=True)
    (tmp_path/"catalog.json").write_text(json.dumps(data))
    evidence = [{**region,"rgbSha256":sha(image.crop(box).tobytes())}]
    (tmp_path/row["evidencePath"]).write_text(json.dumps(evidence))
    archive = tmp_path/"test.zip"
    with zipfile.ZipFile(archive,"w") as z:
        z.writestr(row["sourcePath"],raw)
    result = verify_archive(tmp_path,archive)
    assert result["verifiedSources"] == result["verifiedRegions"] == 1
    evidence[0]["rgbSha256"] = "0"*64
    (tmp_path/row["evidencePath"]).write_text(json.dumps(evidence))
    with pytest.raises(ValueError,match="Crop hash mismatch"):
        verify_archive(tmp_path,archive)
    with zipfile.ZipFile(archive,"w") as z:
        z.writestr(row["sourcePath"],raw[:-1]+bytes([raw[-1]^1]))
    with pytest.raises(ValueError,match="Source hash mismatch"):
        verify_archive(tmp_path,archive)
