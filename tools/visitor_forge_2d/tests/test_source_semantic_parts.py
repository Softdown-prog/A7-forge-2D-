from hashlib import sha256
from io import BytesIO
from PIL import Image,ImageDraw
import pytest
from visitor_forge_2d import source_semantic_parts as parts
from visitor_forge_2d import semantic_knowledge as sem


def png(im):
    out=BytesIO()
    im.save(out,format="PNG")
    return out.getvalue()


def sample(i, role):
    im=Image.new("RGBA",(96,96),"#557799")
    mask=Image.new("L",im.size)
    d=ImageDraw.Draw(mask)
    if role=="blade":
        d.rectangle((40,5,50+i*7,88),fill=255)
    else:
        d.rectangle((5,30,88,42+i*5),fill=255)
    raw=png(im)
    form={"contract":parts.FORM,"projectId":"terrania","sourceSha256":sha256(raw).hexdigest(),
          "sourceSize":[96,96],"box":[0,0,96,96],"partId":role,"category":"objects","role":role}
    # Make original bytes distinct across families without changing annotated geometry.
    im.putpixel((0,0),(i,50,80 if role=="blade" else 90,255))
    raw=png(im)
    form["sourceSha256"]=sha256(raw).hexdigest()
    return form,raw,png(mask)


def fixtures():
    rows,inputs=[],{}
    for i,split in enumerate(parts.SPLITS):
        for role in ("blade","plank"):
            key=f"{role}-{i}"
            data=sample(i,role)
            receipt,_=parts.prepare(*data)
            inputs[key]=data
            rows.append({"family":f"family-{i}","split":split,"source":key,"form":key,
                         "annotation":key,"acceptedReceiptSha256":sem.digest(receipt)})
    return {"contract":parts.MANIFEST,"projectId":"terrania","examples":rows},inputs


def test_annotation_receipt_and_transparency():
    form,raw,annotation=sample(0,"blade")
    receipt,overlay=parts.prepare(form,raw,annotation)
    assert receipt["role"]=="blade" and len(receipt["vector"])==36
    assert overlay.size==(96,96) and not receipt["sourceSegmentationInferred"]
    with pytest.raises(ValueError,match="identity"):
        parts.prepare({**form,"sourceSha256":"0"*64},raw,annotation)
    im=Image.new("RGBA",(96,96))
    raw=png(im)
    with pytest.raises(ValueError,match="transparent"):
        parts.prepare({**form,"sourceSha256":sha256(raw).hexdigest()},raw,annotation)


def test_corpus_and_recognition():
    manifest,inputs=fixtures()
    data=parts.build(manifest,lambda row:inputs[row["source"]])
    sha=data["corpusSha256"]
    rows=parts.validate(data,sha)
    assert len(rows)==6
    report=parts.benchmark(data,sha)
    assert report["sharedRoles"]==2 and report["samples"]==2
    assert report["status"]=="measured"
    for method in ("nearest","prototype"):
        r=report["methods"][method]
        assert r["correct"]+r["wrong"]+r["abstained"]==2
    assert parts.benchmark(data,sha,"test")["samples"]==2
    fitted=parts.fit(rows)
    assert len(fitted[0])==2
    assert parts.recognize(rows[0]["review"]["vector"],({},{}))["status"]=="abstained"


def test_gates():
    manifest,inputs=fixtures()
    load=lambda row:inputs[row["source"]]
    manifest["examples"][-1]["family"]="family-0"
    with pytest.raises(ValueError,match="Family"):
        parts.build(manifest,load)
    manifest,inputs=fixtures()
    manifest["examples"][0]["acceptedReceiptSha256"]="0"*64
    with pytest.raises(ValueError,match="receipt"):
        parts.build(manifest,lambda row:inputs[row["source"]])
    manifest,inputs=fixtures()
    data=parts.build(manifest,lambda row:inputs[row["source"]])
    data["examples"][0]["review"]["vector"][0]=0.999
    with pytest.raises(ValueError,match="identity"):
        parts.validate(data,data["corpusSha256"])
