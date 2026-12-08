"""Wizard V03 walk pilot: planted feet, active grip, closed cycle."""
import json
import math
from pathlib import Path

import pytest
from visitor_forge_2d.volume_animation import clip_samples, validate_clip
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"wizard"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def test_wizard_walk_contact_and_loop(capsys):
    recipe=read("wizard_v03.rigged.recipe.json")
    clip=read("wizard_v03.walk.json")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    validate_clip(clip,rig)
    samples=list(clip_samples(triangles,rig,clip,include_endpoint=True))
    assert len(samples)==9 and clip["frameCount"]==8
    assert clip["loop"] and clip["footIK"]["cycleTravel"]==[0,-.24,0]
    assert len(recipe["parts"])==72
    loop=max(math.dist(samples[0].joints[j],samples[-1].joints[j]) for j in rig.joints)
    assert loop<1e-7
    assert any(s.triangles!=samples[0].triangles for s in samples[1:-1])
    grip=max(s.equipment_contacts["staff_grip"] for s in samples)
    assert grip<1e-6
    residuals=[]
    stance={}
    staff_ground=[]
    staff_motion=0.
    ground_penetration=[]
    for sample in samples:
        assert sample.foot_contacts
        for part,weight in sample.foot_contacts.items():
            if weight>=.999999:
                residuals.append(sample.foot_residuals[part])
                stance.setdefault(part,[]).append(sample.time)
        for chain in rig.ik_chains.values():
            for a,b in zip(chain.joints,chain.joints[1:]):
                assert math.dist(sample.joints[a],sample.joints[b])==pytest.approx(
                    math.dist(rig.joints[a].pivot,rig.joints[b].pivot),abs=1e-8)
        for a,b in zip(samples[0].triangles,sample.triangles,strict=True):
            if a[0].startswith("staff_"):
                assert a[0]==b[0]
                assert [math.dist(a[2][i],a[2][(i+1)%3]) for i in range(3)]==pytest.approx(
                    [math.dist(b[2][i],b[2][(i+1)%3]) for i in range(3)],abs=1e-8)
                staff_motion=max(staff_motion,*(math.dist(x,y) for x,y in zip(a[2],b[2],strict=True)))
        staff_ground.append(min(v[2] for part,_,vs in sample.triangles
                                if part.startswith("staff_") for v in vs))
        ground_penetration.append(max(0.,-min(v[2] for part,_,vs in sample.triangles
                                  if part in clip["groundParts"] for v in vs)))
    assert set(stance)=={"boot_l","boot_r"}
    assert all(len(times)>=3 for times in stance.values())
    assert all(math.isfinite(v) for v in residuals+staff_ground+ground_penetration)
    assert staff_motion>0.01
    # Measure unresolved gait limitations; do not mistake finite results for art approval.
    with capsys.disabled():
        print("A7_WIZARD_WALK_METRICS "+json.dumps({
            "frames":8,"loopError":loop,"maxGripError":grip,
            "maxFullContactResidual":max(residuals),
            "maxFootPenetration":max(ground_penetration),
            "minStaffHeight":min(staff_ground),
            "maxStaffMotion":staff_motion,"stanceSamples":stance,
            "cycleTravel":clip["footIK"]["cycleTravel"]}),flush=True)
