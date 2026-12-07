"""Small real-rasterizer fixture; no costly full pirate rendering in unit tests."""
import copy
import json

import pytest
from PIL import Image

from test_project_workspace import profile
from test_project_render import job
from visitor_forge_2d.project_store import create
from visitor_forge_2d.project_animation import execute
from visitor_forge_2d.project_workspace import main


def fixture(root):
    p = profile()
    p["contracts"].update(rig="A7_VOLUME_RIG_V1",animation="A7_VOLUME_CLIP_V1",
                          masks="A7_VOLUME_MASK_SPEC_V1",scale="A7_GAME_SCALE_V1")
    p["export"].update(directions=["west","south"],formats=["rgb565"],
                       defaultBudgetBytes=1,allowBudgetExceptions=True)
    ctx = create(root,p)
    req = job(ctx)
    req.update(contract="A7_PROJECT_ANIMATION_V1",format="rgb565",
               referenceClip="idle",maskSpec={"contract":"A7_VOLUME_MASK_SPEC_V1",
                                            "slots":{"body":["body"]}})
    req["recipe"]["rig"]={"contract":"A7_VOLUME_RIG_V1",
                         "joints":[{"name":"root","parent":None,"pivot":[0,0,0]}],
                         "bindings":{"body":"root"}}
    clip={"contract":"A7_VOLUME_CLIP_V1","id":"idle","loop":True,
          "frameCount":4,"frameDurationMs":100,"groundParts":["body"],
          "keyframes":[{"time":0,"rotations":{}},{"time":1,"rotations":{}}]}
    attack=copy.deepcopy(clip)
    attack.update(id="attack",loop=False)
    attack["keyframes"].insert(1,{"time":.5,"rotations":{"root":[0,35,0]}})
    req["clips"]=[clip,attack]
    return req


def test_project_animation_masks_budget_and_scale(tmp_path):
    req=fixture(tmp_path)
    original=copy.deepcopy(req)
    result=execute(tmp_path,"alpha",req)
    assert req==original
    folder=tmp_path/"alpha"/"renders"/"preview"
    assert result==json.loads((folder/"project-animation.json").read_text())
    assert result["rowOrder"]==["west","south"]
    assert result["actions"]==["idle","attack"]
    assert result["profileSha256"]==req["profileSha256"]
    assert result["scale"]["targetHeightPx"]==48
    assert not result["budgetAccepted"] and not result["runtimePromotion"]
    qa=json.loads((folder/"color-qa.json").read_text())
    assert qa["rowOrder"]==result["rowOrder"]
    assert result["totalBytes"]==sum((folder/a["formats"]["rgb565"]["file"]).stat().st_size
                                     for a in qa["actions"].values())
    assert result["totalWithMasksBytes"]==result["totalBytes"]+result["maskBytes"]
    size=result["scale"]["size"]
    for action in qa["actions"].values():
        with Image.open(folder/action["formats"]["rgb565"]["file"]) as im, \
             Image.open(folder/action["masks"]["body"]) as mask:
            assert im.size==(size*4,size*2)
            assert mask.tobytes()==im.getchannel("A").tobytes()
            for row in range(2):
                for col in range(4):
                    frame=im.crop((col*size,row*size,(col+1)*size,(row+1)*size))
                    b=frame.getbbox()
                    assert b and min(b[0],b[1],size-b[2],size-b[3])>=1
    with pytest.raises(FileExistsError):
        execute(tmp_path,"alpha",req)
    req.update(jobId="exception",budgetException="Preserve large silhouette")
    assert execute(tmp_path,"alpha",req)["budgetAccepted"]


@pytest.mark.parametrize("defect",["hash","light","rig","mask","reference","duplicate","size"])
def test_reject_before_writing(tmp_path,defect):
    req=fixture(tmp_path)
    if defect=="hash": req["profileSha256"]="stale"
    if defect=="light": req["recipe"]["lighting"]={}
    if defect=="rig": del req["recipe"]["rig"]
    if defect=="mask": req["maskSpec"]["slots"]["body"]=["missing"]
    if defect=="reference": req["referenceClip"]="missing"
    if defect=="duplicate": req["clips"].append(req["clips"][0])
    if defect=="size":
        req.pop("scaleClass")
        req["heightPx"]=1024
    with pytest.raises(ValueError):
        execute(tmp_path,"alpha",req)
    assert not (tmp_path/"alpha"/"renders").exists()


def test_cli_animation(tmp_path,capsys):
    req=fixture(tmp_path)
    path=tmp_path/"request.json"
    path.write_text(json.dumps(req))
    assert main(["--root",str(tmp_path),"animate","alpha","--request",str(path)])==0
    assert json.loads(capsys.readouterr().out)["contract"]=="A7_PROJECT_ANIMATION_RESULT_V1"


def test_large_creature_preserves_native_height(tmp_path):
    req=fixture(tmp_path)
    req.pop("scaleClass")
    req.update(heightPx=600,clips=req["clips"][:1],
               budgetException="Large creature retains native proportions")
    result=execute(tmp_path,"alpha",req)
    size=result["scale"]["size"]
    assert 512<size<=1024
    assert result["scale"]["targetHeightPx"]==600
    assert result["maxEstimatedBufferBytes"]<=result["bufferLimitBytes"]
    assert result["budgetAccepted"] and not result["artApproved"]
    folder=tmp_path/"alpha"/"renders"/"preview"
    with Image.open(folder/"idle/rgb565.png") as im, \
         Image.open(folder/"idle/mask_body.png") as mask:
        assert im.size==(size*4,size*2)
        assert im.getchannel("A").tobytes()==mask.tobytes()
        south=im.crop((0,size,size,2*size))
        b=south.getbbox()
        assert b and abs(b[3]-b[1]-600)<=2
        assert min(b[0],b[1],size-b[2],size-b[3])>=1


def test_atlas_capacity_rejects_before_output(tmp_path,monkeypatch):
    from visitor_forge_2d import volume_color_qa
    req=fixture(tmp_path)
    monkeypatch.setattr(volume_color_qa,"MAX_BUFFER_BYTES",1)
    with pytest.raises(ValueError,match="Estimated atlas buffers"):
        execute(tmp_path,"alpha",req)
    assert not (tmp_path/"alpha"/"renders").exists()


def test_large_atlas_guard_without_allocations():
    from visitor_forge_2d.volume_color_qa import validate_sheet_capacity
    groups={"slots":{"body":["body"]}}
    from visitor_forge_2d.volume_color_qa import MAX_BUFFER_BYTES
    assert MAX_BUFFER_BYTES == 2*1024**3
    estimate=validate_sheet_capacity(1024,4,["south","east","north","west"],groups)
    assert 256*1024**2 < estimate <= MAX_BUFFER_BYTES
    with pytest.raises(ValueError,match="preserve scale"):
        validate_sheet_capacity(1024,32,["south","east","north","west"],groups)
