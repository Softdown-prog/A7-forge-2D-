from copy import deepcopy
import io
import json
from pathlib import Path

import pytest
from PIL import Image
from visitor_forge_2d import knowledge_component_review as review
from visitor_forge_2d import knowledge_composition as comp
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import knowledge_services as svc


def fixture():
    stream=io.BytesIO()
    Image.new("RGB",(32,24),"#777777").save(stream,format="PNG")
    raw=stream.getvalue()
    form={"contract":review.FORM,"projectId":"terrania","knowledgeId":"test/plank",
          "category":"objects","label":"wood plank","tags":["wood","plank"],
          "sourceSha256":svc.sha256(raw),"sourceSize":[32,24],"sourceRegion":"plank",
          "sourceBox":[2,2,22,12],"geometry":{"contract":comp.COMPONENT,"role":"plank",
          "canvas":[20,10],"layers":[{"name":"wood","paletteSlot":"wood",
          "shapes":[{"type":"polygon","points":[[1,1],[19,1],[19,9],[1,9]]}]}]},
          "palette":{"wood":{"top":"#998877"}}}
    return form,raw


def request():
    return {"contract":comp.REQUEST,"id":"study","projectId":"terrania","canvas":[32,32],
            "anchor":[16,30],"palette":{"wood":{"top":"#998877"}},
            "slots":[{"id":"board","role":"plank","query":"wood plank",
                      "category":"objects","box":[2,2,30,15]}]}


def test_candidate_is_observed_and_deterministic():
    form,raw=fixture(); before=deepcopy(form)
    payload,receipt,recipe,crop,image=review.prepare(form,raw)
    repeat=review.prepare(form,raw)
    assert form==before and repeat[:3]==(payload,receipt,recipe)
    assert image.tobytes()==repeat[4].tobytes()
    assert crop.size==(20,10) and image.mode=="RGBA"
    assert receipt["candidateRgbaSha256"]==svc.sha256(image.tobytes())
    assert payload["reviewStatus"]=="observed"
    assert not receipt["artApproved"] and not receipt["runtimePromotion"]
    assert comp.plan(request(),comp.local_retriever([payload],"terrania"))["status"]=="blocked"


def test_exact_review_enables_composition_but_not_promotion():
    form,raw=fixture(); candidate,receipt,*_=review.prepare(form,raw)
    payload=review.review(form,raw,sem.digest(receipt))
    assert payload["reviewStatus"]=="reviewed"
    assert sem.record(payload)["revision"]!=sem.record(candidate)["revision"]
    assert payload["evidence"]["reviewedCandidateRevision"]==receipt["candidateRevision"]
    plan=comp.plan(request(),comp.local_retriever([payload],"terrania"))
    assert plan["status"]=="ready" and not plan["runtimePromotion"]
    assert comp.render(plan)[0].getchannel("A").getbbox()
    form["palette"]["wood"]["top"]="#000000"
    with pytest.raises(ValueError,match="exact recomputed"): review.review(form,raw,sem.digest(receipt))


@pytest.mark.parametrize("change",[{"sourceSha256":"0"*64},{"sourceBox":[0,0,33,24]},
    {"sourceSize":[31,24]},{"sourceBox":[0,0,1.5,2]}])
def test_invalid_source_binding(change):
    form,raw=fixture()
    with pytest.raises(ValueError): review.prepare(dict(form,**change),raw)


def test_pilot_is_authored_and_source_bound():
    path=Path(__file__).resolve().parents[1]/"projects/terrania/shipwreck/plank-short.component-form.json"
    form=json.loads(path.read_text(encoding="utf-8"))
    layout=json.loads((path.parent/"reference.layout.json").read_text(encoding="utf-8"))
    assert form["sourceSha256"]==layout["sourceSha256"]
    assert form["sourceSize"]==layout["size"]
    region=next(p for p in layout["parts"] if p["id"]==form["sourceRegion"])
    xs,ys=zip(*region["polygon"])
    assert form["sourceBox"]==[min(xs),min(ys),max(xs)+1,max(ys)+1]
    # Validate editable 2D geometry with the production validator. The original JPEG
    # is intentionally not in the repository; do not fabricate a matching source.
    payload={"geometry":form["geometry"],"reviewStatus":"reviewed","evidence":{"reviewScope":comp.SCOPE}}
    assert comp.component(payload)["role"]=="plank"
