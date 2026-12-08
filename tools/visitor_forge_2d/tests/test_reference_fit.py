import copy
import json
from pathlib import Path

import pytest
from PIL import Image

from visitor_forge_2d.reference_fit import fit, metrics, normalized, reference_mask, scaled
from visitor_forge_2d.volumetric import mesh, render
from visitor_forge_2d.volume_game_scale import plan_scale

PROJECTS = Path(__file__).resolve().parents[1]/"projects"/"terrania"/"wizard"


def fixture():
    return {"contract":"A7_VOLUMETRIC_V1","assetId":"fit_fixture",
            "camera":{"elevation":28,"span":5,"target":[0,0,1.5]},
            "materials":{"cloth":[80,60,100]},
            "parts":[{"id":"base","kind":"box","material":"cloth","center":[0,0,.7],
                      "radii":[.4,.3,.7]},
                     {"id":"top","kind":"box","material":"cloth","center":[0,0,1.9],
                      "radii":[.65,.3,.5]}]}


def report_for(recipe, size=128):
    with render(recipe,mesh(recipe),"south",size) as im:
        mask=im.getchannel("A").resize((24,24),Image.Resampling.BOX)
        signature=format(int("".join("1" if v>=64 else "0" for v in mask.getdata()),2),"0144x")
    return {"contract":"A7_REFERENCE_SUMMARY_V1","sourceSha256":"0"*64,
            "frames":[{"action":"idle","index":0,"box":[0,0,size,size],"mask24Hex":signature}]}


def test_metrics_preserve_aspect_and_report_difference():
    a=Image.new("L",(16,32),255)
    b=Image.new("L",(32,32),255)
    target=normalized(a,2)
    assert metrics(target,target)["iou"]==1
    result=metrics(target,normalized(b,2))
    assert result["iou"]==.5 and result["missingPixels"]==0 and result["excessPixels"]==2048
    assert len(result["bandsTopToBottom"])==4


def test_fit_bounded_nonmutating_and_deterministic():
    recipe=fixture()
    before=copy.deepcopy(recipe)
    group={"name":"top","parts":["top"],"pivot":[0,0,1.9]}
    target=scaled(recipe,group,1.1)
    report=report_for(target)
    result=fit(recipe,report,"idle",0,"south",[group],64)
    assert result==fit(recipe,report,"idle",0,"south",[group],64)
    assert recipe==before
    assert result["renderAttempts"]==3
    assert result["bestIou"]>=result["baseline"]["iou"]
    assert result["proposedRecipe"]["parts"][0]==recipe["parts"][0]
    assert result["proposedRecipe"]["camera"]==recipe["camera"]
    assert not result["artApproved"] and not result["runtimePromotion"]
    assert len(result["trials"])==2


def test_reference_aspect_and_rejected_group():
    report={"contract":"A7_REFERENCE_SUMMARY_V1","sourceSha256":"0"*64,
            "frames":[{"action":"idle","index":0,"box":[0,0,160,80],"mask24Hex":"f"*144}]}
    assert reference_mask(report,"idle",0).size==(160,80)
    recipe=fixture()
    with pytest.raises(ValueError,match="overlapping"):
        fit(recipe,report,"idle",0,"south",[{"name":"bad","parts":["missing"],"pivot":[0,0,0]}])
    recipe["rig"]={}
    with pytest.raises(ValueError,match="rigged"):
        fit(recipe,report,"idle",0,"south",[{"name":"top","parts":["top"],"pivot":[0,0,0]}])


def test_wizard_reference_and_native_recipe_pilot():
    recipe=json.loads((PROJECTS/"wizard_v01.recipe.json").read_text())
    report=json.loads((PROJECTS/"reference.summary.json").read_text())
    groups=json.loads((PROJECTS/"reference.fit-groups.json").read_text())
    result=fit(recipe,report,"idle",0,"south",groups[:1],64)
    assert result["renderAttempts"]==3
    assert 0<=result["baseline"]["iou"]<=result["bestIou"]<=1
    assert not result["artApproved"]


def test_verified_idle_detail_and_wrong_source():
    report=json.loads((PROJECTS/"reference.summary.json").read_text())
    detail=json.loads((PROJECTS/"reference.detail.idle.json").read_text())
    from visitor_forge_2d.reference_detail import unpack
    assert len(unpack(detail))==6
    assert reference_mask(report,"idle",0,detail=detail).size==(160,156)
    with pytest.raises(ValueError,match="source mismatch"):
        reference_mask(report,"idle",0,detail={**detail,"sourceSha256":"0"*64})
    with pytest.raises(ValueError,match="frame mismatch"):
        reference_mask(report,"walk",0,detail=detail)
    with pytest.raises(ValueError,match="integrity mismatch"):
        reference_mask(report,"idle",0,detail={**detail,"maskSha256":"0"*64})


def test_wizard_detailed_fit_measurement(capsys):
    from time import perf_counter
    recipe=json.loads((PROJECTS/"wizard_v01.recipe.json").read_text())
    report=json.loads((PROJECTS/"reference.summary.json").read_text())
    detail=json.loads((PROJECTS/"reference.detail.idle.json").read_text())
    groups=json.loads((PROJECTS/"reference.fit-groups.json").read_text())
    start=perf_counter()
    result=fit(recipe,report,"idle",0,"south",groups,96,detail=detail)
    elapsed=perf_counter()-start
    assert result["renderAttempts"]==7 and result["referenceResolution"]=="detail64"
    assert 0<=result["baseline"]["iou"]<=result["bestIou"]<=1
    assert not result["artApproved"] and not result["runtimePromotion"]
    # Emit evidence in normal pytest logs even with capture enabled.
    # Timing is deliberately outside the deterministic fit report.
    with capsys.disabled():
        print("A7_WIZARD_FIT_METRICS "+json.dumps({
            "resolution":result["referenceResolution"],
            "baselineIou":result["baseline"]["iou"],"bestIou":result["bestIou"],
            "bestChange":result["bestChange"],"trials":result["trials"],
            "renderAttempts":result["renderAttempts"],"elapsedSeconds":round(elapsed,3),
            "inputRecipeSha256":result["inputRecipeSha256"],
            "proposedRecipeSha256":result["proposedRecipeSha256"]
        },sort_keys=True),flush=True)
