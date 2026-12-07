"""Detailed V4 mask partitions and rigid attachment invariants."""
import json
from pathlib import Path

from visitor_forge_2d.volume_abyssal_rig import abyssal_rig
from visitor_forge_2d.volume_masks import groups, view_masks
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"examples"
STEM="volumetric_abyssal_pirate_04"


def load(suffix):
    return json.loads((ROOT/(STEM+suffix+".json")).read_text())


def test_detail_and_rig():
    recipe=load("")
    triangles=mesh(recipe)
    rig=abyssal_rig(recipe,triangles)
    assert rig.pose(triangles)==triangles
    assert len([p for p in recipe["parts"] if p["id"].startswith("scale_r_")])==16
    assert rig.bindings["blade_patina"]=="wrist_r"
    for name,joint in rig.bindings.items():
        if name.startswith(("scale_r_", "abyss_spot_")):
            assert joint=="elbow_r"
    def vertices(mesh_,part):
        return [vs for name,_,vs in mesh_ if name==part]
    posed=rig.pose(triangles,{"tentacle_2":(15,8,0),"elbow_r":(20,0,0)})
    for part in ("tentacle_2","scale_r_0_0","abyss_spot_0","blade_patina"):
        assert vertices(posed,part)!=vertices(triangles,part)
    for part in ("tentacle_3","arm_l","sole_l"):
        assert vertices(posed,part)==vertices(triangles,part)


def test_masks_cover_visible_pixels():
    recipe,spec=load(""),load(".masks")
    grouped=groups(recipe,spec)
    assert set(grouped)=={"slots","regions","materials","equipmentSlots"}
    emissive={p["id"] for p in recipe["parts"]
              if recipe["materialProfiles"].get(p["material"],{}).get("emission",0)>0}
    assert set(grouped["slots"]["bioluminescence"])==emissive
    triangles=mesh(recipe)
    rig=abyssal_rig(recipe,triangles)
    posed=rig.pose(triangles,{"head":(0,0,10),"elbow_r":(12,0,0),"tentacle_0":(10,0,0)})
    for direction in ("south","east"):
        beauty,ids,masks=view_masks(recipe,posed,spec,direction,96)
        coverage=[bool(a) for a in beauty.getchannel("A").getdata()]
        for family,entries in masks.items():
            assert [sum(v for v in px) for px in zip(*(im.getdata() for im in entries.values()))]==[255*int(a) for a in coverage]
        assert set(ids.getdata())!={(0,0,0)}
