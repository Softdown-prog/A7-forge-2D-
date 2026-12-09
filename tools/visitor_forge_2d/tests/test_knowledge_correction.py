from copy import deepcopy
from hashlib import sha256

import pytest
from PIL import Image

from visitor_forge_2d import knowledge_composition as comp
from visitor_forge_2d import knowledge_correction as fix
from visitor_forge_2d import semantic_knowledge as sem


def setup_case():
    record={"contract":sem.CONTRACT,"projectId":"terrania","knowledgeId":"test/body",
            "category":"objects","label":"body wood","tags":["body","wood"],
            "sourceSha256":"a"*64,"evidence":{"reviewScope":comp.SCOPE,"fixtureOnly":True},
            "geometry":{"contract":comp.COMPONENT,"role":"body","canvas":[20,10],
                        "layers":[{"name":"surface","paletteSlot":"wood",
                                   "shapes":[{"type":"rounded_rect","box":[1,1,19,9],"radius":2}]}]},
            "reviewStatus":"reviewed"}
    request={"contract":comp.REQUEST,"id":"study","projectId":"terrania","canvas":[96,96],
             "anchor":[48,90],"palette":{"wood":{"top":"#cba174"}},
             "slots":[{"id":"body","role":"body","query":"wood body","category":"objects",
                       "box":[16,44,80,80]}]}
    retrieve=comp.local_retriever([record],"terrania")
    desired=deepcopy(request)
    desired["slots"][0]["box"]=[19,44,83,80]
    target=fix.foreground(comp.render(comp.plan(desired,retrieve))[0])
    return request,retrieve,target,"b"*64


def test_correction_improves_and_is_deterministic():
    request,retrieve,target,sha=setup_case()
    before=deepcopy(request)
    result,image=fix.correct(request,retrieve,target,sha)
    assert result["status"]=="improved_candidate"
    assert result["candidateIoU"]==1
    assert result["candidateIoU"]>result["baselineIoU"]
    assert result["evaluations"]<=fix.MAX_RENDER
    assert result["artApproved"] is False
    assert result["runtimePromotion"] is False
    assert request==before
    repeat,other=fix.correct(request,retrieve,target,sha)
    assert repeat==result and other.tobytes()==image.tobytes()


def test_no_regression_on_perfect_target():
    request,retrieve,_,sha=setup_case()
    target=fix.foreground(comp.render(comp.plan(request,retrieve))[0])
    result,_=fix.correct(request,retrieve,target,sha,budget=3)
    assert result["status"]=="unchanged" and result["candidateIoU"]==1
    assert result["candidateRequest"]==request
    assert result["evaluations"]==3


def test_review_and_reuse_exact_provenance():
    request,retrieve,target,sha=setup_case()
    result,_=fix.correct(request,retrieve,target,sha)
    receipt=fix.feedback_record(result,request,"accept",sem.digest(result))
    assert receipt["geometry"] is None and receipt["reviewStatus"]=="reviewed"
    assert receipt["evidence"]["reviewScope"]!=comp.SCOPE
    reused,_=fix.correct(request,retrieve,target,sha,budget=2,learned=receipt)
    assert reused["candidateIoU"]==1 and reused["evaluations"]==2
    assert reused["learnedRevision"]==sem.record(receipt)["revision"]
    rejected=fix.feedback_record(result,request,"reject",sem.digest(result))
    with pytest.raises(ValueError):
        fix.correct(request,retrieve,target,sha,learned=rejected)
    with pytest.raises(ValueError):
        fix.correct(request,retrieve,target,"c"*64,learned=receipt)
    with pytest.raises(ValueError):
        fix.feedback_record(result,request,"accept","c"*64)
    tampered=deepcopy(receipt)
    tampered["evidence"]["candidateRequest"]["palette"]["wood"]["top"]="#000000"
    with pytest.raises(ValueError):
        fix.correct(request,retrieve,target,sha,learned=tampered)


def test_explicit_mask_and_budget(tmp_path):
    request,retrieve,target,sha=setup_case()
    path=tmp_path/"target.png"
    image=Image.new("L",(96,96))
    image.putdata([255 if i in target else 0 for i in range(96*96)])
    image.save(path)
    actual,digest=fix.read_target(path,[96,96])
    assert actual==target and digest==sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        fix.correct(request,retrieve,target,sha,budget=26)
    image.convert("RGB").save(path)
    with pytest.raises(ValueError):
        fix.read_target(path,[96,96])
    with pytest.raises(ValueError):
        fix.correct(request,retrieve,set(),sha)
