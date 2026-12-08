import math

from PIL import Image
import pytest

from visitor_forge_2d import volume_animation_preview
from visitor_forge_2d.volume_animation_diagnostics import (
    AnimationSample, ContactMeasurement, JointBend, diagnose_animation,
)


def _pose(time, x=0., z=0., limb_y=1., equipment=0., weight=1., material="leather"):
    triangles = [("sole", material, ((x, 0., z), (x + .2, 0., z), (x, .2, z)))]
    joints = {"hip": (x, 0., 0.), "knee": (x + 1., 0., 0.),
              "ankle": (x + 1., limb_y, 0.)}
    feet = {"sole": ContactMeasurement((x, 0., z), (0., 0., 0.), weight)}
    return AnimationSample(time, triangles, joints, feet, {"grip": equipment})


def test_diagnostics_detect_geometry_contacts_limits_and_loop():
    poses = [_pose(0., z=-.1), _pose(.25, .15, limb_y=1.25, equipment=.07),
             _pose(.5, 1.1), _pose(.75, 1.5)]
    report = diagnose_animation(
        poses, rest_joints=poses[0].joints,
        segments=(("hip", "knee"), ("knee", "ankle")),
        bends=(JointBend("hip", "knee", "ankle", 10., 75.),),
        loop=True, endpoint=_pose(1., .2),
    )
    assert report["metrics"] == pytest.approx({
        "footSlip": math.hypot(1.5, .1), "footAnchorError": 1.5,
        "footTargetError": 0., "groundPenetration": .1, "limbLengthError": .25,
        "vertexStep": .95, "jointLimitError": 15., "equipmentGap": .07,
        "velocityChange": 1.9, "loopStep": math.hypot(1.5, .1),
        "loopEndpointError": math.hypot(.2, .1),
    })
    kinds = {finding["kind"] for finding in report["findings"]}
    assert kinds == report["metrics"].keys() - {"footTargetError"}
    assert any(finding["kind"] == "loopStep" and finding["seam"]
               for finding in report["findings"])
    assert diagnose_animation(poses, loop=True) == diagnose_animation(poses, loop=True)


def test_fixed_cycle_ignores_contact_in_transition_and_reports_identity_regression():
    samples = [_pose(0.), _pose(.25, weight=.25), _pose(.5), _pose(.75)]
    report = diagnose_animation(samples, loop=True, endpoint=_pose(1.))
    assert report["findings"] == []
    assert report["fullSupportSamples"] == 3
    assert report["metrics"]["loopEndpointError"] == 0.
    assert all(value == 0 for value in report["metrics"].values())
    changed = [samples[0], _pose(.5, material="steel")]
    assert [finding["kind"] for finding in diagnose_animation(changed)["findings"]] == [
        "meshIdentity"
    ]


def test_preview_preserves_native_1024_pixels_and_caps_gif(monkeypatch, tmp_path):
    monkeypatch.setattr(volume_animation_preview, "validate_clip", lambda *_: None)
    monkeypatch.setattr(volume_animation_preview, "settings",
                        lambda *_: (None, None, None, None, None, False))
    monkeypatch.setattr(volume_animation_preview, "clip_frames",
                        lambda *_: range(4))

    def render(_, posed, direction, size, **kwargs):
        frame = Image.new("RGBA", (size, size))
        pixel = (posed, list(volume_animation_preview.DIRECTIONS).index(direction), 0, 255)
        middle = size // 2
        frame.paste(pixel, (middle, middle, middle + 4, middle + 4))
        return frame

    monkeypatch.setattr(volume_animation_preview, "render", render)
    clip = {"id": "scale", "frameCount": 4, "frameDurationMs": 80, "loop": True}
    manifest = volume_animation_preview.export_clip({}, (), None, clip, tmp_path, 1024)
    assert manifest["size"] == 1024
    assert not manifest["artApproved"]
    with Image.open(tmp_path / "spritesheet.png") as sheet:
        assert sheet.size == (4096, 4096)
        assert sheet.getpixel((3584, 2560)) == (3, 2, 0, 255)
        assert sheet.getpixel((0, 0)) == (0, 0, 0, 0)
    with Image.open(tmp_path / "overview.gif") as review:
        assert review.size == (1536, 1536)
        assert review.n_frames == 4
    with pytest.raises(ValueError, match="1024"):
        volume_animation_preview.export_clip({}, (), None, clip, tmp_path, 1025)
