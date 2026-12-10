from copy import deepcopy

import pytest
from PIL import Image,ImageDraw

from visitor_forge_2d import primitive_authoring as author
from visitor_forge_2d import primitive_optimization as opt
from visitor_forge_2d import component_recovery as recovery
from visitor_forge_2d import semantic_knowledge as sem
from test_primitive_authoring import fixture
from test_component_recovery import setup_case


def test_complexity_and_multiscale_gates():
    old=[{"type":"rounded_rect","box":[0,0,10,10],"radius":0}]*15
    new=[{"type":"polygon","points":[[0,0],[10,0],[10,10],[0,10]]}]
    assert opt.complexity(new)["cost"]<opt.complexity(old)["cost"]
    base=[{"canvas":[32,32],"metrics":{"iou":1,"boundaryF1":1,"enclosedDifferencePixels":0}}]
    candidate=deepcopy(base)
    candidate[0]["metrics"]["iou"]=.988
    assert opt.gates(candidate,base)
    candidate[0]["metrics"]["iou"]=.97
    assert not opt.gates(candidate,base)
    candidate[0]["metrics"]["iou"]=.99
    candidate[0]["metrics"]["enclosedDifferencePixels"]=1
    assert not opt.gates(candidate,base)
    candidate[0]["metrics"]["enclosedDifferencePixels"]=0
    candidate[0]["metrics"]["boundaryF1"]=.98
    assert not opt.gates(candidate,base)
    assert opt.resolutions([74,26])==[[37,13],[74,26],[148,52]]
    assert opt.resolutions([31,31])==[[31,31],[62,62]]


def test_rectangular_baseline_preserved():
    mask=Image.new("L",(32,32))
    ImageDraw.Draw(mask).rectangle((4,4,27,27),fill=255)
    part,raw,annotation,sha,style=fixture(mask)
    original,assets=author.author(part,raw,annotation,sha,style)
    form=assets["component-form.json"]
    digest=sem.digest(form)
    result,output=opt.optimize_form(form,raw,annotation,sha,part,original["componentReceiptSha256"])
    assert result["status"]=="unchanged"
    assert output["baseline.png"].tobytes()==assets["candidate.png"].tobytes()
    assert "compact.png" not in output and sem.digest(form)==digest


def test_convex_alternatives_are_bounded_and_valid():
    mask=Image.new("L",(74,26))
    ImageDraw.Draw(mask).ellipse((2,1,71,24),fill=255)
    from visitor_forge_2d import knowledge_composition as comp
    variants=list(opt.proposals(mask))
    assert len(variants)<=opt.MAX_ALTERNATIVES
    assert any(name.startswith("rounded-hull") for name,_ in variants)
    for _,shapes in variants:
        for shape in shapes:
            comp.primitive(shape,*mask.size)


def test_recovery_identity_and_original_preservation():
    job,manifest,corpus,loader,evidence=setup_case()
    result,original=recovery.recover(job,manifest,corpus,loader,evidence)
    before=sem.digest(manifest),sem.digest(corpus)
    report,assets=opt.optimize(job,manifest,corpus,loader,evidence,result["resultSha256"])
    assert report["compositionStatus"]=="blocked" and not report["trainingEligible"]
    assert assets["lid/baseline.png"].tobytes()==original["lid/candidate.png"].tobytes()
    assert before==(sem.digest(manifest),sem.digest(corpus))
    assert report["resultSha256"]==sem.digest({k:v for k,v in report.items() if k!="resultSha256"})
    with pytest.raises(ValueError,match="frozen"):
        opt.optimize(job,manifest,corpus,loader,evidence,"0"*64)
