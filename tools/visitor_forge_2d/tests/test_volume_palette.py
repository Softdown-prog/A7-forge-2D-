"""Color adjustments are opt-in, deterministic and independent of geometry."""
import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_materials import base_color, settings
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render, export_obj
from visitor_forge_2d.volume_pirate_walk import walk_frames

ROOT = Path(__file__).resolve().parents[1] / "examples"


def pilot(version, form=False):
    suffix = ".form" if form else ""
    return json.loads((ROOT / f"volumetric_skeleton_pirate_{version:02}{suffix}.json").read_text(encoding="utf-8"))


def test_chroma_bounds_and_neutral_identity():
    rgb = (60, 120, 190)
    assert base_color(rgb) == rgb
    assert base_color((128, 128, 128), 2) == pytest.approx((128, 128, 128))
    gray = base_color(rgb, 0)
    assert max(gray) == min(gray)
    vivid = base_color(rgb, 1.4)
    assert max(vivid)-min(vivid) > max(rgb)-min(rgb)
    for color in (rgb, (255, 0, 0), (0, 255, 255), (0, 0, 0), (255, 255, 255)):
        adjusted = base_color(color, 2)
        assert all(0 <= c <= 255 for c in adjusted)
        weights = (.2126, .7152, .0722)
        assert sum(a*b for a,b in zip(adjusted, weights)) == pytest.approx(sum(a*b for a,b in zip(color, weights)))


@pytest.mark.parametrize("value", [-.1, 2.1, True, "1.2", float("nan")])
def test_invalid_saturation(value):
    recipe = pilot(2)
    recipe["materialProfiles"]["navy"]["saturation"] = value
    with pytest.raises(ValueError, match="saturation"):
        mesh(recipe)
    with pytest.raises(ValueError, match="saturation"):
        settings(recipe)


def test_default_recipe_unchanged():
    old = pilot(2)
    explicit = copy.deepcopy(old)
    for profile in explicit["materialProfiles"].values():
        profile["saturation"] = 1
    triangles = mesh(old)
    assert render(old, triangles, "south", 48).tobytes() == render(explicit, triangles, "south", 48).tobytes()


def test_vivid_recipe_preserves_geometry_and_motion(tmp_path):
    old, new = pilot(2), pilot(3)
    assert compile_recipe(pilot(3, form=True)) == new
    assert len(new["materials"]) == 16
    assert old["lighting"] == new["lighting"]
    assert old["camera"] == new["camera"]
    assert [(p, v) for p, _, v in mesh(old)] == [(p, v) for p, _, v in mesh(new)]
    for before, after in zip(walk_frames(old), walk_frames(new), strict=True):
        assert [(p,v) for p,_,v in before] == [(p,v) for p,_,v in after]
    for direction in DIRECTIONS:
        before = render(old, mesh(old), direction, 48)
        after = render(new, mesh(new), direction, 48)
        assert before.getchannel("A").tobytes() == after.getchannel("A").tobytes()
        assert before.tobytes() != after.tobytes()
    export_obj(new, mesh(new), tmp_path)
    expected = base_color(new["materials"]["navy"], new["materialProfiles"]["navy"]["saturation"])
    assert ("newmtl navy\nKd "+" ".join(f"{v/255:.6f}" for v in expected)) in (tmp_path/"model.mtl").read_text()
