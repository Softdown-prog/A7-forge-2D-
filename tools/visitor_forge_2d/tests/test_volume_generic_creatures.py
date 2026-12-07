"""Generic, multi-head creature rig acceptance tests.

This is a small mechanical fixture, not an artistic Hydra render.
"""
import copy

import pytest

from visitor_forge_2d.volume_design_form import assess, compile_recipe, template
from visitor_forge_2d.volume_animation import clip_frames
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh


def creature():
    names = ["body", "neck_left", "neck_center", "neck_right",
             "head_left", "head_center", "head_right", "tail",
             "leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right"]
    form = template(names)
    recipe = form["recipe"]
    recipe.update(
        assetId="generic_multineck_acceptance",
        camera={"elevation": 28, "span": 9, "target": [0, 0, 1.5]},
        materials={"green": [58, 126, 65]},
    )
    positions = {
        "body": [0, 0, 1],
        "neck_left": [-0.7, -0.9, 1.9],
        "neck_center": [0, -1, 2],
        "neck_right": [0.7, -0.9, 1.9],
        "head_left": [-0.7, -1.3, 2.8],
        "head_center": [0, -1.4, 2.9],
        "head_right": [0.7, -1.3, 2.8],
        "tail": [0, 1.5, 1],
        "leg_front_left": [-0.65, -0.7, 0.5],
        "leg_front_right": [0.65, -0.7, 0.5],
        "leg_back_left": [-0.65, 0.8, 0.5],
        "leg_back_right": [0.65, 0.8, 0.5],
    }
    for name, center in positions.items():
        form["regions"][name] = {
            "state": "present", "description": "Independent region " + name,
            "parts": [{
                "id": name, "kind": "ellipsoid", "material": "green",
                "center": center, "radii": [0.2, 0.25, 0.35],
            }],
        }
    joints = [{"name": "root", "parent": None, "pivot": [0, 0, 0]}]
    bindings = {"body": "root", "tail": "root"}
    for name in names:
        if name.startswith("leg_"):
            joints.append({"name": name, "parent": "root", "pivot": positions[name]})
            bindings[name] = name
    for side in ("left", "center", "right"):
        neck, head = "neck_" + side, "head_" + side
        joints.append({"name": neck, "parent": "root", "pivot": positions[neck]})
        joints.append({"name": head, "parent": neck, "pivot": positions[head]})
        bindings[neck], bindings[head] = neck, head
    recipe["rig"] = {
        "contract": "A7_VOLUME_RIG_V1", "joints": joints, "bindings": bindings,
    }
    return form


def test_three_heads_can_move_independently_without_humanoid_contract():
    form = creature()
    original = copy.deepcopy(form)
    assert assess(form)["readyToCompile"]
    recipe = compile_recipe(form)
    assert form == original
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    reference = rig.pose(triangles)
    left = rig.pose(triangles, {"neck_left": [0, 0, 24]})
    right = rig.pose(triangles, {"neck_right": [0, 0, -24]})
    def part(tris, name):
        return [vertices for n, _, vertices in tris if n == name]
    assert part(left, "head_left") != part(reference, "head_left")
    assert part(left, "head_center") == part(reference, "head_center")
    assert part(left, "head_right") == part(reference, "head_right")
    assert part(right, "head_right") != part(reference, "head_right")
    assert part(right, "head_left") == part(reference, "head_left")


def test_generic_creature_clip_in_four_direction_ready_mesh():
    recipe = compile_recipe(creature())
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    clip = {
        "contract": "A7_VOLUME_CLIP_V1", "id": "head_sway",
        "loop": True, "frameCount": 4, "frameDurationMs": 100,
        "groundParts": ["leg_front_left", "leg_front_right",
                        "leg_back_left", "leg_back_right"],
        "keyframes": [
            {"time": 0, "rotations": {}},
            {"time": 0.5, "rotations": {
                "neck_left": [0, 0, 20],
                "neck_center": [0, 0, -12],
                "neck_right": [0, 0, -20]}},
            {"time": 1, "rotations": {}},
        ],
    }
    frames = list(clip_frames(triangles, rig, clip))
    assert len(frames) == 4
    assert frames[0] != frames[2]
    assert all(len(frame) == len(triangles) for frame in frames)


def test_creature_rig_rejects_missing_part_binding():
    form = creature()
    del form["recipe"]["rig"]["bindings"]["head_right"]
    assert not assess(form)["readyToCompile"]
    with pytest.raises(ValueError, match="Incomplete"):
        compile_recipe(form)
