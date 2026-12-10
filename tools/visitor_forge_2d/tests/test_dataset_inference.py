from copy import deepcopy
import json

import pytest

from visitor_forge_2d import dataset_inference as infer
from visitor_forge_2d import dataset_bridge as bridge
from test_dataset_bridge import program,png

REPORT="a"*64
WEIGHTS="b"*64


def fixture():
    commands=program()
    attrs={"kind":"primitive","category":"ellipsoid","canvas":64,"aspect":"balanced",
           "relief":"medium","color":[120,90,70]}
    result={"schema":infer.UPSTREAM_RESULT,"input":deepcopy(attrs),"model":{
        "schema":infer.MODEL,"weights_sha256":WEIGHTS,"report_sha256":REPORT,
        "legacy_material_support_unverified":False},
        "art_approved":False,"promotion_approved":False,"status":"candidate",
        "recipe":deepcopy(commands["commands"][0]["params"]),"commands":commands,
        "prediction":{"fields":list(infer.FIELDS),"values":[0.]*11,"active_mask":[True]*8+[False]*3}}
    return attrs,result


def render(commands):
    return bridge.verify(commands,commands["commands"][0]["params"],commands,png())


def test_handoff_retains_model_and_commands():
    attrs,pred=fixture()
    before=bridge.canonical(pred)
    report,assets=infer.handoff(pred,attrs,REPORT,WEIGHTS,render)
    assert report["status"]=="review_required"
    assert report["model"]==pred["model"]
    assert report["inferenceSha256"]==bridge.digest(before)
    assert report["bridgeResultSha256"]==assets["bridge.json"]["resultSha256"]
    assert assets["candidate.png"]==png()
    assert not report["targetUsed"] and not report["trainingEligible"]
    assert not report["artApproved"] and not report["runtimePromotion"]
    assert bridge.canonical(pred)==before


def test_abstention_never_renders():
    attrs,pred=fixture()
    for key in ("recipe","commands","prediction"):
        del pred[key]
    pred.update(status="rejected",reason="unsupported_training_category_or_material")
    report,assets=infer.handoff(pred,attrs,REPORT,WEIGHTS,
                              lambda _:pytest.fail("must not render rejection"))
    assert report["status"]=="rejected" and report["reason"]==pred["reason"]
    assert set(assets)=={"inference.json"}


def test_exact_model_and_condition_and_recipe():
    attrs,pred=fixture()
    with pytest.raises(ValueError,match="model identity"):
        infer.handoff(pred,attrs,REPORT,"c"*64,render)
    with pytest.raises(ValueError,match="result"):
        infer.handoff(pred,dict(attrs,aspect="wide"),REPORT,WEIGHTS,render)
    modified=deepcopy(pred)
    modified["recipe"]["rx"]=.6
    with pytest.raises(ValueError,match="recipe"):
        infer.handoff(modified,attrs,REPORT,WEIGHTS,render)
    modified=deepcopy(pred)
    modified["promotion_approved"]=True
    with pytest.raises(ValueError,match="approval"):
        infer.handoff(modified,attrs,REPORT,WEIGHTS,render)
    modified=deepcopy(pred)
    modified["prediction"]["values"][10]=.1
    with pytest.raises(ValueError,match="numeric"):
        infer.handoff(modified,attrs,REPORT,WEIGHTS,render)


def test_snapshot_hashes_and_protocol(tmp_path):
    weights=b"fixture bytes, not executable model"
    wh=bridge.digest(weights)
    report={"schema":infer.MODEL,"evaluation":"seed_group_in_domain","weights_sha256":wh}
    raw=json.dumps(report).encode()
    rh=bridge.digest(raw)
    (tmp_path/"weights.npz").write_bytes(weights)
    (tmp_path/"report.json").write_bytes(raw)
    assert infer.model_snapshot(tmp_path,rh,wh)=={"report.json":raw,"weights.npz":weights}
    with pytest.raises(ValueError,match="hash mismatch"):
        infer.model_snapshot(tmp_path,rh,WEIGHTS)
    (tmp_path/"weights.npz").write_bytes(b"changed")
    with pytest.raises(ValueError,match="hash mismatch"):
        infer.model_snapshot(tmp_path,rh,wh)


def test_run_preserves_rejection_without_bridge(monkeypatch,tmp_path):
    attrs,pred=fixture()
    for key in ("recipe","commands"):
        del pred[key]
    pred.update(status="rejected",reason="prediction violates requested aspect or relief")
    monkeypatch.setattr(infer,"infer_backend",lambda *args:pred)
    monkeypatch.setattr(bridge,"run",lambda *args:pytest.fail("must not use fallback"))
    report,_=infer.run(attrs,tmp_path,tmp_path,REPORT,WEIGHTS)
    assert report["status"]=="rejected"
