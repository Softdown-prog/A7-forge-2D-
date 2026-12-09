from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from PIL import Image,ImageDraw
import pytest

from visitor_forge_2d import material_learning as ml
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import source_semantic_parts as parts
from visitor_forge_2d import knowledge_component_review as review
from visitor_forge_2d import knowledge_composition as comp


def png(im):
    out=BytesIO()
    im.save(out,format="PNG")
    return out.getvalue()


def example(i,label):
    image=Image.new("RGBA",(48,48))
    mask=Image.new("L",image.size)
    d=ImageDraw.Draw(mask)
    d.rectangle((4,4,43,43),fill=255)
    for y in range(4,44):
        val=round(100-y*1.5+i)
        color=(val+110,val+45,val) if label=="wood" else (val,val+45,val+110)
        ImageDraw.Draw(image).line((4,y,43,y),fill=(*color,255))
    raw=png(image)
    annotation=png(mask)
    form={"contract":parts.FORM,"projectId":"terrania","sourceSha256":sha256(raw).hexdigest(),
          "sourceSize":[48,48],"box":[0,0,48,48],"partId":"piece","category":"objects","role":"piece"}
    receipt,_=parts.prepare(form,raw,annotation)
    part_sha=sem.digest(receipt)
    sample=ml.sample(form,raw,annotation,part_sha,label)
    return form,raw,annotation,part_sha,sample


def fixture():
    inputs,rows={},[]
    for i,split in enumerate(("train","train","validation","test")):
        for label in ("wood","metal"):
            form,raw,mask,part_sha,s=example(i,label)
            key=f"{label}-{i}"
            inputs[key]=(form,raw,mask)
            rows.append({"family":f"family-{i}","split":split,"form":key,"source":key,
                         "annotation":key,"partReviewSha256":part_sha,"material":label,
                         "acceptedSampleSha256":s["sampleSha256"]})
    spec={"contract":ml.MANIFEST,"projectId":"terrania","examples":rows}
    return spec,inputs


def test_family_learning_and_heldout_gradient():
    spec,inputs=fixture()
    data=ml.build(spec,lambda r:inputs[r["source"]])
    model=ml.fit(data,data["corpusSha256"])
    assert set(model["profiles"])=={"wood","metal"}
    assert model["profiles"]["wood"]["families"]==2
    assert model["profiles"]["wood"]["top"][0]>model["profiles"]["wood"]["bottom"][0]
    result=ml.evaluate(data,data["corpusSha256"],"test")
    assert result["paletteSamples"]==2
    assert result["gradientBandMAE"]<result["flatBandMAE"]
    assert result["classification"]["colorOnly"]["correct"]==2
    assert not result["runtimePromotion"]
    assert model==ml.fit(data,data["corpusSha256"])


def test_review_and_split_gates():
    spec,inputs=fixture()
    bad=deepcopy(spec)
    bad["examples"][0]["acceptedSampleSha256"]="0"*64
    with pytest.raises(ValueError,match="accepted"):
        ml.build(bad,lambda r:inputs[r["source"]])
    bad=deepcopy(spec)
    bad["examples"][4]["family"]="family-0"
    with pytest.raises(ValueError,match="crosses"):
        ml.build(bad,lambda r:inputs[r["source"]])
    data=ml.build(spec,lambda r:inputs[r["source"]])
    data["examples"][0]["sample"]["material"]="stone"
    with pytest.raises(ValueError,match="identity"):
        ml.fit(data,data["corpusSha256"])


def test_recolor_keeps_alpha_and_review_required():
    spec,inputs=fixture()
    data=ml.build(spec,lambda r:inputs[r["source"]])
    form,raw,_=inputs["wood-3"]
    original={"contract":review.FORM,"projectId":"terrania","knowledgeId":"test/piece",
              "category":"objects","label":"wood piece","tags":["wood"],
              "sourceSha256":form["sourceSha256"],"sourceSize":form["sourceSize"],
              "sourceRegion":"piece","sourceBox":form["box"],
              "geometry":{"contract":comp.COMPONENT,"role":"piece","canvas":[48,48],
                "layers":[{"name":"surface","paletteSlot":"wood","shapes":[
                    {"type":"rounded_rect","box":[4,4,44,44],"radius":0}]}]},
              "palette":{"wood":{"top":"#ff0000"}}}
    _,receipt,_,_,_=review.prepare(original,raw)
    result,assets=ml.recolor(data,data["corpusSha256"],original,raw,sem.digest(receipt),"wood","wood")
    assert result["alphaPreserved"]
    assert assets["baseline.png"].tobytes()!=assets["candidate.png"].tobytes()
    assert original["palette"]["wood"]["top"]=="#ff0000"
    assert assets["component-receipt.json"]["receipt"]["reviewStatus"]=="observed"
    assert assets["component-form.json"]["geometry"]==original["geometry"]
    with pytest.raises(ValueError,match="supported"):
        ml.recolor(data,data["corpusSha256"],original,raw,sem.digest(receipt),"wood","stone")
