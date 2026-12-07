import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_animation import validate_clip, clip_frames, sample_pose
from visitor_forge_2d.volume_pirate_walk import pirate_rig
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "examples"


@pytest.fixture(scope="module")
def pilot():
    recipe = json.loads((ROOT/"volumetric_skeleton_pirate_03.json").read_text())
    clips = json.loads((ROOT/"volumetric_skeleton_pirate_03.clips.json").read_text())
    triangles = mesh(recipe)
    return triangles, pirate_rig(triangles), clips


def test_timeline_interpolates():
    keys = [{"time":0,"rotations":{}}, {"time":1,"rotations":{"root":[90,0,0]}}]
    assert sample_pose(keys,.5)["root"] == (45,0,0)
    assert sample_pose(keys,0)["root"] == (0,0,0)
    assert sample_pose(keys,1)["root"] == (90,0,0)
    returning = [{"time":0,"rotations":{"root":[23.7,0,0]}}, {"time":1,"rotations":{}}]
    assert sample_pose(returning,1)["root"] == (0,0,0)


def test_real_clips(pilot):
    triangles, rig, clips = pilot
    assert {c["id"] for c in clips} == {"idle","attack","defend","death"}
    identity = [(p,m) for p,m,_ in triangles]
    for clip in clips:
        frames = list(clip_frames(triangles, rig, clip))
        assert len(frames) == clip["frameCount"]
        assert frames[0] != frames[len(frames)//2]
        for frame in frames:
            assert [(p,m) for p,m,_ in frame] == identity
            assert min(v[2] for p,_,vs in frame if p in clip["groundParts"] for v in vs) == pytest.approx(0)
        if clip["id"] in ("attack","defend"):
            assert all(a == b for a, b in zip(frames[0], frames[-1], strict=True)), "Return pose must match exactly"
        if clip["id"] == "death":
            assert frames[0] != frames[-1]
    assert rig.bindings["blade"] == rig.bindings["hand_r"]


@pytest.mark.parametrize("changes", [
    {"frameCount": True}, {"frameDurationMs": 93}, {"loop": "false"},
    {"groundParts": ["unknown"]}, {"id": "../bad"},
    {"keyframes": [{"time":0,"rotations":{}},{"time":1,"rotations":{"unknown":[0,0,0]}}]},
    {"keyframes": [{"time":0,"rotations":{}},{"time":1,"rotations":{"root":[1,0,0]}}]},
])
def test_strict_clip_validation(pilot, changes):
    _, rig, clips = pilot
    invalid = copy.deepcopy(clips[0])
    invalid.update(changes)
    with pytest.raises(ValueError):
        validate_clip(invalid, rig)
