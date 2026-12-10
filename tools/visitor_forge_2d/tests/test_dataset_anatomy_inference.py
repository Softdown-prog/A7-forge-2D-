from copy import deepcopy
import json
import os
from pathlib import Path

import pytest

from visitor_forge_2d import dataset_anatomy_inference as anatomy
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import dataset_inference as inference
from test_dataset_character_rig import fixture

REPORT="a"*64
WEIGHTS="b"*64


def meta():
    return {"schema":anatomy.MODEL,"evaluation":anatomy.PROTOCOL,"hidden":[128,128],
            "weights_sha256":WEIGHTS,"train_families":["balanced","slender","sturdy"],
            "validation_families":["compact"],"source_sha256":{"train":"c"*64,"validation":"d"*64},
            "test_evaluated":False,"raster_evaluated":False,"art_approved":False,"promotion_approved":False}


def test_provenance_and_frozen_split():
    model=anatomy.provenance(meta(),REPORT,WEIGHTS)
    assert model["trainFamilies"]==["balanced","slender","sturdy"]
    bad=meta()
    bad["train_families"].append("long_limbed")
    with pytest.raises(ValueError,match="separation"):
        anatomy.provenance(bad,REPORT,WEIGHTS)
    bad=meta()
    bad["test_evaluated"]=True
    with pytest.raises(ValueError,match="experimental"):
        anatomy.provenance(bad,REPORT,WEIGHTS)


def test_snapshot_protocol(tmp_path):
    weights=b"synthetic snapshot, not model"
    wh=bridge.digest(weights)
    report=meta()
    report["weights_sha256"]=wh
    raw=json.dumps(report).encode()
    rh=bridge.digest(raw)
    (tmp_path/"report.json").write_bytes(raw)
    (tmp_path/"weights.npz").write_bytes(weights)
    assert inference.model_snapshot(tmp_path,rh,wh,schema=anatomy.MODEL,
                                   evaluation=anatomy.PROTOCOL)["weights.npz"]==weights
    with pytest.raises(ValueError,match="report"):
        inference.model_snapshot(tmp_path,rh,wh,schema=anatomy.MODEL)


def test_handoff_preserves_prediction_and_rig():
    rig,response=fixture()
    attrs=rig["condition"]
    model=anatomy.provenance(meta(),REPORT,WEIGHTS)
    pred={"status":"predicted","reason":None,"values":[[0.]*8 for _ in range(16)],"rig":rig}
    report,assets=anatomy.handoff(attrs,model,False,lambda _:pred,lambda *_:response)
    assert report["status"]=="rig_only"
    assert report["familyDomain"]=="training_family"
    assert report["outputFields"]==128 and report["activeFields"]==126
    assert assets["inference.json"]==pred
    assert assets["rig.json"]==rig and "rig-preview.png" in assets
    assert not report["testEvaluated"] and not report["runtimePromotion"]
    bad=deepcopy(pred)
    bad["values"][0][2]=.2
    with pytest.raises(ValueError,match="vector"):
        anatomy.handoff(attrs,model,False,lambda _:bad,lambda *_:response)


def test_unseen_family_requires_explicit_opt_in_and_rejection_is_preserved():
    rig,_=fixture()
    attrs=dict(rig["condition"],category="compact")
    model=anatomy.provenance(meta(),REPORT,WEIGHTS)
    fail=lambda *_:pytest.fail("must not call backend")
    report,assets=anatomy.handoff(attrs,model,False,fail,fail)
    assert report["reason"]=="family_not_seen_in_training" and assets=={}
    pred={"status":"rejected","reason":"invalid rig vector","values":None,"rig":None}
    report,assets=anatomy.handoff(attrs,model,True,lambda _:pred,fail)
    assert report["status"]=="rejected" and report["familyDomain"]=="held_out_validation_family"
    assert report["reason"]==pred["reason"] and set(assets)=={"inference.json"}


def test_optional_actual_backend_with_synthetic_weights(tmp_path):
    checkout=os.environ.get("A7_ANATOMY_CHECKOUT")
    if not checkout:
        pytest.skip("Set A7_ANATOMY_CHECKOUT to pinned Dataset Forge V0.6.2")
    np=pytest.importorskip("numpy")
    # The upstream contract is read from the trusted checkout, not a corpus.
    import subprocess
    import sys
    root=bridge.checked_checkout(Path(checkout),anatomy.REVISION)
    cmd="import sys,json; sys.path.insert(0,sys.argv[1]); from a7_dataset.anatomy_vector import contract; print(json.dumps(contract()))"
    contract=json.loads(subprocess.check_output([sys.executable,"-I","-B","-c",cmd,str(root)]))
    tensors={"0.weight":np.zeros((128,5),np.float32),"0.bias":np.zeros(128,np.float32),
             "2.weight":np.zeros((128,128),np.float32),"2.bias":np.zeros(128,np.float32),
             "4.weight":np.zeros((128,128),np.float32),"4.bias":np.zeros(128,np.float32)}
    np.savez(tmp_path/"weights.npz",**tensors)
    wh=bridge.digest((tmp_path/"weights.npz").read_bytes())
    report=meta()
    report.update(weights_sha256=wh,vector_contract=contract)
    raw=json.dumps(report).encode()
    (tmp_path/"report.json").write_bytes(raw)
    rh=bridge.digest(raw)
    rig,_=fixture()
    snapshots=inference.model_snapshot(tmp_path,rh,wh,schema=anatomy.MODEL,evaluation=anatomy.PROTOCOL)
    result=anatomy.infer_backend(root,rig["condition"],snapshots,anatomy.provenance(report,rh,wh))
    assert result["status"]=="predicted"
    assert result["values"]==[[0.]*8 for _ in range(16)]
    assert len(result["rig"]["bones"])==16
