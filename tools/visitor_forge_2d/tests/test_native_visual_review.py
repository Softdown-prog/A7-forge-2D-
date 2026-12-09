from io import BytesIO
from PIL import Image,ImageDraw
import pytest
from visitor_forge_2d import native_visual_review as review
from visitor_forge_2d import semantic_knowledge as sem


def png(image):
    stream=BytesIO()
    image.save(stream,format="PNG")
    return stream.getvalue()


def test_alpha_and_hole_preserved():
    image=Image.new("RGBA",(60,60))
    d=ImageDraw.Draw(image)
    d.rectangle((5,5,54,54),fill="red")
    d.rectangle((20,20,29,29),fill=(0,0,0,0))
    receipt,vector=review.prepare(png(image),None,0)
    assert receipt["passedMetrics"] and receipt["metrics"]["iou"]==1
    assert receipt["metrics"]["enclosedDifferencePixels"]==0
    assert len(vector)==36


def test_opaque_requires_annotation_and_rejects_filled_hole():
    image=Image.new("RGB",(60,60),"white")
    d=ImageDraw.Draw(image)
    d.rectangle((5,5,54,54),fill="black")
    d.rectangle((20,20,29,29),fill="white")
    raw=png(image)
    with pytest.raises(ValueError,match="annotated"):
        review.prepare(raw,None,0)
    target=Image.new("L",(60,60))
    d=ImageDraw.Draw(target)
    d.rectangle((5,5,54,54),fill=255)
    receipt,_=review.prepare(raw,None,0,png(target))
    assert receipt["metrics"]["iou"]>.90
    assert not receipt["passedMetrics"]
    d.rectangle((20,20,29,29),fill=0)
    receipt,_=review.prepare(raw,None,0,png(target))
    assert receipt["passedMetrics"]


def fixtures():
    rows,inputs=[],{}
    for i in range(15):
        image=Image.new("RGBA",(96,96))
        d=ImageDraw.Draw(image)
        d.rectangle((4,4,90,90),fill=(20+i,50,80,255))
        x,y=12+(i%5)*14,12+(i//5)*23
        d.rectangle((x,y,x+10,y+13),fill=(0,0,0,0))
        raw=png(image)
        receipt,_=review.prepare(raw,None,0)
        split="train" if i<9 else "validation" if i<12 else "test"
        key=str(i)
        inputs[key]=(raw,None,None)
        rows.append({"source":key,"layout":None,"region":0,"annotation":None,
                     "family":f"family-{i}","split":split,"acceptedReceiptSha256":sem.digest(receipt)})
    return {"contract":review.MANIFEST,"examples":rows},inputs


def test_corpus_review_and_family_gate():
    manifest,inputs=fixtures()
    load=lambda row:inputs[row["source"]]
    result=review.build(manifest,load)
    assert result["counts"]=={"train":9,"validation":3,"test":3}
    assert result["corpusSha256"]==sem.digest({k:v for k,v in result.items() if k!="corpusSha256"})
    assert not result["runtimePromotion"]
    manifest["examples"][-1]["family"]=manifest["examples"][0]["family"]
    with pytest.raises(ValueError,match="Family crosses"):
        review.build(manifest,load)


def test_corpus_rejects_unreviewed_and_duplicate_sources():
    manifest,inputs=fixtures()
    load=lambda row:inputs[row["source"]]
    manifest["examples"][0]["acceptedReceiptSha256"]="0"*64
    with pytest.raises(ValueError,match="exact accepted"):
        review.build(manifest,load)
    manifest,inputs=fixtures()
    manifest["examples"][1].update(source="0",acceptedReceiptSha256=manifest["examples"][0]["acceptedReceiptSha256"])
    with pytest.raises(ValueError,match="Duplicate source"):
        review.build(manifest,load)
