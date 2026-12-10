from copy import deepcopy
from io import BytesIO

from PIL import Image,ImageDraw,ImageOps
import pytest

from visitor_forge_2d import dataset_character_views as views
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_rig import fixture
from test_dataset_character_appearance import style


def job():
    r,_=fixture()
    v={}
    for i,d in enumerate(views.DIRECTIONS):
        rig=deepcopy(r)
        rig["bones"][0]["joint_offset"][0]=.01*i
        appearance=style()
        appearance["parts"]["head"]["color"]=[100+i,90,70]
        v[d]={"rig":rig,"rigSha256":outfit.sha(rig),
              "pose":{"schema":character.POSE,"rotations":{}},
              "appearance":appearance,"outfit":{"schema":outfit.OUTFIT,"wardrobe":{},"equipment":[]}}
    return {"contract":views.JOB,"characterId":"pilot","canvas":64,"anchor":[32,60],"views":v}


def picture(i):
    im=Image.new("RGBA",(64,64))
    draw=ImageDraw.Draw(im)
    draw.rectangle((20,15,40,49),fill=(100+i,80,60,255))
    draw.rectangle((40,30,44+i,35),fill=(30,100,150,255))
    return im


def receipt(v,im):
    raw=outfit.encode(im)
    r={"contract":outfit.RESULT,"rigSha256":v["rigSha256"],"outfitSha256":outfit.sha(v["outfit"]),
       "status":"review_required","reason":None,"geometryPreserved":True,"equipmentChecks":[],
       "candidatePngSha256":bridge.digest(raw),"targetUsed":False,"trainingEligible":False,
       "artApproved":False,"runtimePromotion":False}
    return {**r,"resultSha256":sem.digest(r)},{"candidate.png":raw}


def test_four_views_independently_rendered_and_packed():
    j=job()
    calls=[]
    def runner(v):
        i=v["appearance"]["parts"]["head"]["color"][0]-100
        calls.append(i)
        return receipt(v,picture(i))
    report,assets=views.run(j,sem.digest(j),runner)
    assert calls==[0,1,2,3]
    assert report["status"]=="review_required" and report["validViews"]==4
    assert not report["neuralMultiView"] and not report["runtimePromotion"]
    assert report["directionOrder"]==list(views.DIRECTIONS)
    with Image.open(BytesIO(assets["spritesheet.png"])) as sheet:
        assert sheet.size==(64,256)
        for i in range(4):
            assert sheet.crop((0,64*i,64,64*(i+1))).tobytes()==picture(i).tobytes()


@pytest.mark.parametrize("mirror",[False,True])
def test_duplicate_and_shifted_mirror_block_sheet(mirror):
    j=job()
    original=picture(0)
    def runner(v):
        i=v["appearance"]["parts"]["head"]["color"][0]-100
        if i==1:
            im=ImageOps.mirror(original) if mirror else original
            moved=Image.new("RGBA",im.size)
            moved.paste(im,(1,0))
            return receipt(v,moved)
        return receipt(v,picture(i))
    report,assets=views.run(j,sem.digest(j),runner)
    assert report["status"]=="blocked"
    assert report["collisions"][0]["reason"]==("mirrored_render" if mirror else "duplicate_render")
    assert "spritesheet.png" not in assets


def test_invalid_job_never_runs():
    j=job()
    fail=lambda _:pytest.fail("must not render invalid job")
    with pytest.raises(ValueError,match="Exact"):
        views.run(j,"0"*64,fail)
    j["views"]["north"]=deepcopy(j["views"]["south"])
    with pytest.raises(ValueError,match="Repeated"):
        views.run(j,sem.digest(j),fail)
    j=job()
    del j["views"]["west"]
    with pytest.raises(ValueError,match="four"):
        views.run(j,sem.digest(j),fail)


def test_rejection_and_clipping_are_not_hidden():
    j=job()
    def runner(v):
        i=v["appearance"]["parts"]["head"]["color"][0]-100
        if i==0:
            raise OSError("backend unavailable")
        im=picture(i)
        if i==1:
            ImageDraw.Draw(im).point((0,0),fill=(255,0,0,255))
        return receipt(v,im)
    report,assets=views.run(j,sem.digest(j),runner)
    assert report["views"]["south"]["status"]=="error"
    assert report["views"]["east"]["reason"]=="direction_clipped"
    assert report["validViews"]==2 and report["status"]=="blocked"
    assert "spritesheet.png" not in assets


def test_equipment_identity_is_preserved():
    from test_dataset_character_appearance import wardrobe
    j=job()
    j["views"]["south"]["outfit"]=wardrobe()
    with pytest.raises(ValueError,match="equipment identity"):
        views.preflight(j,sem.digest(j))
