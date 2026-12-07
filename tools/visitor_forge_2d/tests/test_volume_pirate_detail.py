"""Real V2 recipe: form, articulated gait and ground contact regressions."""
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_pirate_walk import pirate_rig, walk_frames
from visitor_forge_2d.volumetric import mesh, render

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def test_refined_recipe_roundtrip_and_identity():
    old = read("volumetric_skeleton_pirate_01.json")
    new = read("volumetric_skeleton_pirate_02.json")
    form = read("volumetric_skeleton_pirate_02.form.json")
    assert compile_recipe(form) == new
    assert len(new["parts"]) > len(old["parts"])
    assert old["camera"] == new["camera"]
    assert all(old["materials"][key] == new["materials"][key] for key in old["materials"])
    assert {p["id"] for p in old["parts"]} <= {p["id"] for p in new["parts"]}
    rig = pirate_rig(mesh(new))
    for side in ("r", "l"):
        assert rig.joints["knee_"+side].parent == "hip_"+side
        assert rig.joints["ankle_"+side].parent == "knee_"+side
        assert rig.bindings["shin_"+side] == "knee_"+side
        assert rig.bindings["sole_"+side] == "ankle_"+side
        assert rig.bindings["finger_"+side+"_0"] == "wrist_"+side
        assert rig.bindings["hat_edge_"+side] == "head"
    assert rig.bindings["blade"] == rig.bindings["hand_r"] == "wrist_r"


def test_grounded_cycle_retains_geometry_and_varies_knees():
    recipe = read("volumetric_skeleton_pirate_02.json")
    original = mesh(recipe)
    frames = list(walk_frames(recipe))
    assert len(frames) == 8
    identity = [(name, mat) for name, mat, _ in original]
    for frame in frames:
        assert [(name, mat) for name, mat, _ in frame] == identity
        lowest = min(p[2] for name, _, vertices in frame
                     if name.startswith(("sole_", "boot_")) for p in vertices)
        assert lowest == pytest.approx(0, abs=1e-9)
    assert frames[2] != frames[6]
    assert frames == list(walk_frames(recipe))
    for direction in ("south", "east", "north", "west"):
        image = render(recipe, frames[2], direction, 64)
        bounds = image.getbbox()
        assert bounds and 0 < bounds[0] < bounds[2] < 64
        assert 0 < bounds[1] < bounds[3] < 64
