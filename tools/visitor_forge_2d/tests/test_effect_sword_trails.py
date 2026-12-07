"""Contract, directional geometry, alpha and one-shot playback regression tests."""
import copy
import json
from pathlib import Path

import pytest
from PIL import Image

from visitor_forge_2d.effects.sword_trails import DIRECTIONS, render, run, validate

ROOT = Path(__file__).resolve().parents[1]


def recipe(kind):
    return json.loads((ROOT/"examples"/("sword_trail_"+kind+".json")).read_text())


@pytest.mark.parametrize("kind", ["steel", "fire", "energy"])
def test_export(kind, tmp_path):
    spec = recipe(kind)
    original = copy.deepcopy(spec)
    folder = tmp_path/"trail"
    manifest = run(spec, folder)
    assert spec == original
    assert manifest["rowOrder"] == list(DIRECTIONS)
    assert manifest["loop"] is False and manifest["anchor"] == "actorCenter"
    assert not manifest["artApproved"] and not manifest["runtimePromotion"]
    size, count = spec["size"], spec["frameCount"]
    assert manifest["pivot"] == [size/2, size/2]
    with Image.open(folder/"rgba8888.png") as full, Image.open(folder/"rgb565.png") as reduced:
        assert full.size == reduced.size == (size*count, size*8)
        assert full.getchannel("A").tobytes() == reduced.getchannel("A").tobytes()
        for row, direction in enumerate(DIRECTIONS):
            for frame in range(count):
                cell = full.crop((frame*size, row*size, (frame+1)*size, (row+1)*size))
                assert cell.tobytes() == render(spec, direction, frame).tobytes()
                alpha = cell.getchannel("A")
                box = alpha.getbbox()
                if frame in (0, count-1):
                    assert box is None
                else:
                    assert box is not None
                    assert 0 < box[0] < box[2] < size and 0 < box[1] < box[3] < size
                    assert alpha.getpixel((size//2, size//2)) == 0
        assert len(set(full.getchannel("A").getdata())) > 2
    assert all(f["bytes"] <= manifest["budgetBytes"] for f in manifest["formats"].values())
    assert json.loads((folder/"effect.json").read_text()) == manifest
    assert render(spec,"east",2).tobytes() != render(spec,"east",count//2).tobytes()
    with pytest.raises(ValueError):
        run(spec, folder)


def test_orientation_and_color_independence():
    spec = recipe("steel")
    frame = 3
    east = render(spec,"east",frame)
    west = render(spec,"west",frame)
    def center(image):
        size = image.width
        data = list(image.getchannel("A").getdata())
        return (sum((i%size)*a for i,a in enumerate(data))/sum(data),
                sum((i//size)*a for i,a in enumerate(data))/sum(data))
    ex, ey = center(east)
    wx, wy = center(west)
    mid = (spec["size"]-1)/2
    assert ex > mid > wx
    assert ex+wx == pytest.approx(2*mid, abs=.1)
    spec["clockwise"] = False
    rx, ry = center(render(spec,"east",frame))
    assert rx == pytest.approx(ex, abs=.1)
    assert ey+ry == pytest.approx(2*mid, abs=.1)
    spec["clockwise"] = True
    spec["baseColor"] = [25,180,90]
    variant = render(spec,"east",frame)
    assert variant.tobytes() != east.tobytes()
    assert variant.getchannel("A").tobytes() == east.getchannel("A").tobytes()


@pytest.mark.parametrize("field,value", [
    ("radius", float("nan")), ("thickness", .5), ("sweepDegrees", 360),
    ("trailFraction", 0), ("clockwise", 1), ("size", 1024), ("frameCount", 0),
    ("assetId", "../bad"), ("kind", "unknown"), ("baseColor", [0,256,2])])
def test_invalid(field, value):
    spec = recipe("steel")
    spec[field] = value
    with pytest.raises(ValueError):
        validate(spec)
