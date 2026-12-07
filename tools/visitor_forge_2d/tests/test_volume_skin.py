"""Skinned chains retain welded vertices, object identity and mask ownership."""
import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_rig import Joint, Rig
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volume_masks import view_masks
from visitor_forge_2d.volumetric import DIRECTIONS, mesh

ROOT = Path(__file__).resolve().parents[1] / "examples"


def test_linear_weights_and_shared_vertices():
    joints = [Joint("base", (0,0,0)), Joint("mid", (1,0,0), "base"),
              Joint("tip", (2,0,0), "mid")]
    rig = Rig(joints, {"tube": "base"}, skin_chains={"tube": ["base", "mid", "tip"]})
    p = (.5,0,0)
    triangles = [("tube","m",((0,0,0),p,(2,0,0))),
                 ("tube","m",(p,(1,0,0),(1,1,0)))]
    assert rig.skin_chains["tube"].weights(p) == (("base",.5),("mid",.5))
    assert rig.pose(triangles) == triangles
    posed = rig.pose(triangles, {"mid": (0,0,90)})
    assert posed[0][2][0] == (0,0,0)
    assert posed[0][2][1] == pytest.approx((.75,-.25,0))
    assert posed[0][2][1] == posed[1][2][0]
    assert posed[0][2][2] == pytest.approx((1,1,0))
    assert posed == rig.pose(triangles, {"mid": (0,0,90)})
    rigid = Rig(joints, {"tube":"base"})
    assert rig.pose(triangles, {"base": (0,0,20)}) == rigid.pose(triangles, {"base": (0,0,20)})
    assert rig.pose(triangles, translation=(1,2,3)) == rigid.pose(triangles, translation=(1,2,3))


def tube_recipe():
    return {"contract":"A7_VOLUMETRIC_V1","assetId":"flexible_demo",
            "camera":{"elevation":28,"span":4,"target":[0,0,1]},
            "materials":{"skin":[60,180,150]},
            "parts":[{"id":"tail","kind":"tube","material":"skin",
                      "points":[[0,0,0],[0,0,.5],[0,0,1],[0,0,1.5],[0,0,2]],
                      "radii":[.18,.16,.13,.09,.05],"sides":12}],
            "rig":{"contract":"A7_VOLUME_RIG_V1",
                   "joints":[{"name":"base","pivot":[0,0,0],"parent":None},
                             {"name":"mid","pivot":[0,0,1],"parent":"base"},
                             {"name":"tip","pivot":[0,0,2],"parent":"mid"}],
                   "bindings":{"tail":"base"},
                   "skinChains":{"tail":["base","mid","tip"]}}}


@pytest.mark.parametrize("chain", [["mid","tip"],["base","tip"],["base","mid","mid"],
                                   ["base","missing"],["base"],"base"])
def test_invalid_chain(chain):
    recipe = tube_recipe()
    recipe["rig"]["skinChains"]["tail"] = chain
    with pytest.raises(ValueError, match="rig"):
        mesh(recipe)


def test_invalid_part_and_degenerate_segment():
    recipe = tube_recipe()
    recipe["rig"]["skinChains"]["absent"] = ["base","mid"]
    with pytest.raises(ValueError, match="rig"):
        mesh(recipe)
    recipe = tube_recipe()
    recipe["rig"]["joints"][1]["pivot"] = [0,0,0]
    with pytest.raises(ValueError, match="rig"):
        mesh(recipe)


def test_flexible_tube_four_views_and_masks():
    recipe = tube_recipe()
    original = copy.deepcopy(recipe)
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    posed = rig.pose(triangles, {"mid":(25,35,0),"tip":(-15,20,0)})
    assert posed != triangles and rig.pose(triangles) == triangles
    assert [(p,m) for p,m,_ in posed] == [(p,m) for p,m,_ in triangles]
    welded = {}
    for (_,_,before),(_,_,after) in zip(triangles,posed,strict=True):
        for v,w in zip(before,after):
            assert welded.setdefault(v,w) == w
    spec = {"contract":"A7_VOLUME_MASK_SPEC_V1","slots":{"body":["tail"]}}
    for direction in DIRECTIONS:
        beauty, ids, masks = view_masks(recipe,posed,spec,direction,64)
        assert beauty.getbbox()
        assert masks["slots"]["body"].tobytes() == beauty.getchannel("A").tobytes()
        assert set(ids.getdata()) <= {(0,0,0),(1,0,0)}
    assert recipe == original


def test_v4_tentacle_opt_in_keeps_other_parts():
    recipe = json.loads((ROOT/"volumetric_abyssal_pirate_04.json").read_text())
    part = next(p for p in recipe["parts"] if p["id"] == "tentacle_0")
    recipe["rig"]["joints"].extend([
        {"name":"tentacle_mid","pivot":part["points"][2],"parent":"tentacle_0"},
        {"name":"tentacle_tip","pivot":part["points"][-1],"parent":"tentacle_mid"}])
    recipe["rig"]["skinChains"] = {"tentacle_0":["tentacle_0","tentacle_mid","tentacle_tip"]}
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe,triangles)
    posed = rig.pose(triangles,{"tentacle_mid":(35,10,0),"tentacle_tip":(-15,0,10)})
    assert rig.pose(triangles) == triangles
    assert any(a != b for a,b in zip(triangles,posed) if a[0]=="tentacle_0")
    assert all(a == b for a,b in zip(triangles,posed) if a[0]!="tentacle_0")
