from hashlib import sha256
from io import BytesIO

from PIL import Image, ImageDraw
import pytest
from visitor_forge_2d import primitive_authoring as author
from visitor_forge_2d import source_semantic_parts as parts
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import knowledge_component_review as review


def png(image):
    out=BytesIO()
    image.save(out,format="PNG")
    return out.getvalue()


def fixture(mask):
    source=Image.new("RGBA",mask.size,(123,45,67,255))
    source.putalpha(mask)
    raw=png(source)
    annotation=png(mask)
    form={"contract":parts.FORM,"projectId":"terrania","sourceSha256":sha256(raw).hexdigest(),
          "sourceSize":list(mask.size),"box":[0,0,*mask.size],"partId":"piece",
          "category":"objects","role":"piece"}
    receipt,_=parts.prepare(form,raw,annotation)
    style={"knowledgeId":"pilot/piece","label":"wood piece","tags":["wood"],
           "paletteSlot":"wood","palette":{"wood":{"top":"#AABBCC"}}}
    return form,raw,annotation,sem.digest(receipt),style


def test_rectangular_component_and_review_contract():
    mask=Image.new("L",(64,64))
    ImageDraw.Draw(mask).rectangle((10,12,49,48),fill=255)
    args=fixture(mask)
    result,artifacts=author.author(*args)
    assert result["status"]=="candidate"
    assert result["metrics"]["iou"]>=.9
    assert not result["artApproved"] and not result["sourcePixelsCopied"]
    assert artifacts["candidate.png"].getpixel((20,20))==(170,187,204,255)
    payload=review.review(artifacts["component-form.json"],args[1],result["componentReceiptSha256"])
    assert payload["reviewStatus"]=="reviewed"
    assert result==author.author(*args)[0]


def test_hole_preserved_and_bounded():
    mask=Image.new("L",(64,64))
    d=ImageDraw.Draw(mask)
    d.rectangle((8,8,55,55),fill=255)
    d.rectangle((24,24,39,39),fill=0)
    result,assets=author.author(*fixture(mask))
    assert result["status"]=="candidate"
    assert result["metrics"]["enclosedDifferencePixels"]==0
    assert assets["candidate.png"].getpixel((30,30))[3]==0
    assert len(assets["component-form.json"]["geometry"]["layers"][0]["shapes"])<=32


def test_ellipse_and_no_pixel_trace_fallback():
    mask=Image.new("L",(64,64))
    ImageDraw.Draw(mask).ellipse((8,8,55,55),fill=255)
    result,_=author.author(*fixture(mask))
    assert result["status"]=="candidate"
    mask=Image.new("L",(64,64))
    d=ImageDraw.Draw(mask)
    for y in range(0,64,8):
        for x in range(0,64,8):
            d.rectangle((x,y,x+1,y+1),fill=255)
    assert author.run_boxes(mask) is None
    result,assets=author.author(*fixture(mask))
    assert result["status"]=="blocked" and not assets


def test_exact_review_identity():
    mask=Image.new("L",(32,32))
    ImageDraw.Draw(mask).rectangle((2,2,29,29),fill=255)
    form,raw,annotation,_,style=fixture(mask)
    with pytest.raises(ValueError,match="receipt"):
        author.author(form,raw,annotation,"0"*64,style)
