"""Knight's first authored rig and gait; no changes to the generic IK engine."""
import json
import math
from pathlib import Path

import pytest

from visitor_forge_2d.volume_animation import clip_samples, validate_clip
from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_masks import validate_spec
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania" / "knight"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def edges(triangles, part):
    return [math.dist(a,b) for name,_,vertices in triangles if name==part
            for a,b in zip(vertices,vertices[1:]+vertices[:1])]


def test_knight_rig_preserves_geometry_and_mask_ids():
    original=read("knight_v01.recipe.json")
    recipe=read("knight_v01.rigged.recipe.json")
    assert {k:v for k,v in recipe.items() if k!="rig"}==original
    assert compile_recipe(read("knight_v01.rigged.form.json"))==recipe
    validate_spec(recipe,read("knight_v01.masks.json"))
    triangles=mesh(recipe)
    assert triangles==mesh(original)
    rig=rig_for_recipe(recipe,triangles)
    assert rig.pose(triangles)==triangles
    assert set(rig.ik_chains)=={"leg_l","leg_r","arm_l","arm_r"}


@pytest.mark.parametrize("name,count",[("idle",6),("walk",8)])
def test_knight_ik_loops_and_rigid_equipment(name,count,capsys):
    recipe=read("knight_v01.rigged.recipe.json")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    clip=next(c for c in read("knight_v01.clips.json") if c["id"]==name)
    validate_clip(clip,rig)
    samples=list(clip_samples(triangles,rig,clip,include_endpoint=True))
    assert len(samples)==count+1
    assert samples[0].joints.keys()==samples[-1].joints.keys()
    loop_error=max(math.dist(samples[0].joints[j],samples[-1].joints[j]) for j in rig.joints)
    assert loop_error<1e-7
    assert any(s.triangles!=samples[0].triangles for s in samples[1:-1])
    parts=read("knight_v01.masks.json")["slots"]
    rigid={part:edges(triangles,part) for slot in ("sword","shield") for part in parts[slot]}
    residuals=[]
    penetration=[]
    for sample in samples:
        assert all(v<1e-8 for v in sample.equipment_contacts.values())
        assert set(sample.equipment_contacts)=={"sword_grip","shield_grip"}
        for part,lengths in rigid.items():
            assert edges(sample.triangles,part)==pytest.approx(lengths,abs=1e-8)
        for chain in rig.ik_chains.values():
            for a,b in zip(chain.joints,chain.joints[1:]):
                assert math.dist(sample.joints[a],sample.joints[b])==pytest.approx(
                    math.dist(rig.joints[a].pivot,rig.joints[b].pivot),abs=1e-8)
        residuals.extend(v for part,v in sample.foot_residuals.items()
                         if sample.foot_contacts[part]>=.999999)
        penetration.append(max(0.,-min(v[2] for part,_,vs in sample.triangles
                                       if part in clip["groundParts"] for v in vs)))
    assert residuals and all(math.isfinite(v) for v in residuals+penetration)
    if name=="idle":
        assert max(residuals)<1e-6
        assert all(len(s.foot_contacts)==2 for s in samples)
    with capsys.disabled():
        print("A7_KNIGHT_IK_METRICS "+json.dumps({"clip":name,"frames":count,
              "loopError":loop_error,"maxFullContactResidual":max(residuals),
              "maxGroundPenetration":max(penetration),
              "maxEquipmentError":max(v for s in samples for v in s.equipment_contacts.values())}),flush=True)
