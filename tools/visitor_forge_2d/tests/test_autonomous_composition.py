from copy import deepcopy
from hashlib import sha256

import pytest
from PIL import Image,ImageDraw
from visitor_forge_2d import autonomous_composition as auto
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import semantic_attachments as att
from visitor_forge_2d import material_learning as ml
from visitor_forge_2d import correction_learning as memory
from test_semantic_composition import attachment_fixture,png
from test_material_learning import fixture as materials_fixture
from test_correction_learning import synthetic_rows,corpus as corrections_fixture


def job_for(manifest,spec):
    return {"contract":auto.JOB,"manifestSha256":sem.digest(manifest),
            "constraintsSha256":sem.digest(spec),"materialCorpusSha256":None,
            "correctionCorpusSha256":None,"targetSha256":None,"family":"new-family",
            "materialSlots":{},"budget":12}


def test_integrated_alignment_and_material():
    manifest,corpus,load,spec=attachment_fixture()
    job=job_for(manifest,spec)
    ms,inputs=materials_fixture()
    data=ml.build(ms,lambda r:inputs[r["source"]])
    job.update(materialCorpusSha256=data["corpusSha256"],materialSlots={"wood":"wood"})
    before=sem.digest(manifest)
    result,assets=auto.run(job,manifest,corpus,load,constraints=spec,material_data=data)
    assert result["status"]=="candidate"
    assert result["attachmentChecks"]["passed"]
    assert not result["targetValidated"]
    assert result["learnedFills"]["wood"]==ml.palette(ml.fit(data,data["corpusSha256"]),"wood")
    assert assets["candidate.png"].mode=="RGBA"
    assert assets["candidate-recipe.json"]!=assets["baseline-recipe.json"]
    assert result["evaluations"]<=job["budget"]
    assert not result["artApproved"] and not result["runtimePromotion"]
    assert sem.digest(manifest)==before
    assert result==auto.run(job,manifest,corpus,load,constraints=spec,material_data=data)[0]


def test_joint_target_and_attachment_gate():
    manifest,corpus,load,spec=attachment_fixture()
    aligned,assets=att.attach(manifest,corpus,load,spec)
    assert aligned["status"]=="aligned_candidate"
    target=png(assets["candidate.png"].getchannel("A").point(lambda v:255 if v>=128 else 0))
    job=job_for(manifest,spec)
    rows=synthetic_rows()
    corrections=corrections_fixture(rows)
    job.update(targetSha256=sha256(target).hexdigest(),correctionCorpusSha256=corrections["corpusSha256"])
    result,assets=auto.run(job,manifest,corpus,load,constraints=spec,target_raw=target,
                           correction_data=corrections)
    assert result["status"]=="candidate"
    assert result["targetValidated"] and result["candidateMetrics"]["iou"]==1
    assert result["attachmentChecks"]["passed"]
    assert result["evaluations"]<=12
    assert result["correctionModelSha256"]==memory.fit(corrections,corrections["corpusSha256"])["modelSha256"]
    assert result["resultSha256"]==sem.digest({k:v for k,v in result.items() if k!="resultSha256"})
    job["family"]="family-0"
    with pytest.raises(ValueError,match="outside training"):
        auto.run(job,manifest,corpus,load,constraints=spec,target_raw=target,correction_data=corrections)


def test_blocked_does_not_publish_partial_candidate():
    manifest,corpus,load,spec=attachment_fixture()
    spec["attachments"][0]["maxTranslation"]=0
    result,assets=auto.run(job_for(manifest,spec),manifest,corpus,load,constraints=spec)
    assert result["status"]=="blocked" and result["reason"]=="attachment_translation_budget"
    assert "baseline.png" in assets and "candidate.png" not in assets
    manifest,corpus,load,spec=attachment_fixture()
    mask=Image.new("L",(96,96))
    ImageDraw.Draw(mask).rectangle((1,1,8,8),fill=255)
    target=png(mask)
    job=job_for(manifest,spec)
    job["targetSha256"]=sha256(target).hexdigest()
    result,assets=auto.run(job,manifest,corpus,load,constraints=spec,target_raw=target)
    assert result["status"]=="blocked" and result["reason"]=="target_geometry_below_gate"
    assert "candidate-recipe.json" not in assets


def test_requires_constraints_and_exact_job_binding():
    manifest,corpus,load,spec=attachment_fixture()
    job=job_for(manifest,spec)
    job["constraintsSha256"]=None
    with pytest.raises(ValueError,match="requires explicit"):
        auto.run(job,manifest,corpus,load)
    job=job_for(manifest,spec)
    job["manifestSha256"]="0"*64
    with pytest.raises(ValueError,match="manifest"):
        auto.run(job,manifest,corpus,load,constraints=spec)
    job=job_for(manifest,spec)
    altered=deepcopy(spec)
    altered["attachments"][0]["tolerance"]=8
    with pytest.raises(ValueError,match="specification"):
        auto.run(job,manifest,corpus,load,constraints=altered)
