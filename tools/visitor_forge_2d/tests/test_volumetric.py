import json
from pathlib import Path

import pytest
from visitor_forge_2d.volumetric import mesh, render, run, DIRECTIONS

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "volumetric_skeleton_pirate_01.json"


def pilot():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_four_views_are_deterministic_and_distinct(tmp_path):
    recipe = pilot()
    triangles = mesh(recipe)
    views = [render(recipe, triangles, d, 96) for d in DIRECTIONS]
    assert len({v.tobytes() for v in views}) == 4
    assert all(v.mode == "RGBA" and v.getbbox() for v in views)
    assert all(v.getpixel((0,0))[3] == 0 for v in views)
    assert views[0].tobytes() == render(recipe, triangles, "south", 96).tobytes()
    manifest = run(recipe, tmp_path, 96)
    assert manifest["triangles"] == len(triangles)
    assert not manifest["runtimePromotion"]
    assert (tmp_path / "model.obj").read_text().count("\nf ") == len(triangles)
    assert (tmp_path / "model.mtl").is_file()


def test_depth_is_not_draw_order():
    recipe = {"contract":"A7_VOLUMETRIC_V1","materials":{"near":[255,0,0],"far":[0,0,255]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"near","kind":"box","material":"near","center":[0,-.5,1],"radii":[.3,.3,.3]},
                       {"id":"far","kind":"box","material":"far","center":[0,.5,1],"radii":[.3,.3,.3]}]}
    triangles = mesh(recipe)
    a = render(recipe, triangles, "south", 96)
    b = render(recipe, list(reversed(triangles)), "south", 96)
    assert a.tobytes() == b.tobytes()
    r,g,b,alpha = a.getpixel((48,48))
    assert r > b and alpha == 255


def test_invalid_recipe():
    recipe = pilot()
    recipe["parts"][0]["radii"][0] = 0
    with pytest.raises(ValueError):
        mesh(recipe)
