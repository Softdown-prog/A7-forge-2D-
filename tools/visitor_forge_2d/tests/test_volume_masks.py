"""Ownership comes from the same depth decision as beauty, never RGB thresholds."""
import copy
import json
from pathlib import Path

import pytest
from PIL import Image

from visitor_forge_2d.volume_masks import mask_index, run, validate_masks
from visitor_forge_2d.volumetric import mesh, render

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def pilot():
    return tuple(json.loads((EXAMPLES/f"volumetric_skeleton_pirate_03{suffix}.json").read_text())
                 for suffix in ("", ".masks"))


def test_same_color_occlusion():
    recipe = {"contract":"A7_VOLUMETRIC_V1","assetId":"overlap","materials":{"same":[100,100,100]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"near","kind":"box","material":"same","center":[0,-.5,1],"radii":[.5,.3,.5]},
                       {"id":"far","kind":"box","material":"same","center":[0,.5,1],"radii":[.3,.3,.3]}]}
    triangles = mesh(recipe)
    for direction, expected in (("south",1),("north",2)):
        beauty, owners = render(recipe, triangles, direction, 64, with_part_ids=True)
        assert owners[32*64+32] == expected
        assert beauty.tobytes() == render(recipe, triangles, direction, 64).tobytes()
        assert all(bool(i) == bool(a) for i,a in zip(owners, beauty.getchannel("A").getdata()))
    with pytest.raises(ValueError, match="supersample"):
        render(recipe, triangles, "south", 64, supersample=2, with_part_ids=True)


def test_pirate_partitions():
    recipe, definition = pilot()
    index, groups = mask_index(recipe, definition)
    assert len(index) == 76 and len(groups["slots"]) == 8
    assert len(groups["materials"]) == 16
    assert index["blade"] in groups["slots"]["weapon"]
    assert index["boot_r"] in groups["slots"]["boots"]
    assert index["sash"] in groups["slots"]["sash"]
    for partition in groups.values():
        assert sorted(i for members in partition.values() for i in members) == list(range(1,77))


@pytest.mark.parametrize("change", ["unknown","duplicate","missing","wrong_asset","bad_path"])
def test_reject_invalid_partition(change):
    recipe, definition = pilot()
    definition = copy.deepcopy(definition)
    if change == "unknown":
        definition["slots"]["body"].append("missing_part")
    elif change == "duplicate":
        definition["slots"]["body"].append(definition["slots"]["hat"][0])
    elif change == "missing":
        definition["slots"]["body"].pop()
    elif change == "wrong_asset":
        definition["assetId"] = "wrong"
    else:
        definition["slots"]["../escape"] = definition["slots"].pop("hat")
    with pytest.raises(ValueError):
        validate_masks(recipe, definition)


def test_export_mask_coverage(tmp_path):
    recipe, definition = pilot()
    output = tmp_path/"masks"
    manifest = run(recipe, definition, output, size=48)
    for direction, view in manifest["views"].items():
        folder = output/direction
        with Image.open(folder/view["beauty"]) as beauty, Image.open(folder/view["partIds"]) as ids:
            alpha = list(beauty.getchannel("A").getdata())
            values = [r+256*g for r,g,b in ids.getdata()]
            assert all(bool(v)==bool(a) for v,a in zip(values,alpha))
        for kind, partition in view["masks"].items():
            coverage = [0]*len(alpha)
            for name, path in partition.items():
                with Image.open(folder/path) as mask:
                    assert mask.mode == "L"
                    expected = set(manifest["groups"][kind][name])
                    for i, value in enumerate(mask.getdata()):
                        assert value == (255 if values[i] in expected else 0)
                        coverage[i] += value
            assert coverage == alpha
