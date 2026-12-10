from copy import deepcopy

import pytest

from visitor_forge_2d import dataset_character_motion_review as review
from visitor_forge_2d import dataset_character_animation as animation
from visitor_forge_2d import dataset_character_views as views
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_animation import job as clip_job,runner


def job():
    clip=clip_job()
    return {"contract":review.JOB,"animationJob":clip,"animationJobSha256":sem.digest(clip),
            "maxFrameCount":8,"jointLimits":{d:{"right_upper_arm":[-.5,.5]} for d in views.DIRECTIONS}}


def freeze(j):
    j["animationJobSha256"]=sem.digest(j["animationJob"])
    return sem.digest(j)


def test_valid_original_is_retained():
    j=job()
    report,assets=review.run(j,freeze(j),runner)
    assert report["status"]=="review_required" and report["selectedFactor"]==1
    assert len(report["attempts"])==1 and report["originalSamplesRetained"]
    assert assets["spritesheet.png"]==assets["original/diagnostic-sheet.png"]
    assert not report["runtimePromotion"]


def test_subdivision_recovers_temporal_gate_without_changing_samples():
    j=job()
    original=j["animationJob"]
    # Measure the fixture's actual maximum pivot motion, then choose a
    # threshold between the original and subdivided peak displacements.
    before,_=animation.run(original,sem.digest(original),runner)
    refined=review.subdivide(original,2)
    after,_=animation.run(refined,sem.digest(refined),runner)
    a=review.measures(before)["maxJointStepPx"]
    b=review.measures(after)["maxJointStepPx"]
    assert b<a
    original["maxJointStepPx"]=(a+b)/2
    report,assets=review.run(j,freeze(j),runner)
    assert report["status"]=="review_required" and report["selectedFactor"]==2
    assert report["attempts"][0]["status"]=="blocked"
    assert report["attempts"][1]["originalSamplesRetained"]
    assert assets["selected-animation.json"]["durationMs"]==480
    assert assets["selected-animation.json"]["frameCount"]==8
    assert assets["selected-animation.json"]["frameDurationMs"]==60
    assert not report["gatesRelaxed"] and not report["rigModified"]


def test_joint_limits_are_not_clamped():
    j=job()
    j["jointLimits"]["north"]["right_upper_arm"]=[-.1,.1]
    report,assets=review.run(j,freeze(j),runner)
    assert report["reason"]=="declared_joint_limit_violation"
    assert report["jointLimitViolations"] and len(report["attempts"])==1
    assert "spritesheet.png" not in assets


def test_no_repair_of_failed_pose():
    j=job()
    def broken(v):
        if v["pose"]["rotations"]["right_upper_arm"]>.3:
            raise OSError("render failure")
        return runner(v)
    report,assets=review.run(j,freeze(j),broken)
    assert report["reason"]=="non_temporal_failure" and len(report["attempts"])==1
    assert "spritesheet.png" not in assets


def test_timing_and_authorized_budget():
    j=job()
    j["animationJob"]["maxJointStepPx"]=.1
    j["maxFrameCount"]=4
    report,assets=review.run(j,freeze(j),runner)
    assert report["status"]=="blocked" and report["selectedFactor"] is None
    assert report["reason"]=="no_authorized_subdivision_passed"
    assert len(report["attempts"])==1 and "spritesheet.png" not in assets
    with pytest.raises(ValueError,match="timing"):
        review.subdivide(dict(j["animationJob"],frameDurationMs=121),2)
    with pytest.raises(ValueError,match="closed"):
        review.subdivide(dict(j["animationJob"],loop=False),2)
    with pytest.raises(ValueError,match="frozen"):
        review.prepare(j,"0"*64)
