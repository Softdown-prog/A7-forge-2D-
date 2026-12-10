from copy import deepcopy
from io import BytesIO

from PIL import Image,ImageDraw
import pytest

from visitor_forge_2d import terrania_character_preflight as pre
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_character_views as views
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_animation import job as clip_job,frames
from test_dataset_character_views import receipt


def job(profile="experimental96"):
    idle=clip_job()
    source=idle["viewsJob"]
    size=96 if profile=="experimental96" else 160
    source.update(canvas=size,anchor=[size//2,72] if size==96 else [80,123])
    for v in source["views"].values():
        v["rig"]["condition"]["canvas"]=size
        v["rigSha256"]=outfit.sha(v["rig"])
    idle.update(frameCount=2,viewsJobSha256=sem.digest(source))
    for d in views.DIRECTIONS:
        idle["tracks"][d]=[{"frame":0,"rotations":{}},{"frame":1,"rotations":{"right_upper_arm":.2}},
                           {"frame":2,"rotations":{}}]
    walk=deepcopy(idle)
    walk.update(clipId="walk",frameCount=6)
    for d in views.DIRECTIONS:
        walk["tracks"][d]=[{"frame":0,"rotations":{}},{"frame":3,"rotations":{"right_upper_arm":.6}},
                           {"frame":6,"rotations":{}}]
    return {"contract":pre.JOB,"hero":"knight","profile":profile,
            "idle":{"job":idle,"sha256":sem.digest(idle)},"walk":{"job":walk,"sha256":sem.digest(walk)}}


def runner(v):
    size=v["rig"]["condition"]["canvas"]
    i=v["appearance"]["parts"]["head"]["color"][0]-100
    angle=v["pose"]["rotations"]["right_upper_arm"]
    im=Image.new("RGBA",(size,size))
    draw=ImageDraw.Draw(im)
    top=30 if size==160 else 20
    height=86 if size==160 else 45
    draw.rectangle((20,top,40,top+height-1),fill=(100+i,80,60,255))
    draw.rectangle((40,top+10,44+i+round(angle*10),top+15),fill=(30,100,150,255))
    r,a=receipt(v,im)
    a.update({"pose-frames.json":frames(v),"pose.json":deepcopy(v["pose"]),"rig.json":deepcopy(v["rig"])})
    return r,a


@pytest.mark.parametrize("profile,size",[("experimental96",96),("hero160",160)])
def test_packing_reorders_rows_without_pixel_changes(profile,size):
    j=job(profile)
    report,assets=pre.run(j,sem.digest(j),runner)
    assert report["status"]=="review_required" and len(report["cells"])==32
    assert report["rowOrder"]==["south","north","east","west"]
    assert report["sourcePixelsPreserved"] and not report["runtimePromotion"]
    assert report["heroReaderDimensionsMatch"]==(size==160)
    assert report["decodedRgbaBytes"]==size*size*128
    with Image.open(BytesIO(assets["experimental-locomotion.png"])) as sheet:
        assert sheet.size==(8*size,4*size) and sheet.mode=="RGBA"
        for y,d in enumerate(pre.ROWS):
            for x in range(8):
                name,i=("idle",x) if x<2 else ("walk",x-2)
                with Image.open(BytesIO(assets[f"{name}/frame-{i:02d}/{d}/view.png"])) as im:
                    assert sheet.crop((x*size,y*size,(x+1)*size,(y+1)*size)).tobytes()==im.tobytes()


def test_wrong_profile_and_clip_identity_block_before_render():
    j=job()
    j["profile"]="hero160"
    with pytest.raises(ValueError,match="native cell"):
        pre.prepare(j,sem.digest(j))
    j=job()
    j["walk"]["job"]["viewsJob"]["characterId"]="other"
    j["walk"]["job"]["viewsJobSha256"]=sem.digest(j["walk"]["job"]["viewsJob"])
    j["walk"]["sha256"]=sem.digest(j["walk"]["job"])
    with pytest.raises(ValueError,match="share exact"):
        pre.prepare(j,sem.digest(j))


def test_source_failure_and_scale_mismatch_block():
    j=job()
    def broken(v):
        raise OSError("renderer unavailable")
    report,assets=pre.run(j,sem.digest(j),broken)
    assert report["reason"]=="source_clip_blocked" and "experimental-locomotion.png" not in assets
    j=job("hero160")
    j["hero"]="mage"
    report,assets=pre.run(j,sem.digest(j),runner)
    assert report["reason"]=="hero_reader_scale_mismatch"
    assert "diagnostic-atlas.png" in assets and "experimental-locomotion.png" not in assets


def test_budget_rejects_without_palette_reduction(monkeypatch):
    j=job()
    monkeypatch.setattr(pre,"MAX_PNG",1)
    report,assets=pre.run(j,sem.digest(j),runner)
    assert report["reason"]=="experimental_atlas_budget_exceeded"
    assert report["quantization"]=="none" and "experimental-locomotion.png" not in assets
