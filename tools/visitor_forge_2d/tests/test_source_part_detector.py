from hashlib import sha256
from io import BytesIO
from PIL import Image,ImageDraw,ImageChops
import pytest
from visitor_forge_2d import source_part_detector as detector
from visitor_forge_2d import source_semantic_parts as semantic
from visitor_forge_2d import visual_observation_v2 as pilot


def png(im):
    out=BytesIO()
    im.save(out,format="PNG")
    return out.getvalue()


def source():
    image=Image.new("RGBA",(100,80))
    draw=ImageDraw.Draw(image)
    draw.rectangle((20,10,49,69),fill="#b22a28")
    draw.rectangle((50,25,75,54),fill="#315ec0")
    draw.rectangle((26,30,34,38),fill=(0,0,0,0))
    return image


def test_color_parts_and_native_masks():
    image=source()
    raw=png(image)
    report,assets=detector.inspect(raw)
    other,other_assets=detector.inspect(raw)
    assert report==other and assets==other_assets
    assert not report["trainingEligible"]
    assert len(report["proposals"])==3
    for row in report["proposals"]:
        mask=Image.open(BytesIO(assets[row["id"]+"-mask.png"]))
        alpha=image.crop(row["box"]).getchannel("A")
        assert mask.size==tuple(row["size"])
        assert not ImageChops.subtract(mask,alpha).getbbox()
        assert len(row["vector"])==36 and row["recognition"] is None
    red=next(r for r in report["proposals"] if r["box"]==[20,10,50,70])
    assert red["pixels"]==30*60-81
    assert Image.open(BytesIO(assets[red["id"]+"-mask.png"])).getpixel((8,23))==0


def test_evaluation_native_coordinates_and_checksum():
    raw=png(source())
    report,assets=detector.inspect(raw)
    form={"contract":semantic.FORM,"projectId":"terrania","sourceSha256":sha256(raw).hexdigest(),
          "sourceSize":[100,80],"box":[50,25,76,55],"partId":"blue",
          "category":"objects","role":"plank"}
    annotation=png(Image.new("L",(26,30),255))
    result=detector.evaluate(report,assets,[(form,raw,annotation)])
    assert result["recallAt90"]==1
    assert result["parts"][0]["best"]["iou"]==1
    name=report["proposals"][0]["id"]+"-mask.png"
    with pytest.raises(ValueError,match="checksum"):
        detector.evaluate(report,{**assets,name:b"wrong"},[(form,raw,annotation)])


def test_ambiguous_and_component_budget():
    im=Image.new("RGB",(50,50),"white")
    ImageDraw.Draw(im).rectangle((0,0,24,49),fill="blue")
    report,assets=detector.inspect(png(im))
    assert report["structure"]=="opaque_background_unresolved"
    assert not report["proposals"] and not assets
    im=Image.new("RGBA",(100,100))
    d=ImageDraw.Draw(im)
    for y in range(0,100,10):
        for x in range(0,100,10):
            d.rectangle((x,y,x+3,y+3),fill="red")
    groups,dropped=detector.components(im,im.getchannel("A"),False,limit=4)
    assert len(groups)==4 and dropped==96


def test_no_automatic_segmentation_of_uniform_attached_parts():
    image=Image.new("RGBA",(40,40))
    ImageDraw.Draw(image).rectangle((5,5,34,34),fill="red")
    report,_=detector.inspect(png(image))
    assert len(report["proposals"])==1
    assert report["proposals"][0]["methods"]==["connected_foreground","connected_color_bin"]
    assert not report["semanticSegmentationConfirmed"]
