"""Wizard V03 idle rig: exact bind geometry, dual support and active staff grip."""
import json
import math
from pathlib import Path

import pytest

from visitor_forge_2d.volume_animation import clip_samples, validate_clip
from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_masks import validate_spec
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"wizard"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def test_wizard_idle_rig_preserves_geometry():
    base=read("wizard_v03.recipe.json")
    recipe=read("wizard_v03.rigged.recipe.json")
    assert {k:v for k,v in recipe.items() if k!="rig"}==base
    assert compile_recipe(read("wizard_v03.rigged.form.json"))==recipe
    validate_spec(recipe,read("wizard_v03.masks.json"))
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    assert triangles==mesh(base)==rig.pose(triangles)
    assert set(rig.ik_chains)=={"arm_l","arm_r","leg_l","leg_r"}
    assert set(rig.skin_chains)=={"sleeve_l","sleeve_r"}
    assert rig.equipment_contacts["staff_grip"].chain=="arm_r"


def test_wizard_idle_active_grip_and_ground(capsys):
    recipe=read("wizard_v03.rigged.recipe.json")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    clip=read("wizard_v03.clips.json")[0]
    validate_clip(clip,rig)
    samples=list(clip_samples(triangles,rig,clip,include_endpoint=True))
    assert len(samples)==7
    assert samples[0].triangles==samples[-1].triangles
    assert any(s.triangles!=samples[0].triangles for s in samples[1:-1])
    staff=lambda ts:[t for t in ts if t[0].startswith("staff_")]
    first=staff(samples[0].triangles)
    # Fixed staff follows the stationary root, not the animated chest.
    max_staff_motion=max(math.dist(a,b) for s in samples
        for t,u in zip(first,staff(s.triangles),strict=True)
        for a,b in zip(t[2],u[2],strict=True))
    max_grip=max(s.equipment_contacts["staff_grip"] for s in samples)
    max_foot=max(v for s in samples for v in s.foot_residuals.values())
    assert max_staff_motion<1e-7
    assert max_grip<1e-6
    assert max_foot<1e-6
    for s in samples:
        assert set(s.foot_contacts)=={"boot_l","boot_r"}
        assert all(v==1 for v in s.foot_contacts.values())
        for chain in rig.ik_chains.values():
            for a,b in zip(chain.joints,chain.joints[1:]):
                assert math.dist(s.joints[a],s.joints[b])==pytest.approx(
                    math.dist(rig.joints[a].pivot,rig.joints[b].pivot),abs=1e-8)
    with capsys.disabled():
        print("A7_WIZARD_V03_IDLE_IK_METRICS "+json.dumps({
            "frames":6,"maxStaffMotion":max_staff_motion,
            "maxGripError":max_grip,"maxFootResidual":max_foot,
            "loopError":max(math.dist(samples[0].joints[j],samples[-1].joints[j]) for j in rig.joints)
        }),flush=True)


def test_wizard_v03_details_preserve_v02_and_slots():
    old=read("wizard_v02.recipe.json")
    new=read("wizard_v03.recipe.json")
    old_spec=read("wizard_v02.masks.json")
    spec=read("wizard_v03.masks.json")
    assert len(new["parts"])==72
    assert new["parts"][:len(old["parts"])]==old["parts"]
    assert new["camera"]==old["camera"]
    assert compile_recipe(read("wizard_v03.form.json"))==new
    validate_spec(new,spec)
    for slot,members in old_spec["slots"].items():
        assert set(members)<=set(spec["slots"][slot])
    by_id={p["id"]:p for p in new["parts"]}
    assert all(by_id[i]["material"]=="robe" for i in spec["slots"]["robe_and_cape"])
    assert all(by_id[i]["material"]=="hat" for i in spec["slots"]["hat"])
    assert {"hat_gem","hat_brim_piping","necklace_pendant","staff_grip_wrap",
            "staff_crystal_cage_band","wrist_cuff_rim_l","skirt_side_embroidery_r"}<=set(spec["slots"]["fixed"])
    assert set(spec["slots"])=={"robe_and_cape","hat","fixed"}
