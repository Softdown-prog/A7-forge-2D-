from copy import deepcopy
from hashlib import sha256
from io import BytesIO

from PIL import Image,ImageDraw
import pytest

from visitor_forge_2d import source_semantic_parts as parts
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import knowledge_component_review as review
from visitor_forge_2d import knowledge_composition as comp
from visitor_forge_2d import semantic_composition as compose


def png(im):
    out=BytesIO()
    im.save(out,format="PNG")
    return out.getvalue()


def fixture():
    forms,entries,inputs,component_entries=[],[],{},[]
    for i,role in enumerate(("body","lid")):
        image=Image.new("RGBA",(40,40))
        mask=Image.new("L",(40,40))
        for raster,fill in ((image,"#886644"),(mask,255)):
            d=ImageDraw.Draw(raster)
            if role=="body":
                d.rectangle((5,10,34,29),fill=fill)
            else:
                d.polygon([(5,29),(20,10),(34,29)],fill=fill)
        raw=png(image)
        digest=sha256(raw).hexdigest()
        part={"contract":parts.FORM,"projectId":"terrania","sourceSha256":digest,
              "sourceSize":[40,40],"box":[0,0,40,40],"partId":role,"category":"objects","role":role}
        data=(part,raw,png(mask))
        receipt,_=parts.prepare(*data)
        key=sem.digest(receipt)
        entries.append({"family":f"fixture-{i}","split":"train","form":role,"source":role,
                        "annotation":role,"acceptedReceiptSha256":key})
        inputs[role]=data
        shapes=[{"type":"rounded_rect","box":[5,10,35,30],"radius":0}] if role=="body" else [
            {"type":"polygon","points":[[5,30],[20,10],[35,30]]}]
        form={"contract":review.FORM,"projectId":"terrania","knowledgeId":"test/"+role,
              "category":"objects","label":role+" wood","tags":[role,"wood"],
              "sourceSha256":digest,"sourceSize":[40,40],"sourceRegion":role,"sourceBox":[0,0,40,40],
              "geometry":{"contract":comp.COMPONENT,"role":role,"canvas":[40,40],
                          "layers":[{"name":"surface","paletteSlot":"wood","shapes":shapes}]},
              "palette":{"wood":{"top":"#886644"}}}
        _,cr,_,_,_=review.prepare(form,raw)
        component_entries.append({"form":role,"source":role,"partReviewSha256":key,
                                  "acceptedComponentReceiptSha256":sem.digest(cr)})
        forms.append((role,(form,raw)))
    corpus=parts.build({"contract":parts.MANIFEST,"projectId":"terrania","examples":entries},
                       lambda row:inputs[row["source"]])
    request={"contract":comp.REQUEST,"id":"chest-study","projectId":"terrania","canvas":[96,96],
             "anchor":[48,90],"palette":{"wood":{"top":"#ccaa88","bottom":"#664422"}},
             "slots":[{"id":r,"role":r,"category":"objects","query":r+" wood",
                       "box":[16,40 if r=="body" else 14,80,88 if r=="body" else 62],
                       "targetReviewSha256":e["partReviewSha256"]}
                      for r,e in zip(("body","lid"),component_entries,strict=True)]}
    manifest={"contract":compose.MANIFEST,"corpusSha256":corpus["corpusSha256"],
              "request":request,"components":component_entries}
    return manifest,corpus,dict(forms)


def test_semantic_recipe_render():
    manifest,corpus,forms=fixture()
    load=lambda row:forms[row["form"]]
    result=compose.build(manifest,corpus,load)
    assert result["status"]=="ready"
    assert [x["knowledgeId"] for x in result["selections"]]==["test/body","test/lid"]
    image,receipt=compose.render(result)
    assert image.mode=="RGBA" and image.size==(96,96)
    assert image.getchannel("A").getbbox()
    assert image.getpixel((0,0))==(0,0,0,0)
    assert not receipt["artApproved"] and not receipt["sourcePixelsCopied"]
    assert result==compose.build(manifest,corpus,load)


def test_missing_component_blocks_entire_recipe():
    manifest,corpus,forms=fixture()
    manifest["components"].pop()
    result=compose.build(manifest,corpus,lambda row:forms[row["form"]])
    assert result["status"]=="blocked" and result["composition"] is None
    with pytest.raises(ValueError):
        compose.render(result)


def test_exact_receipt_and_source_binding():
    manifest,corpus,forms=fixture()
    manifest["components"][0]["acceptedComponentReceiptSha256"]="0"*64
    with pytest.raises(ValueError,match="identity"):
        compose.build(manifest,corpus,lambda row:forms[row["form"]])
    manifest,corpus,forms=fixture()
    manifest["components"][0]["partReviewSha256"]=manifest["components"][1]["partReviewSha256"]
    with pytest.raises(ValueError,match="linked"):
        compose.build(manifest,corpus,lambda row:forms[row["form"]])


def test_reject_modified_plan_and_holdout_library():
    manifest,corpus,forms=fixture()
    result=compose.build(manifest,corpus,lambda row:forms[row["form"]])
    result["composition"]["recipe"]["canvas"]=[100,100]
    with pytest.raises(ValueError):
        compose.render(result)
    corpus=deepcopy(corpus)
    corpus["examples"][0]["split"]="test"
    corpus["corpusSha256"]=sem.digest({k:v for k,v in corpus.items() if k!="corpusSha256"})
    manifest["corpusSha256"]=corpus["corpusSha256"]
    with pytest.raises(ValueError,match="training-split"):
        compose.build(manifest,corpus,lambda row:forms[row["form"]])


def test_critique_exact_target_preserves_original():
    from visitor_forge_2d import semantic_critique as critique
    manifest,corpus,forms=fixture()
    load=lambda row:forms[row["form"]]
    base=compose.build(manifest,corpus,load)
    image,_=compose.render(base)
    target=png(image.getchannel("A").point(lambda v:255 if v>=128 else 0))
    result,artifacts=critique.critique(manifest,corpus,load,target,sha256(target).hexdigest(),4)
    assert result["status"]=="unchanged"
    assert result["baseline"]["iou"]==1
    assert result["candidateRecipeSha256"]==result["baselineRecipeSha256"]
    assert artifacts["baseline.png"].tobytes()==artifacts["candidate.png"].tobytes()
    assert result["evaluations"]<=4 and not result["artApproved"]
    assert result["critiqueSha256"]==sem.digest({k:v for k,v in result.items() if k!="critiqueSha256"})


def test_critique_improves_shifted_candidate_and_preserves_pins():
    from visitor_forge_2d import semantic_critique as critique
    from visitor_forge_2d import knowledge_correction as correction
    manifest,corpus,forms=fixture()
    load=lambda row:forms[row["form"]]
    base=compose.build(manifest,corpus,load)
    shifted=deepcopy(manifest)
    # Width/height 96 => correction step 3 pixels.
    shifted["request"]["slots"][0]["box"]=[19,40,83,88]
    image,_=compose.render(compose.build(shifted,corpus,load))
    target=png(image.getchannel("A").point(lambda v:255 if v>=128 else 0))
    before=sem.digest(manifest)
    result,artifacts=critique.critique(manifest,corpus,load,target,sha256(target).hexdigest(),7)
    assert result["status"]=="improved_candidate"
    assert result["candidate"]["iou"]==1
    assert result["candidate"]["boundaryF1"]>=result["baseline"]["boundaryF1"]
    assert result["candidate"]["enclosedDifferencePixels"]<=result["baseline"]["enclosedDifferencePixels"]
    assert sem.digest(manifest)==before
    assert result["components"]==correction.revisions(base["composition"])
    assert result["candidateRequest"]["palette"]==result["baselineRequest"]["palette"]
    assert artifacts["baseline-recipe.json"]!=artifacts["candidate-recipe.json"]
    assert result["evaluations"]<=7
    assert not result["runtimePromotion"]


def test_critique_gates_and_blocked_composition():
    from visitor_forge_2d import semantic_critique as critique
    original={"iou":.7,"boundaryF1":.8,"enclosedDifferencePixels":3,
              "missingForegroundPixels":50,"falseForegroundPixels":50}
    assert not critique.dominates({**original,"iou":.8,"boundaryF1":.79},original)
    assert not critique.dominates({**original,"iou":.8,"enclosedDifferencePixels":4},original)
    assert not critique.dominates({**original,"iou":.8,"missingForegroundPixels":60},original)
    manifest,corpus,forms=fixture()
    load=lambda row:forms[row["form"]]
    target=Image.new("L",(96,96))
    ImageDraw.Draw(target).rectangle((10,10,40,40),fill=255)
    raw=png(target)
    with pytest.raises(ValueError,match="hash"):
        critique.critique(manifest,corpus,load,raw,"0"*64)
    manifest["components"].pop()
    result,artifacts=critique.critique(manifest,corpus,load,raw,sha256(raw).hexdigest())
    assert result["status"]=="blocked" and not artifacts
