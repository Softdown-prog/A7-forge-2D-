"""Generic floor support for fallen or rolling creatures, no rendering."""
import copy

import pytest

from visitor_forge_2d.volume_animation import clip_frames, validate_clip
from visitor_forge_2d.volume_rig import Joint, Rig


def fixture():
    triangles = [("foot", "skin", ((0, 0, 0), (0.2, 0, 0), (0, 0.2, 0))),
                 ("body", "skin", ((2, 0, 1), (2, 0.2, 1), (1.8, 0, 1)))]
    rig = Rig([Joint("root", (0, 0, 0))], {"foot": "root", "body": "root"})
    clip = {"contract": "A7_VOLUME_CLIP_V1", "id": "fall", "loop": False,
            "frameCount": 4, "frameDurationMs": 100, "groundParts": ["foot"],
            "keyframes": [{"time": 0, "rotations": {}},
                          {"time": 1, "rotations": {"root": [0, 90, 0]}}]}
    return triangles, rig, clip


def minimum(frame):
    return min(v[2] for _, _, vertices in frame for v in vertices)


def test_mesh_support_prevents_body_penetration_and_preserves_legacy_default():
    triangles, rig, clip = fixture()
    legacy = list(clip_frames(triangles, rig, clip))
    assert minimum(legacy[-1]) < -1
    assert legacy == list(clip_frames(triangles, rig, {**clip, "groundMode": "parts"}))
    source = copy.deepcopy(clip)
    corrected = list(clip_frames(triangles, rig, {**clip, "groundMode": "mesh"}))
    assert all(minimum(frame) == pytest.approx(0) for frame in corrected)
    assert clip == source
    assert corrected[0] == legacy[0]


@pytest.mark.parametrize("mode", [True, None, "auto", [], 1])
def test_invalid_ground_mode(mode):
    _, rig, clip = fixture()
    with pytest.raises(ValueError, match="clip.groundMode"):
        validate_clip({**clip, "groundMode": mode}, rig)
