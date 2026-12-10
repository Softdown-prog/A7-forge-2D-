from copy import deepcopy
from hashlib import sha256

import pytest
from PIL import Image,ImageDraw

from visitor_forge_2d import experimental_composition as exp
from visitor_forge_2d import component_recovery as recovery
from visitor_forge_2d import semantic_knowledge as sem
from test_component_recovery import setup_case
from test_semantic_composition import png


def setup():
    job,manifest,corpus,load,evidence=setup_case()
    recovered,_=recovery.recover(job,manifest,corpus,load,evidence)
    target=Image.new("L",(96,96))
    ImageDraw.Draw(target).rectangle((10,10,40,40),fill=255)
    raw=png(target)
    target_job={"contract":exp.auto.JOB,"manifestSha256":sem.digest(manifest),
                "targetSha256":sha256(raw).hexdigest(),"constraintsSha256":None,"budget":3}
    return job,manifest,corpus,load,evidence,recovered["resultSha256"],target_job,raw


def test_full_diagnostic_without_forged_review():
    args=setup()
    before=sem.digest(args[1]),sem.digest(args[2])
    result,assets=exp.run(*args)
    assert result["status"]=="diagnostic_only"
    assert result["requiresNewSockets"] and not result["socketsValidated"]
    assert len(result["components"])==2
    assert [r["origin"] for r in result["components"]]==["reviewed_catalog","observed_recovery"]
    assert assets["diagnostic.png"].mode=="RGBA"
    assert assets["diagnostic.png"].size==(96,96)
    assert len(assets["diagnostic-recipe.json"]["layers"])==2
    assert "candidate.png" not in assets
    assert result["evaluations"]<=3
    assert result["originalCompositionStatus"]=="blocked" and not result["trainingEligible"]
    assert before==(sem.digest(args[1]),sem.digest(args[2]))
    assert result==exp.run(*args)[0]


def test_exact_target_and_recovery():
    args=list(setup())
    args[5]="0"*64
    with pytest.raises(ValueError,match="frozen recovery"):
        exp.run(*args)
    args=list(setup())
    args[6]["targetSha256"]="0"*64
    with pytest.raises(ValueError,match="target hash"):
        exp.run(*args)


def test_cannot_relax_constraints():
    original={"attachments":[{"parent":{"slot":"body","revision":"a","point":[1,2]},
            "child":{"slot":"lid","revision":"b","point":[2,3]},
            "tolerance":.02,"maxTranslation":16,"contactRadius":3}],
            "overlaps":[{"a":"body","b":"lid","minFraction":0,"maxFraction":.3}],
            "visibility":[{"slot":"body","minFraction":.75}]}
    revised=deepcopy(original)
    revised["attachments"][0]["child"].update(revision="new",point=[3,4])
    exp.retain_constraints(original,revised,{"lid"})
    revised["attachments"][0]["tolerance"]=8
    with pytest.raises(ValueError,match="thresholds"):
        exp.retain_constraints(original,revised,{"lid"})
    revised=deepcopy(original)
    revised["overlaps"][0]["maxFraction"]=1
    with pytest.raises(ValueError,match="overlap"):
        exp.retain_constraints(original,revised,{"lid"})
    revised=deepcopy(original)
    revised["attachments"][0]["parent"]["point"]=[4,5]
    with pytest.raises(ValueError,match="unchanged component"):
        exp.retain_constraints(original,revised,{"lid"})
