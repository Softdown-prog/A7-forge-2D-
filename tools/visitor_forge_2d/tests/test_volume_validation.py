import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_validation import validate_recipe
from visitor_forge_2d.volume_design_form import assess, compile_recipe
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "examples"


def pilot():
    return json.loads((ROOT / "volumetric_skeleton_pirate_01.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("path, value, match", [
    (("camera", "span"), "5", r"recipe.camera.span"),
    (("camera", "elevation"), True, r"recipe.camera.elevation"),
    (("camera", "elevation"), 90, r"recipe.camera.elevation"),
    (("camera", "target"), [0, 1], r"recipe.camera.target"),
    (("materials", "bone", 0), 256, r"recipe.materials.bone"),
    (("materials", "bone", 0), True, r"recipe.materials.bone"),
    (("parts", 0, "radii", 0), -1, r"recipe.parts\[0\].radii\[0\]"),
    (("parts", 0, "center", 2), float("nan"), r"recipe.parts\[0\].center"),
    (("parts", 0, "kind"), "sphere", r"recipe.parts\[0\].kind"),
    (("parts", 0, "raduis"), [1, 1, 1], r"recipe.parts\[0\].raduis"),
    (("materialProfiles", "bone", "texture"), "cloth", r"recipe.materialProfiles.bone.texture"),
    (("lighting", "shadows"), "false", r"recipe.lighting.shadows"),
])
def test_invalid_native_types(path, value, match):
    recipe = pilot()
    target = recipe
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(ValueError, match=match):
        mesh(recipe)


def test_pirate_is_unchanged():
    recipe = pilot()
    assert validate_recipe(recipe) == recipe
    assert mesh(recipe)
    form = json.loads((ROOT / "volumetric_skeleton_pirate_01.form.json").read_text(encoding="utf-8"))
    assert compile_recipe(form) == recipe
    form["regions"]["head"]["parts"][0]["radii"][2] = "large"
    report = assess(form)
    assert not report["readyToCompile"]
    assert any("regions.head.parts[0].radii[2]" in issue for issue in report["issues"])


def test_tube_and_missing_fields():
    recipe = pilot()
    tube = next(p for p in recipe["parts"] if p["kind"] == "tube")
    tube["sides"] = 12.0
    with pytest.raises(ValueError, match="sides"):
        validate_recipe(recipe)
    del recipe["camera"]["target"]
    with pytest.raises(ValueError, match="camera.target"):
        validate_recipe(recipe)
