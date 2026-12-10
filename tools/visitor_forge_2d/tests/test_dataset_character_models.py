from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import base64

import pytest

from visitor_forge_2d import dataset_character_models as models
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_bridge as bridge
from test_dataset_character_rig import fixture
from test_dataset_character_appearance import style

IDS={"anatomy":{"reportSha256":"a"*64,"weightsSha256":"b"*64},
     "appearance":{"reportSha256":"c"*64,"weightsSha256":"d"*64}}


def prediction(kind,attrs,rig,allow=False):
    identity=IDS[kind]
    pred={"schema":"A7_ANATOMY_INFERENCE_V1" if kind=="anatomy" else "A7_APPEARANCE_INFERENCE_V1",
        "input":attrs,"status":"predicted","reason":None,"family_domain":"training_family",
        "extrapolation_allowed":allow,"model":{"schema":models.anatomy.MODEL if kind=="anatomy" else models.APPEARANCE_MODEL,
        "report_sha256":identity["reportSha256"],"weights_sha256":identity["weightsSha256"],
        "evaluation":models.PROTOCOL,"source_sha256":{"train":"e"*64,"validation":"f"*64}},
        "test_evaluated":False,"raster_evaluated":False,"training_eligible":False,"art_approved":False,"promotion_approved":False}
    if kind=="anatomy":
        pred.update(values=[[0.]*8 for _ in range(16)],rig=rig)
    else:
        pred.update(values=[0.]*30,categories=[0,0,0,0],rig_sha256=outfit.sha(rig),
                    outfit={"schema":outfit.OUTFIT,"wardrobe":{r:{"color":[127.5]*3,"specular":.5,
                        "material":{"version":1,"name":"fabric","phase":3.141592653589793,
                                    "frequency":7.,"strength":.185}} for r in models.ROLES},"equipment":[]})
    return pred


def test_chain_preserves_rejected_raster_and_both_predictions():
    rig,response=fixture()
    attrs=rig["condition"]
    response["reason"]="invalid joint"
    report,assets=models.run(attrs,"mage",style(),IDS,False,
        lambda a,b:prediction("anatomy",a,rig,b),
        lambda a,r,b:prediction("appearance",a,r,b),
        lambda *_:response,lambda *_:pytest.fail("no equipment render"))
    assert report["status"]=="rejected_pose" and "candidate.png" not in assets
    assert report["rigSha256"]==outfit.sha(rig)
    assert "appearance-inference.json" in assets and "anatomy-inference.json" in assets
    assert not report["runtimePromotion"]


def test_appearance_rejection_and_identity():
    rig,_=fixture()
    attrs=rig["condition"]
    def reject(a,r,b):
        p=prediction("appearance",a,r,b)
        p.update(status="rejected",reason="unsupported",outfit=None)
        return p
    fail=lambda *_:pytest.fail("must not render rejected prediction")
    report,assets=models.run(attrs,"guard",style(),IDS,False,lambda a,b:prediction("anatomy",a,rig,b),
                              reject,fail,fail)
    assert report["reason"]=="appearance:unsupported" and "candidate.png" not in assets
    p=prediction("appearance",{**attrs,"style":"guard"},rig)
    p["rig_sha256"]="0"*64
    with pytest.raises(ValueError,match="rig identity"):
        models.validate_prediction(p,p["input"],models.APPEARANCE_MODEL,"c"*64,"d"*64,False,rig)


def test_actual_cross_repository_raster_parity():
    current=os.getenv("A7_CHARACTER_MODEL_CHECKOUT")
    renderer=os.getenv("A7_CHARACTER_RENDER_CHECKOUT")
    if not current or not renderer:
        pytest.skip("Set both pinned checkouts for actual raster parity")
    root=bridge.checked_checkout(Path(current),models.REVISION)
    worker=r"""
import sys,json,base64
from io import BytesIO
sys.path.insert(0,sys.argv[1])
from PIL import Image
from a7_dataset.character_appearance import make_sample,render_sample
results=[]
for style in ("traveler","guard","mage"):
    body,rig,base,outfit=make_sample("balanced",style,729,96)
    rgba,*_=render_sample(body,rig,base,outfit)
    stream=BytesIO()
    Image.fromarray(rgba).save(stream,format="PNG")
    results.append({"rig":rig,"base":base,"outfit":outfit,"png":base64.b64encode(stream.getvalue()).decode()})
print(json.dumps(results,allow_nan=False))
"""
    cases=json.loads(subprocess.check_output([sys.executable,"-I","-B","-c",worker,str(root)],cwd=root))
    for case in cases:
        rig=case["rig"]
        report,assets=outfit.run(rig,outfit.sha(rig),{},case["base"],case["outfit"],
            lambda r,d,s:character.backend(renderer,r,d,s),
            lambda r,i:outfit.equipment_backend(renderer,r,i))
        assert report["status"]=="review_required",report
        assert bridge.rgba(assets["candidate.png"],96).tobytes()==bridge.rgba(
            base64.b64decode(case["png"]),96).tobytes()
