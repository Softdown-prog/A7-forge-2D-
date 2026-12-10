from copy import deepcopy

import pytest

from visitor_forge_2d import dataset_character_qualification as qualify
from visitor_forge_2d import dataset_character_pilot as pilot
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_visual_review import failed
from test_dataset_character_refinement import job as refine_job


def test_all_failed_cannot_qualify_or_retry():
    job,source,load=failed()
    report,assets=qualify.qualification(job,source,source["resultSha256"],load,
                                        lambda *_:pytest.fail("operational error cannot be repaired"))
    assert report["counts"]=={"unchanged":0,"recovered":0,"blocked":9}
    assert report["status"]=="blocked" and not report["runtimePromotion"]
    assert set(assets)=={"visual-review.json","qualification-board.png"}


def test_frozen_source_integrity():
    job,source,load=failed()
    with pytest.raises(ValueError,match="frozen"):
        qualify.qualification(job,source,"0"*64,load,lambda *_:pytest.fail("invalid source"))


def test_integrated_policy_only_permits_translation():
    original=refine_job()
    req=qualify.repair_job(original["rig"],original["appearance"],original["outfit"])
    assert req["maxRadiusGrowthPx"]==0 and req["radiusRoles"]==[]
    assert req["maxTranslationPx"]==3
    req["rig"]["bones"][0]["joint_offset"][0]+=0.1
    assert req["rig"]!=original["rig"]


def test_probe_without_valid_source_does_not_invent_recovery():
    j,r,load=failed()
    result,assets=qualify.clipping_probe(j,r,load,lambda *_:pytest.fail("no candidate"))
    assert not result["recovered"] and not result["naturalCaseCountChanged"] and assets=={}
