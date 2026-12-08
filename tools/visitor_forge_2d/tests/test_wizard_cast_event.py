"""Wizard projectile launch: geometry, timing, IK, and strict event contract."""
import copy
import json
import math
from pathlib import Path

import pytest
from visitor_forge_2d.effects.projectiles import render
from visitor_forge_2d.volume_animation import clip_samples
from visitor_forge_2d.volume_cast_event import launch_event
from visitor_forge_2d.volume_game_scale import plan_scale
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"wizard"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def pilot():
    recipe=read("wizard_v03.rigged.recipe.json")
    idle=read("wizard_v03.clips.json")[0]
    attack=read("wizard_v03.attack.json")
    event=read("wizard_v03.cast-event.json")
    projectile=read("wizard_arcane_orb.json")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    start=next(clip_samples(triangles,rig,idle)).triangles
    samples=list(clip_samples(triangles,rig,attack))
    plan=plan_scale(recipe["camera"],start,[s.triangles for s in samples],96)
    directions=["south","east","north","west"]
    return recipe,attack,event,projectile,plan,directions,samples


def test_wizard_cast_pose_and_event(pilot,capsys):
    recipe,attack,event,projectile,plan,directions,samples=pilot
    before=copy.deepcopy(recipe)
    result=launch_event(recipe,attack,event,projectile,plan,directions)
    assert recipe==before
    assert len(samples)==8 and not attack["loop"]
    assert samples[0].triangles==samples[-1].triangles
    assert samples[0].triangles!=samples[4].triangles
    assert result["releaseTimeMs"]==400
    assert result["event"]["releaseFrame"]==4
    assert result["projectilePivotPx"]==[16,16]
    assert [result["views"][d]["projectileRow"] for d in directions]==[2,0,6,4]
    points=[v for n,_,vs in samples[4].triangles if n=="staff_crystal" for v in vs]
    for axis in range(3):
        assert result["sourcePosition"][axis]==pytest.approx(
            (min(v[axis] for v in points)+max(v[axis] for v in points))/2)
    assert len({tuple(v["anchorPx"]) for v in result["views"].values()})==4
    grip=max(s.equipment_contacts["staff_grip"] for s in samples)
    feet=max(v for s in samples for v in s.foot_residuals.values())
    assert grip<1e-6 and feet<1e-6
    for i,sample in enumerate(samples):
        # The non-looping clip must blend in/out. Endpoints are the
        # grounded bind pose; all six interior frames have full support.
        if i in (0,7):
            assert not sample.foot_contacts
        else:
            assert set(sample.foot_contacts)=={"boot_l","boot_r"}
            assert all(v==1 for v in sample.foot_contacts.values())
        for part in attack["groundParts"]:
            bottom=min(v[2] for n,_,vs in sample.triangles if n==part for v in vs)
            assert abs(bottom)<1e-6
        # All parts of the staff remain rigid, including V3 ornamentation.
        for a,b in zip(samples[0].triangles,sample.triangles,strict=True):
            if a[0].startswith("staff_"):
                assert a[0]==b[0]
                assert [math.dist(a[2][i],a[2][(i+1)%3]) for i in range(3)]==pytest.approx(
                    [math.dist(b[2][i],b[2][(i+1)%3]) for i in range(3)],abs=1e-8)
    assert not result["artApproved"] and not result["runtimePromotion"]
    with capsys.disabled():
        print("A7_WIZARD_CAST_METRICS "+json.dumps({
            "releaseTimeMs":result["releaseTimeMs"],"maxGripError":grip,
            "maxFootResidual":feet,"sourcePosition":result["sourcePosition"]}),flush=True)


@pytest.mark.parametrize("change",[{"releaseFrame":True},{"releaseFrame":8},
    {"sourcePart":"missing"},{"projectileId":"wrong"},{"clipId":"idle"}])
def test_invalid_cast_event(pilot,change):
    recipe,attack,event,projectile,plan,directions,_=pilot
    with pytest.raises(ValueError,match="Invalid cast event binding"):
        launch_event(recipe,attack,{**event,**change},projectile,plan,directions)


def test_orb_has_independent_transparency_and_motion(pilot):
    projectile=pilot[3]
    first=render(projectile,"east",0)
    assert first.mode=="RGBA" and first.size==(32,32)
    alpha=first.getchannel("A")
    assert alpha.getextrema()==(0,255)
    assert first.tobytes()!=render(projectile,"east",4).tobytes()
    assert first.tobytes()!=render(projectile,"west",0).tobytes()
