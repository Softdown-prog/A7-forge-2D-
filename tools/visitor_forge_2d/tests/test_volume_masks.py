import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_masks import validate_spec, view_masks, run
from visitor_forge_2d.volumetric import mesh, render

ROOT = Path(__file__).resolve().parents[1] / "examples"


def simple():
    recipe = {"contract": "A7_VOLUMETRIC_V1", "materials":{"red":[255,0,0],"blue":[0,0,255]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"front","kind":"box","material":"red","center":[0,-.5,1],"radii":[.3,.3,.3]},
                       {"id":"back","kind":"box","material":"blue","center":[0,.5,1],"radii":[.3,.3,.3]}]}
    spec = {"contract":"A7_VOLUME_MASK_SPEC_V1","slots":{"coat":["front"],"body":["back"]}}
    return recipe, spec


def test_depth_and_exact_partition():
    recipe, spec = simple()
    triangles = mesh(recipe)
    for direction, expected in (("south","coat"),("north","body")):
        beauty, ids, masks = view_masks(recipe, triangles, spec, direction, 96)
        assert beauty.tobytes() == render(recipe, triangles, direction, 96).tobytes()
        assert masks["slots"][expected].getpixel((48,48)) == 255
        other = "body" if expected == "coat" else "coat"
        assert masks["slots"][other].getpixel((48,48)) == 0
        assert ids.getpixel((0,0)) == (0,0,0)
        for family in masks.values():
            assert list(map(sum, zip(*(m.getdata() for m in family.values())))) == list(beauty.getchannel("A").getdata())
    with pytest.raises(ValueError, match="native resolution"):
        render(recipe, triangles, "south", 96, supersample=2, return_part_ids=True)


@pytest.mark.parametrize("slots", [{"coat":["front"]}, {"coat":["front"],"body":["front","back"]},
                                 {"../coat":["front"],"body":["back"]}, {"coat":["front"],"body":["unknown"]}])
def test_invalid_groups(slots):
    recipe, spec = simple()
    spec["slots"] = slots
    with pytest.raises(ValueError):
        validate_spec(recipe, spec)


def test_code_256_is_not_background():
    recipe, spec = simple()
    original = recipe["parts"][0]
    recipe["parts"] = [dict(original, id=f"p{i}", center=[0,10,1]) for i in range(255)]
    recipe["parts"].append(dict(original, id="visible"))
    spec["slots"] = {"hidden":[p["id"] for p in recipe["parts"][:-1]],"visible":["visible"]}
    beauty, ids, masks = view_masks(recipe, mesh(recipe), spec, "south", 48)
    assert ids.getpixel((24,24)) == (0,1,0)
    assert masks["slots"]["visible"].getpixel((24,24)) == 255


def test_pirate_export(tmp_path):
    from PIL import Image
    recipe = json.loads((ROOT/"volumetric_skeleton_pirate_03.json").read_text())
    spec = json.loads((ROOT/"volumetric_skeleton_pirate_03.masks.json").read_text())
    validate_spec(recipe, spec)
    result = run(recipe, spec, tmp_path/"masks", 48)
    assert len(result["objects"]) == 76
    assert len(result["groups"]["slots"]) == 7
    assert len(result["groups"]["regions"]) == 12
    assert len(result["groups"]["equipmentSlots"]) == 8
    assert len(result["groups"]["materials"]) == 16
    assert result["groups"]["equipmentSlots"]["bandana"] == ["bandana"]
    assert result["groups"]["equipmentSlots"]["sash"] == ["sash"]
    assert set(result["directions"]) == {"south","east","north","west"}
    for entry in result["directions"].values():
        with Image.open(tmp_path/"masks"/entry["beauty"]) as beauty:
            for family in result["groups"]:
                values = []
                for path in entry[family].values():
                    with Image.open(tmp_path/"masks"/path) as mask:
                        assert mask.mode == "L"
                        values.append(list(mask.getdata()))
                assert list(map(sum, zip(*values))) == list(beauty.getchannel("A").getdata())
    assert (tmp_path/"masks/model.obj").is_file()
    assert not result["artApproved"]


@pytest.mark.parametrize("family", ["regions", "equipmentSlots"])
@pytest.mark.parametrize("partition", [
    {"a": ["front"]}, {"a": ["front", "back"], "b": ["front"]},
    {"a": ["front", "unknown"]}, {"../escape": ["front", "back"]},
])
def test_optional_partition_invalid(family, partition):
    recipe, spec = simple()
    spec[family] = partition
    with pytest.raises(ValueError):
        validate_spec(recipe, spec)


def test_asset_binding_and_same_color_occlusion():
    recipe, spec = simple()
    recipe["assetId"] = "overlap"
    recipe["materials"]["blue"] = recipe["materials"]["red"][:]
    spec["assetId"] = "wrong"
    with pytest.raises(ValueError):
        validate_spec(recipe, spec)
    spec["assetId"] = "overlap"
    spec["regions"] = {"front_region": ["front"], "back_region": ["back"]}
    spec["equipmentSlots"] = {"front_item": ["front"], "back_item": ["back"]}
    triangles = mesh(recipe)
    for direction, expected in (("south", "front"), ("north", "back")):
        beauty, ids, masks = view_masks(recipe, triangles, spec, direction, 64)
        assert beauty.tobytes() == render(recipe, triangles, direction, 64).tobytes()
        assert masks["regions"][expected + "_region"].getpixel((32,32)) == 255
        assert masks["equipmentSlots"][expected + "_item"].getpixel((32,32)) == 255
        for family in masks.values():
            assert list(map(sum, zip(*(m.getdata() for m in family.values())))) == list(beauty.getchannel("A").getdata())
