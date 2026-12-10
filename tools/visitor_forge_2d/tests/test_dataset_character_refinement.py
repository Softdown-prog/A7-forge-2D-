from copy import deepcopy

from PIL import Image
import pytest

from visitor_forge_2d import dataset_character_refinement as refine
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_rig import fixture
from test_dataset_character_appearance import style


def job():
    rig,_=fixture()
    return {"contract":refine.JOB,"rig":rig,"rigSha256":outfit.sha(rig),
            "appearance":style(),"outfit":{"schema":outfit.OUTFIT,"wardrobe":{},"equipment":[]},
            "maxTranslationPx":2,"maxRadiusGrowthPx":1,"radiusRoles":["left_hand"],"maxTrials":8}


def receipt(rig,spec,reason=None,box=(10,10,40,50)):
    raw=None
    if reason is None:
        im=Image.new("RGBA",(64,64))
        im.paste((120,80,60,255),box)
        raw=outfit.encode(im)
    r={"contract":outfit.RESULT,"rigSha256":outfit.sha(rig),"outfitSha256":outfit.sha(spec),
       "status":"review_required" if raw else "rejected_pose","reason":reason,
       "candidatePngSha256":bridge.digest(raw) if raw else None,
       "geometryPreserved":bool(raw),"equipmentChecks":[],
       "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    r["resultSha256"]=sem.digest(r)
    return r,{"candidate.png":raw} if raw else {}


def test_valid_original_preserved():
    j=job()
    calls=[]
    def runner(r,a,s):
        calls.append(r)
        return receipt(r,s)
    r,a=refine.run(j,sem.digest(j),runner)
    assert r["selectedAttempt"]==0 and not r["geometryModified"] and calls==[j["rig"]]
    assert a["candidate.png"]==a["attempt-00/review-image.png"]


def test_clip_repair_only_moves_root():
    j=job()
    def runner(r,a,s):
        return receipt(r,s,"clipped anatomy part" if r==j["rig"] else None)
    r,a=refine.run(j,sem.digest(j),runner)
    assert r["selectedAttempt"]==1 and r["geometryModified"]
    assert r["attempts"][1]["change"]=={"kind":"root_translation","deltaPx":[1,0]}
    selected=deepcopy(a["selected-rig.json"])
    selected["bones"][0]["joint_offset"]=j["rig"]["bones"][0]["joint_offset"]
    assert selected==j["rig"]
    assert "attempt-00/input-rig.json" in a and not r["runtimePromotion"]


def test_contact_repair_only_grows_authorized_radii():
    j=job()
    def runner(r,a,s):
        return receipt(r,s,"disconnected anatomy joint" if r==j["rig"] else None)
    report,assets=refine.run(j,sem.digest(j),runner)
    assert report["selectedAttempt"]==1
    selected=deepcopy(assets["selected-rig.json"])
    original=next(b for b in j["rig"]["bones"] if b["id"]=="left_hand")
    bone=next(b for b in selected["bones"] if b["id"]=="left_hand")
    assert bone["radii"]==pytest.approx([v+2/64 for v in original["radii"]])
    bone["radii"]=original["radii"]
    assert selected==j["rig"]


def test_edge_translation_must_preserve_pixels():
    j=job()
    j["maxTrials"]=1
    def runner(r,a,s):
        return receipt(r,s,box=(0,10,20,40) if r==j["rig"] else (1,10,22,40))
    report,assets=refine.run(j,sem.digest(j),runner)
    assert report["status"]=="blocked" and "candidate.png" not in assets
    assert report["attempts"][1]["reason"]=="translation_changed_visible_pixels"


def test_unsupported_failure_and_budget():
    j=job()
    r,a=refine.run(j,sem.digest(j),lambda r,a,s:receipt(r,s,"fully occluded anatomy part"))
    assert len(r["attempts"])==1 and "candidate.png" not in a
    j["maxTrials"]=0
    r,a=refine.run(j,sem.digest(j),lambda r,a,s:receipt(r,s,"clipped anatomy part"))
    assert r["reason"]=="no_authorized_repair_passed" and len(r["attempts"])==1
    with pytest.raises(ValueError,match="frozen"):
        refine.run(j,"0"*64,lambda *_:pytest.fail("invalid input"))
