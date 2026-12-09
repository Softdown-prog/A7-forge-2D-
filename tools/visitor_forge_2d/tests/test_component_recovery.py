from copy import deepcopy
from hashlib import sha256
from io import BytesIO

import pytest
from PIL import Image
from visitor_forge_2d import component_recovery as recovery
from visitor_forge_2d import semantic_composition as compose
from visitor_forge_2d import semantic_knowledge as sem
from test_semantic_composition import fixture,png


def setup_case():
    manifest,corpus,forms=fixture()
    manifest["components"].pop()
    load=lambda row:forms[row["form"]]
    plan=compose.build(manifest,corpus,load)
    job={"contract":recovery.JOB,"manifestSha256":sem.digest(manifest),
         "blockedPlanSha256":plan["planSha256"],"evidence":{
             "lid":{"source":"lid.png","annotation":"mask.png",
                    "style":{"knowledgeId":"proposal/lid","label":"lid wood","tags":["wood","lid"],
                             "paletteSlot":"wood","palette":manifest["request"]["palette"]}}}}
    raw=forms["lid"][1]
    mask=Image.open(BytesIO(raw)).getchannel("A")
    evidence=lambda entry:(raw,png(mask))
    return job,manifest,corpus,load,evidence


def test_recovery_retains_block_and_exports_observed_proposal():
    job,manifest,corpus,load,evidence=setup_case()
    before=sem.digest(manifest),sem.digest(corpus)
    result,assets=recovery.recover(job,manifest,corpus,load,evidence)
    assert result["status"]=="review_required"
    assert result["compositionStatus"]=="blocked"
    proposal=result["proposals"][0]
    assert proposal["slot"]=="lid" and not proposal["trainingEligible"]
    assert proposal["metrics"]["iou"]>=.9
    assert assets["lid/component-receipt.json"]["receipt"]["reviewStatus"]=="observed"
    assert "candidate.png" not in assets
    assert "lid/candidate.png" in assets
    assert before==(sem.digest(manifest),sem.digest(corpus))
    assert not result["catalogModified"] and not result["benchmarkModified"]
    assert result==recovery.recover(job,manifest,corpus,load,evidence)[0]


def test_recovery_requires_exact_plan_and_mask():
    job,manifest,corpus,load,evidence=setup_case()
    altered=deepcopy(job)
    altered["blockedPlanSha256"]="0"*64
    with pytest.raises(ValueError,match="blocked semantic plan"):
        recovery.recover(altered,manifest,corpus,load,evidence)
    raw,mask=evidence(None)
    changed=Image.open(BytesIO(mask))
    changed.putpixel((0,0),255)
    with pytest.raises(ValueError):
        recovery.recover(job,manifest,corpus,load,lambda _: (raw,png(changed)))


def test_explicit_pin_never_replaced():
    job,manifest,corpus,load,evidence=setup_case()
    manifest["request"]["slots"][1].update(knowledgeId="test/lid",revision="0"*64)
    job.update(manifestSha256=sem.digest(manifest),
               blockedPlanSha256=compose.build(manifest,corpus,load)["planSha256"])
    with pytest.raises(ValueError,match="unpinned"):
        recovery.recover(job,manifest,corpus,load,evidence)
    job["evidence"]={}
    result,assets=recovery.recover(job,manifest,corpus,load,evidence)
    assert result["status"]=="blocked"
    assert result["proposals"][0]["reason"]=="pinned_or_ambiguous_component_requires_operator"
    assert len(assets)==1
