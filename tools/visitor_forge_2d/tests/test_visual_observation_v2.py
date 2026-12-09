from hashlib import sha256
from io import BytesIO
from PIL import Image,ImageDraw,ImageChops
import pytest
from visitor_forge_2d import visual_observation_v2 as v2


def raw(image):
    out=BytesIO()
    image.save(out,format="PNG")
    return out.getvalue()


def sheet(missing=False):
    image=Image.new("RGBA",(1400,1000))
    draw=ImageDraw.Draw(image)
    for y in range(2):
        for x in range(4):
            if missing and (x,y)==(3,1):
                continue
            left,top=40+x*340,40+y*460
            draw.rectangle((left,top,left+240,top+300),fill="#6789abff")
            draw.rectangle((left+50,top+50,left+90,top+90),fill=(0,0,0,0))
    return image


def test_native_sheet_and_alpha_holes():
    image=sheet()
    report,assets=v2.inspect(raw(image))
    assert report["size"]==[1400,1000]
    assert report["structure"]=="spatial_grid_candidate"
    assert len(report["regions"])==8
    for row in report["regions"]:
        mask=Image.open(BytesIO(assets[f'mask-{row["index"]}.png']))
        alpha=image.crop(tuple(row["box"])).getchannel("A").point(lambda v:255 if v>=128 else 0)
        assert mask.size==tuple(row["size"])==(241,301)
        assert ImageChops.difference(mask,alpha).getbbox() is None
        assert mask.getpixel((60,60))==0
        assert len(row["descriptor"])==36
        assert not row["trainingEligible"]
    assert not report["trainingEligible"] and report["sequence"]=="unknown"


def test_partial_grid_and_cell_budget():
    report,_=v2.inspect(raw(sheet(True)))
    assert report["structure"]=="partial_grid_candidate"
    assert sum(r["state"]=="candidate" for r in report["regions"])==7
    assert report["regions"][-1]["reason"]=="empty_cell"
    report,assets=v2.inspect(raw(sheet()),max_cell=1000)
    assert not assets
    assert all(r["reason"]=="cell_pixel_limit" for r in report["regions"])


def test_opaque_interior_is_uncertain_not_filled():
    image=Image.new("RGB",(100,100),"white")
    draw=ImageDraw.Draw(image)
    draw.rectangle((10,10,89,89),fill="black")
    draw.rectangle((30,30,40,40),fill="white")
    report,assets=v2.inspect(raw(image))
    row=report["regions"][0]
    assert row["uncertainInteriorPixels"]==121
    mask=Image.open(BytesIO(assets["mask-0.png"]))
    uncertain=Image.open(BytesIO(assets["uncertain-0.png"]))
    assert mask.getpixel((35,35))==0
    assert uncertain.getpixel((35,35))==255
    assert not row["trainingEligible"]


def test_ambiguous_background_and_explicit_native_boxes():
    image=Image.new("RGB",(200,100),"white")
    draw=ImageDraw.Draw(image)
    draw.rectangle((100,0,199,99),fill="blue")
    draw.rectangle((10,10,70,80),fill="black")
    data=raw(image)
    report,assets=v2.inspect(data)
    assert report["structure"]=="opaque_background_unresolved" and not assets
    layout={"contract":v2.LAYOUT,"sourceSha256":sha256(data).hexdigest(),
            "size":[200,100],"boxes":[[0,0,90,100],[90,0,200,100]]}
    report,assets=v2.inspect(data,layout)
    assert report["regions"][0]["state"]=="candidate"
    assert report["regions"][1]["state"]=="unresolved"
    assert "mask-0.png" in assets and "mask-1.png" not in assets
    with pytest.raises(ValueError):
        v2.inspect(data,{**layout,"sourceSha256":"0"*64})
    with pytest.raises(ValueError):
        v2.inspect(data,{**layout,"boxes":[[0,0,100,100],[90,0,200,100]]})


def test_sheet_budget_and_ambiguous_gutters():
    with pytest.raises(ValueError,match="sheet_pixel_limit"):
        v2.inspect(raw(sheet()),max_sheet=1_000_000)
    image=Image.new("RGBA",(150,100))
    draw=ImageDraw.Draw(image)
    draw.rectangle((5,5,10,30),fill="red")
    draw.rectangle((50,5,140,30),fill="red")
    report,assets=v2.inspect(raw(image))
    assert report["structure"]=="ambiguous_gutters" and not assets
