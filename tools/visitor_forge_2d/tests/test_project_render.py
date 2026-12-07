"""Actual CPU preview, project policy and provenance isolation."""
import copy
import json

import pytest
from PIL import Image

from test_project_workspace import profile
from visitor_forge_2d.project_store import create, resume
from visitor_forge_2d.project_render import execute
from visitor_forge_2d.project_workspace import main


def job(ctx):
    return {"contract":"A7_PROJECT_RENDER_V1","projectId":ctx["profile"]["id"],
            "profileSha256":ctx["profileSha256"],"jobId":"preview",
            "format":"rgba8888","scaleClass":"hero",
            "recipe":{"contract":"A7_VOLUMETRIC_V1","materials":{"green":[30,150,60]},
                      "camera":{"span":5,"target":[0,0,1]},
                      "parts":[{"id":"body","kind":"box","material":"green",
                                "center":[0,0,1],"radii":[.5,.25,1]}]}}


def test_two_projects_and_provenance(tmp_path):
    a = create(tmp_path,profile())
    bprofile = profile("beta")
    bprofile["camera"]["elevation"]=20
    bprofile["lighting"]["ambient"]=.7
    bprofile["export"]["referenceHeightsPx"]["hero"]=96
    bprofile["export"]["directions"]=["north","west"]
    bprofile["export"]["formats"]=["rgb565"]
    b = create(tmp_path,bprofile)
    first=job(a)
    second={**job(b),"format":"rgb565"}
    source=copy.deepcopy(first)
    x=execute(tmp_path,"alpha",first)
    y=execute(tmp_path,"beta",second)
    assert first==source
    assert x["profileSha256"]==a["profileSha256"]
    assert x["rowOrder"]==["south"] and y["rowOrder"]==["north","west"]
    assert x["scale"]["camera"]["elevation"]==35
    assert y["scale"]["camera"]["elevation"]==20
    for ctx,manifest in ((a,x),(b,y)):
        root=tmp_path/ctx["profile"]["id"]/"renders"/"preview"
        assert json.loads((root/"project-render.json").read_text())==manifest
        assert not manifest["runtimePromotion"] and not manifest["artApproved"]
        assert manifest["totalBytes"]==sum(v["bytes"] for v in manifest["views"].values())
        assert resume(tmp_path,ctx["profile"]["id"])==ctx
        reference=manifest["scale"]["referenceDirection"]
        with Image.open(root/(reference+".png")) as im:
            box=im.getbbox()
            assert abs(box[3]-box[1]-manifest["scale"]["targetHeightPx"])<=2
    with pytest.raises(FileExistsError):
        execute(tmp_path,"alpha",first)


@pytest.mark.parametrize("defect",["project","hash","camera","lighting","contract",
                                   "format","scale","class","path","exception"])
def test_invalid_request_before_output(tmp_path,defect):
    ctx=create(tmp_path,profile())
    req=job(ctx)
    if defect=="project": req["projectId"]="beta"
    if defect=="hash": req["profileSha256"]="stale"
    if defect=="camera": req["recipe"]["camera"]["elevation"]=28
    if defect=="lighting": req["recipe"]["lighting"]={}
    if defect=="contract": req["recipe"]["contract"]="WRONG"
    if defect=="format": req["format"]="rgb565"
    if defect=="scale": req["heightPx"]=96
    if defect=="class": req["scaleClass"]="giant"
    if defect=="path": req["jobId"]="../beta"
    if defect=="exception": req["budgetException"]="large"
    with pytest.raises(ValueError):
        execute(tmp_path,"alpha",req)
    assert not (tmp_path/"alpha"/"renders").exists()


def test_budget_exception_is_explicit(tmp_path):
    p=profile()
    p["export"].update(defaultBudgetBytes=1,allowBudgetExceptions=True)
    ctx=create(tmp_path,p)
    req=job(ctx)
    result=execute(tmp_path,"alpha",req)
    assert not result["withinBudget"] and not result["budgetAccepted"]
    req.update(jobId="giant",budgetException="Large creature; retain silhouette")
    req.pop("scaleClass")
    req["heightPx"]=160
    result=execute(tmp_path,"alpha",req)
    assert result["scale"]["targetHeightPx"]==160
    assert not result["withinBudget"] and result["budgetAccepted"]
    assert not result["runtimePromotion"]


def test_render_cli(tmp_path,capsys):
    ctx=create(tmp_path,profile())
    path=tmp_path/"job.json"
    path.write_text(json.dumps(job(ctx)))
    assert main(["--root",str(tmp_path),"render","alpha","--request",str(path)])==0
    assert json.loads(capsys.readouterr().out)["projectId"]=="alpha"


def test_large_static_asset_at_native_height(tmp_path):
    p=profile()
    p["export"]["directions"]=["south"]
    ctx=create(tmp_path,p)
    req=job(ctx)
    req.pop("scaleClass")
    req["heightPx"]=1000
    req["recipe"]["parts"][0]["radii"]=[.1,.1,1]
    result=execute(tmp_path,"alpha",req)
    assert 1000<=result["scale"]["size"]<=1024
    assert result["scale"]["targetHeightPx"]==1000
    assert abs(result["views"]["south"]["visibleHeightPx"]-1000)<=2
    assert not result["runtimePromotion"]
