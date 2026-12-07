"""Area spell contract, temporal envelope and exact transparent export."""
import copy
import json
from pathlib import Path

import pytest
from PIL import Image

from visitor_forge_2d.effects.area_spells import render, run, validate

ROOT = Path(__file__).resolve().parents[1]


def recipe(kind):
    return json.loads((ROOT/"examples"/("area_spell_"+kind+".json")).read_text())


@pytest.mark.parametrize("kind", ["fire", "frost", "arcane"])
def test_area_spell_export(kind, tmp_path):
    spec = recipe(kind)
    original = copy.deepcopy(spec)
    result = run(spec, tmp_path/"effect")
    assert spec == original
    assert result["rowOrder"] == ["center"] and result["loop"] is False
    assert result["anchor"] == "groundCenter"
    assert not result["runtimePromotion"] and not result["artApproved"]
    size, count = spec["size"], spec["frameCount"]
    assert result["pivot"] == [size/2, size/2]
    with Image.open(tmp_path/"effect"/"rgba8888.png") as full, Image.open(tmp_path/"effect"/"rgb565.png") as reduced:
        assert full.size == reduced.size == (size*count, size)
        assert full.getchannel("A").tobytes() == reduced.getchannel("A").tobytes()
        for frame in range(count):
            cell = full.crop((frame*size, 0, (frame+1)*size, size))
            assert cell.tobytes() == render(spec, "center", frame).tobytes()
            box = cell.getchannel("A").getbbox()
            if frame in (0, count-1):
                assert box is None
            else:
                assert box is not None
                assert 0 < box[0] < box[2] < size
                assert 0 < box[1] < box[3] < size
        assert len(set(full.getchannel("A").getdata())) > 2
    assert render(spec, "center", 2).tobytes() != render(spec, "center", count//2).tobytes()
    assert all(f["bytes"] <= result["budgetBytes"] for f in result["formats"].values())
    assert json.loads((tmp_path/"effect"/"effect.json").read_text()) == result
    with pytest.raises(ValueError):
        run(spec, tmp_path/"effect")


@pytest.mark.parametrize("field,value", [
    ("radius", 1), ("radius", float("nan")), ("groundAspect", False),
    ("size", 512), ("frameCount", 2), ("assetId", "../escape"),
    ("kind", "unknown"), ("accentColor", [1, 2, 300])])
def test_invalid(field, value):
    spec = recipe("fire")
    spec[field] = value
    with pytest.raises(ValueError):
        validate(spec)


def test_color_independent_coverage_and_distinct_shapes():
    fire, frost, arcane = [recipe(k) for k in ("fire", "frost", "arcane")]
    images = [render(s, "center", 5) for s in (fire, frost, arcane)]
    assert len({im.getchannel("A").tobytes() for im in images}) == 3
    fire["baseColor"] = [12, 230, 70]
    variant = render(fire, "center", 5)
    assert variant.tobytes() != images[0].tobytes()
    assert variant.getchannel("A").tobytes() == images[0].getchannel("A").tobytes()
    with pytest.raises(ValueError):
        render(fire, "east", 5)
