import json
from pathlib import Path
import pytest
from visitor_forge_2d.volume_rig import Joint, Rig
from visitor_forge_2d.volume_pirate_walk import pirate_rig, walk_frames, walk_pose
from visitor_forge_2d.volumetric import mesh, render

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "volumetric_skeleton_pirate_01.json"


def test_hierarchy():
    rig = Rig([Joint("root", (0, 0, 0)), Joint("child", (1, 0, 0), "root")], {"part": "child"})
    tri = [("part", "m", ((2, 0, 0), (2, 1, 0), (2, 0, 1)))]
    assert rig.pose(tri, {"child": (0, 0, 90), "root": (0, 0, 90)})[0][2][0] == pytest.approx((-1, 1, 0))
    assert rig.pose(tri) == tri


@pytest.mark.parametrize("joints", [
    [Joint("a", (0, 0, 0), "b")],
    [Joint("a", (0, 0, 0), "b"), Joint("b", (0, 0, 0), "a")],
])
def test_invalid_hierarchy(joints):
    with pytest.raises(ValueError):
        Rig(joints, {})


def test_walk():
    recipe = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    original = mesh(recipe)
    rig = pirate_rig(original)
    assert rig.bindings["blade"] == rig.bindings["hand_r"] == rig.bindings["sabre_edge"]
    assert walk_pose(0) == walk_pose(1)
    frames = list(walk_frames(recipe))
    assert len(frames) == 8
    for a, b in zip(frames[0], original):
        assert a[:2] == b[:2]
        for p, q in zip(a[2], b[2]):
            assert p == pytest.approx(q)
    assert frames[2] != frames[6]
    assert frames == list(walk_frames(recipe))
    identity = [(name, material) for name, material, _ in original]
    assert all([(name, material) for name, material, _ in frame] == identity for frame in frames)
    # Render two actual poses with unchanged camera and material settings.
    a = render(recipe, frames[0], "east", 96)
    b = render(recipe, frames[2], "east", 96)
    assert a.getbbox() and b.getbbox()
    assert a.tobytes() != b.tobytes()


def test_explicit_zero_rotation_is_exact_identity():
    # 0.46 - 0.34 + 0.34 is not necessarily 0.46 in floating point.
    rig = Rig([Joint("root", (0, 0, 1.26)),
               Joint("ankle", (-.23, 0, .34), "root")], {"boot": "ankle"})
    triangles = [("boot", "leather", ((-.23, -.07, .46), (-.18, -.07, .45),
                                       (-.18, -.05, .45)))]
    assert rig.pose(triangles, {"root": (0, 0, 0), "ankle": (0, 0, 0)}) == triangles
    assert rig.pose(triangles, {"root": (10, 0, 0), "ankle": (0, 0, 0)}) == rig.pose(triangles, {"root": (10, 0, 0)})
    with pytest.raises(ValueError):
        rig.pose(triangles, {"ankle": (False, 0, 0)})
