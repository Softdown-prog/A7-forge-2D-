"""Declarative rig validation and parity with the legacy V4 rig."""
import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_abyssal_rig import abyssal_rig
from visitor_forge_2d.volume_animation import clip_frames
from visitor_forge_2d.volume_color_qa import run
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh
from test_volume_animated_batch import fixture

ROOT = Path(__file__).resolve().parents[1] / "examples"


def custom():
    recipe, spec, clips, _ = fixture()
    recipe["rig"] = {"contract": "A7_VOLUME_RIG_V1",
                     "joints": [{"name": "base", "pivot": [0, 0, 0], "parent": None},
                                {"name": "fin", "pivot": [0, 0, 1], "parent": "base"}],
                     "bindings": {"front": "fin", "back": "base"}}
    clips[0]["keyframes"].insert(1, {"time": .5, "rotations": {"fin": [0, 30, 0]}})
    return recipe, spec, clips


def test_custom_rig_and_export(tmp_path):
    recipe, spec, clips = custom()
    source = copy.deepcopy(recipe)
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    assert rig.pose(triangles) == triangles
    frames = list(clip_frames(triangles, rig, clips[0]))
    assert frames[0] != frames[2]
    result = run(recipe, clips, spec, tmp_path/"qa", 32, formats=("rgb565", "rgba8888"))
    assert set(result["actions"]) == {"idle"}
    assert result["rowOrder"] == ["south", "east", "north", "west"]
    assert recipe == source


@pytest.mark.parametrize("defect", ["missing", "extra", "cycle", "parent", "joint",
                                    "duplicate", "boolean", "unknown", "contract"])
def test_reject_invalid_rigs(defect):
    recipe, _, _ = custom()
    spec = recipe["rig"]
    if defect == "missing":
        del spec["bindings"]["front"]
    elif defect == "extra":
        spec["bindings"]["extra"] = "base"
    elif defect == "cycle":
        spec["joints"][0]["parent"] = "fin"
    elif defect == "parent":
        spec["joints"][0]["parent"] = "missing"
    elif defect == "joint":
        spec["bindings"]["front"] = "missing"
    elif defect == "duplicate":
        spec["joints"].append(copy.deepcopy(spec["joints"][0]))
    elif defect == "boolean":
        spec["joints"][0]["pivot"][0] = True
    elif defect == "unknown":
        spec["extra"] = 1
    else:
        spec["contract"] = "unknown"
    with pytest.raises(ValueError, match="rig"):
        mesh(recipe)


def test_v4_declarative_parity():
    recipe = json.loads((ROOT/"volumetric_abyssal_pirate_04.json").read_text())
    clips = json.loads((ROOT/"volumetric_abyssal_pirate_04.clips.json").read_text())
    # Isolate the original rigid subset. The opt-in flexible extension has
    # its own animation tests; the legacy path must still produce exact poses.
    extension = {name for chain in recipe["rig"].pop("skinChains").values()
                 for name in chain[1:]}
    recipe["rig"]["joints"] = [joint for joint in recipe["rig"]["joints"]
                              if joint["name"] not in extension]
    for clip in clips:
        for key in clip["keyframes"]:
            key["rotations"] = {name: value for name, value in key["rotations"].items()
                                if name not in extension}
    triangles = mesh(recipe)
    declared = rig_for_recipe(recipe, triangles)
    legacy = abyssal_rig(recipe, triangles)
    assert declared.joints == legacy.joints
    assert declared.bindings == legacy.bindings
    for clip in clips:
        for a, b in zip(clip_frames(triangles, declared, clip),
                        clip_frames(triangles, legacy, clip), strict=True):
            assert a == b
