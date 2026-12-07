"""V4 animation contract and shared rig selection."""
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_animation import clip_frames, validate_clip
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volume_pirate_walk import pirate_rig
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "examples"


def load(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def test_v4_clips_and_bindings():
    recipe = load("volumetric_abyssal_pirate_04")
    clips = load("volumetric_abyssal_pirate_04.clips")
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    assert {c["id"] for c in clips} == {"idle", "walk", "attack", "defend", "death"}
    assert rig.bindings["blade"] == rig.bindings["blade_patina"] == "wrist_r"
    assert rig.bindings["tentacle_0"] == "tentacle_0"
    identity = [(p, m) for p, m, _ in triangles]
    for clip in clips:
        validate_clip(clip, rig)
        frames = list(clip_frames(triangles, rig, clip))
        assert len(frames) == clip["frameCount"]
        # A periodic clip can revisit its neutral pose halfway through.
        assert any(frame != frames[0] for frame in frames[1:]), clip["id"]
        if clip["id"] == "walk":
            # Two opposite strides separated by the neutral passing pose.
            quarter, middle, third_quarter = len(frames)//4, len(frames)//2, 3*len(frames)//4
            assert frames[0] == frames[middle]
            assert frames[quarter] != frames[0]
            assert frames[third_quarter] != frames[0]
            assert frames[quarter] != frames[third_quarter]
        for frame in frames:
            assert [(p, m) for p, m, _ in frame] == identity
            assert min(v[2] for p, _, vs in frame if p in clip["groundParts"]
                       for v in vs) == pytest.approx(0)
        if clip["id"] in ("attack", "defend"):
            assert frames[0] == frames[-1]
        if clip["id"] == "death":
            assert frames[0] != frames[-1]


def test_v3_rig_unchanged():
    recipe = load("volumetric_skeleton_pirate_03")
    triangles = mesh(recipe)
    assert rig_for_recipe(recipe, triangles).bindings == pirate_rig(triangles).bindings
