from copy import deepcopy

import pytest

from visitor_forge_2d import dataset_character_benchmark as bench
from visitor_forge_2d import dataset_character_models as models
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_models import IDS,prediction
from test_dataset_character_rig import fixture
from test_dataset_character_appearance import style
from test_dataset_character_views import picture


def job():
    rig,_=fixture()
    candidate=deepcopy(IDS)
    candidate["appearance"]["weightsSha256"]="1"*64
    return {"contract":bench.JOB,"checkpoints":{"baseline":deepcopy(IDS),"candidate":candidate},
            "cases":[{"id":"mage","attributes":rig["condition"],"style":"mage",
                      "baseAppearance":style(),"allowExtrapolation":False},
                     {"id":"guard","attributes":rig["condition"],"style":"guard",
                      "baseAppearance":style(),"allowExtrapolation":False}]}


def runner(group,case,ids):
    rig,_=fixture()
    attrs=case["attributes"]
    a=prediction("anatomy",attrs,rig)
    b=prediction("appearance",{**attrs,"style":case["style"]},rig)
    b["model"]["weights_sha256"]=ids["appearance"]["weightsSha256"]
    raw=outfit.encode(picture(1))
    o={"contract":outfit.RESULT,"status":"review_required","rigSha256":outfit.sha(rig),
       "outfitSha256":outfit.sha(b["outfit"]),"candidatePngSha256":bridge.digest(raw),
       "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    o["resultSha256"]=sem.digest(o)
    receipt={"contract":models.RESULT,"input":attrs,"style":case["style"],"models":ids,
             "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":models.REVISION,"version":models.VERSION},
             "renderBackend":{"commit":character.REVISION,"version":character.VERSION},
             "baseAppearanceSha256":outfit.sha(case["baseAppearance"]),"extrapolationAllowed":False,
             "status":"review_required","reason":None,"anatomyPredictionSha256":outfit.sha(a),
             "appearancePredictionSha256":outfit.sha(b),"rigSha256":outfit.sha(rig),
             "outfitHandoffSha256":o["resultSha256"],"candidatePngSha256":bridge.digest(raw),
             "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    outputs={"anatomy-inference.json":a,"appearance-inference.json":b,"rig.json":rig,
             "outfit-handoff.json":o,"candidate.png":raw}
    if group=="baseline" and case["id"]=="mage":
        o.update(status="rejected_pose",candidatePngSha256=None)
        o["resultSha256"]=sem.digest({k:v for k,v in o.items() if k!="resultSha256"})
        receipt.update(status="rejected_pose",reason="invalid joint",
                       candidatePngSha256=None,outfitHandoffSha256=o["resultSha256"])
        del outputs["candidate.png"]
    receipt["resultSha256"]=sem.digest(receipt)
    return receipt,outputs


def test_paired_comparison_and_evidence():
    j=job()
    result,assets=bench.run(j,sem.digest(j),runner)
    assert result["summary"]["baseline"]["coverage"]==.5
    assert result["summary"]["candidate"]["coverage"]==1
    assert result["coverageDelta"]==.5 and result["paired"]["recovered"]==1
    assert result["cases"][1]["sameRgba"]
    assert not result["qualityImprovementProven"] and not result["runtimePromotion"]
    assert "candidate/mage/candidate.png" in assets
    assert "baseline/mage/candidate.png" not in assets


def test_failure_and_tampering_remain_in_denominator():
    j=job()
    def bad(group,case,ids):
        if group=="candidate" and case["id"]=="mage":
            raise OSError("missing model")
        receipt,assets=runner(group,case,ids)
        if group=="candidate":
            assets["candidate.png"]=b"tampered"
        return receipt,assets
    result,_=bench.run(j,sem.digest(j),bad)
    assert result["summary"]["candidate"]["counts"]["error"]==2
    assert result["summary"]["candidate"]["caseCount"]==2
    assert result["paired"]["regressed"]==1


def test_frozen_job_and_duplicate_conditions():
    j=job()
    with pytest.raises(ValueError,match="frozen"):
        bench.prepare(j,"0"*64)
    j["cases"][1]=dict(j["cases"][0],id="other")
    with pytest.raises(ValueError,match="Duplicate"):
        bench.prepare(j,sem.digest(j))
    j=job()
    j["checkpoints"]["candidate"]=deepcopy(j["checkpoints"]["baseline"])
    with pytest.raises(ValueError,match="weight identity"):
        bench.prepare(j,sem.digest(j))
