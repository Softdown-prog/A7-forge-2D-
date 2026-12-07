"""Generic opt-in contact locking, smooth release and legacy compatibility."""
import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_animation import clip_frames, validate_clip
from visitor_forge_2d.volume_foot_contact import center_xy, contact_offset
from visitor_forge_2d.volume_rig import Joint, Rig
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "examples"


def fixture():
    rig = Rig([Joint("root", (0,0,0)), Joint("ankle", (0,0,1), "root")],
              {"foot":"ankle", "body":"root"})
    triangles = [("foot","m",((1,0,0),(1,1,0),(2,0,0))),
                 ("body","m",((0,0,1),(1,0,1),(0,1,1)))]
    clip = {"contract":"A7_VOLUME_CLIP_V1","id":"step","loop":True,
            "frameCount":8,"frameDurationMs":100,"groundParts":["foot"],
            "keyframes":[{"time":0,"rotations":{}},
                         {"time":.5,"rotations":{"ankle":[0,0,60]}},
                         {"time":1,"rotations":{}}],
            "footContacts":[{"part":"foot","start":0,"end":1,"anchor":.25,"blend":.125}]}
    return triangles, rig, clip


def test_lock_centroid_and_ground():
    triangles, rig, clip = fixture()
    source = copy.deepcopy(clip)
    legacy = {k:v for k,v in clip.items() if k!="footContacts"}
    raw = list(clip_frames(triangles,rig,legacy))
    locked = list(clip_frames(triangles,rig,clip))
    anchor = center_xy(raw[2],"foot")
    assert locked[0] == raw[0]
    assert center_xy(raw[4],"foot") != pytest.approx(anchor)
    for frame in locked[1:]:
        assert center_xy(frame,"foot") == pytest.approx(anchor)
    for before, after in zip(raw,locked,strict=True):
        assert [(p,m) for p,m,_ in before] == [(p,m) for p,m,_ in after]
        assert min(v[2] for p,_,vs in after if p=="foot" for v in vs) == 0
        dx,dy = (b-a for a,b in zip(center_xy(before,"foot"),center_xy(after,"foot")))
        for (_,_,vs),(_,_,ws) in zip(before,after,strict=True):
            for v,w in zip(vs,ws):
                assert w == pytest.approx((v[0]+dx,v[1]+dy,v[2]))
    assert locked == list(clip_frames(triangles,rig,clip))
    assert clip == source


def test_smooth_blend_and_switch():
    triangles, _, clip = fixture()
    contact = clip["footContacts"][0]
    anchor = (3.,4.)
    xy = center_xy(triangles,"foot")
    full = tuple(a-b for a,b in zip(anchor,xy))
    assert contact_offset(triangles,0,[contact],[anchor]) == (0,0)
    assert contact_offset(triangles,.0625,[contact],[anchor]) == pytest.approx(tuple(v*.5 for v in full))
    assert contact_offset(triangles,.125,[contact],[anchor]) == pytest.approx(full)
    assert contact_offset(triangles,1,[contact],[anchor]) == (0,0)
    left = {**contact,"end":.5,"anchor":.25}
    right = {**contact,"start":.5,"anchor":.75}
    assert contact_offset(triangles,.5,[left,right],[anchor,anchor]) == (0,0)


@pytest.mark.parametrize("changes", [
    {"part":"body"}, {"start":True}, {"end":0}, {"anchor":0},
    {"blend":0}, {"blend":.5}, {"extra":1}, {"start":-.1},
])
def test_bad_contact(changes):
    _, rig, clip = fixture()
    clip["footContacts"][0].update(changes)
    with pytest.raises(ValueError,match="footContacts"):
        validate_clip(clip,rig)


def test_overlaps_and_empty():
    _, rig, clip = fixture()
    clip["footContacts"].append(dict(clip["footContacts"][0]))
    with pytest.raises(ValueError,match="footContacts"):
        validate_clip(clip,rig)
    clip["footContacts"]=[]
    with pytest.raises(ValueError,match="footContacts"):
        validate_clip(clip,rig)


def test_v4_production_contact_and_legacy_walk():
    stem="volumetric_abyssal_pirate_04"
    recipe=json.loads((ROOT/(stem+".json")).read_text())
    clips=json.loads((ROOT/(stem+".clips.json")).read_text())
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    walk=next(c for c in clips if c["id"]=="walk")
    assert walk["footContacts"]==[
        {"part":"sole_r","start":0,"end":.5,"anchor":.25,"blend":.0625},
        {"part":"sole_l","start":.5,"end":1,"anchor":.75,"blend":.0625}]
    assert all("footContacts" not in c for c in clips if c["id"] not in ("walk","run"))
    legacy={k:v for k,v in walk.items() if k!="footContacts"}
    raw=list(clip_frames(triangles,rig,legacy))
    corrected=list(clip_frames(triangles,rig,walk))
    assert corrected[0]==raw[0] and corrected[4]==raw[4]
    for indices, part, anchor in [((1,2,3),"sole_r",2),((5,6,7),"sole_l",6)]:
        xy=center_xy(raw[anchor],part)
        for index in indices:
            assert center_xy(corrected[index],part)==pytest.approx(xy)
    assert any(a!=b for a,b in zip(raw,corrected))
    assert list(clip_frames(triangles,rig,legacy))==raw
    assert list(clip_frames(triangles,rig,walk))==corrected


def test_v4_run_contacts():
    stem="volumetric_abyssal_pirate_04"
    recipe=json.loads((ROOT/(stem+".json")).read_text())
    clips=json.loads((ROOT/(stem+".clips.json")).read_text())
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    run=next(c for c in clips if c["id"]=="run")
    frames=list(clip_frames(triangles,rig,run))
    for indices,part,anchor in [((1,2),"sole_r",2),((5,6),"sole_l",6)]:
        xy=center_xy(frames[anchor],part)
        for index in indices:
            assert center_xy(frames[index],part)==pytest.approx(xy)
    grounded = list(clip_frames(triangles, rig,
                                {k:v for k,v in run.items() if k!="airPhases"}))
    for index, (before, after) in enumerate(zip(grounded, frames, strict=True)):
        if index not in (3, 7):
            assert before == after
        else:
            for (p,m,vs),(q,n,ws) in zip(before,after,strict=True):
                assert (p,m)==(q,n)
                for (x,y,z),w in zip(vs,ws,strict=True):
                    assert w==pytest.approx((x,y,z+.18))


def test_generic_air_phase_preserves_grounded_poses_and_mesh_identity():
    triangles, rig, clip = fixture()
    clip["footContacts"][0].update(end=.5, anchor=.25)
    raw = list(clip_frames(triangles, rig, clip))
    clip["airPhases"] = [{"start":.5, "end":1, "height":.25}]
    source = copy.deepcopy(clip)
    lifted = list(clip_frames(triangles, rig, clip))
    expected = [0, 0, 0, 0, 0, .1875, .25, .1875]
    for before, after, height in zip(raw, lifted, expected, strict=True):
        assert [(p,m) for p,m,_ in before] == [(p,m) for p,m,_ in after]
        if not height:
            assert before == after
        for (_,_,vs),(_,_,ws) in zip(before,after,strict=True):
            for (x,y,z), w in zip(vs,ws,strict=True):
                assert w == pytest.approx((x,y,z+height))
    assert list(clip_frames(triangles, rig, clip)) == lifted
    assert clip == source


@pytest.mark.parametrize("phases", [
    [],
    [{"start":.25, "end":.75, "height":.25}],
    [{"start":.5, "end":.5, "height":.25}],
    [{"start":.5, "end":1, "height":0}],
    [{"start":.5, "end":1, "height":True}],
    [{"start":.5, "end":1, "height":float("nan")}],
    [{"start":.5, "end":.55, "height":.25}],
    [{"start":.5, "end":.8, "height":.25},
     {"start":.75, "end":1, "height":.25}],
])
def test_invalid_air_phases(phases):
    _, rig, clip = fixture()
    clip["footContacts"][0].update(end=.5, anchor=.25)
    clip["airPhases"] = phases
    with pytest.raises(ValueError, match="airPhases"):
        validate_clip(clip, rig)


def test_air_phase_nonloop_endpoint():
    from visitor_forge_2d.volume_air_phase import air_height
    triangles, rig, clip = fixture()
    clip.pop("footContacts")
    clip.update(loop=False, frameCount=5,
                airPhases=[{"start":0, "end":1, "height":.5}])
    frames = list(clip_frames(triangles, rig, clip))
    assert [min(v[2] for p,_,vs in frame if p=="foot" for v in vs)
            for frame in frames] == pytest.approx([0,.375,.5,.375,0])
    assert air_height(0, clip["airPhases"]) == air_height(1, clip["airPhases"]) == 0
