from copy import deepcopy
from io import BytesIO
import math

from PIL import Image,ImageDraw
import pytest

from visitor_forge_2d import dataset_character_animation as anim
from visitor_forge_2d import dataset_character_views as views
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_views import job as view_job,picture,receipt


def job():
    source=view_job()
    track=[{"frame":0,"rotations":{}},
           {"frame":2,"rotations":{"right_upper_arm":.4}},
           {"frame":4,"rotations":{}}]
    return {"contract":anim.JOB,"clipId":"walk-pilot","viewsJob":source,
            "viewsJobSha256":sem.digest(source),"frameCount":4,"frameDurationMs":120,
            "loop":True,"maxJointStepPx":10.,"tracks":{d:deepcopy(track) for d in views.DIRECTIONS}}


def frames(v):
    result={}
    for bone in v["rig"]["bones"]:
        role,parent=bone["id"],bone["parent"]
        a=bone["rotation"]+v["pose"]["rotations"].get(role,0.)
        if parent:
            prev=result[parent]
            a+=prev["angle"]
            pivot=[x+y for x,y in zip(prev["pivot"],outfit.rotate(bone["joint_offset"],prev["angle"]))]
        else:
            pivot=bone["joint_offset"][:]
        a=(a+math.pi)%(2*math.pi)-math.pi
        result[role]={"pivot":pivot,"angle":a,
                      "center":[x+y for x,y in zip(pivot,outfit.rotate(bone["center_offset"],a))],
                      "radii":bone["radii"][:],"depth":bone["depth"]}
    return result


def runner(v):
    i=v["appearance"]["parts"]["head"]["color"][0]-100
    delta=v["pose"]["rotations"]["right_upper_arm"]
    im=picture(i)
    ImageDraw.Draw(im).rectangle((20,34,21+round(delta*10),36),fill=(220,110,40,255))
    report,assets=receipt(v,im)
    assets.update({"pose-frames.json":frames(v),"pose.json":deepcopy(v["pose"]),"rig.json":deepcopy(v["rig"])})
    return report,assets


def test_sampling_and_sheet_are_deterministic():
    j=job()
    planned=anim.prepare(j,sem.digest(j))
    assert [f["views"]["south"]["pose"]["rotations"]["right_upper_arm"] for f,_ in planned]==pytest.approx([0,.2,.4,.2])
    report,assets=anim.run(j,sem.digest(j),runner)
    assert report["status"]=="review_required"
    assert report["validFrames"]==4 and report["durationMs"]==480
    assert all(t["passed"] for t in report["transitions"])
    assert sum(t["seam"] for t in report["transitions"])==4
    assert all(n==3 for n in report["distinctFrames"].values())
    assert not report["footContactSolved"] and not report["runtimePromotion"]
    with Image.open(BytesIO(assets["spritesheet.png"])) as sheet:
        assert sheet.size==(256,256)
        for y,d in enumerate(views.DIRECTIONS):
            for x in range(4):
                with Image.open(BytesIO(assets[f"frame-{x:02d}/{d}/view.png"])) as frame:
                    assert sheet.crop((x*64,y*64,(x+1)*64,(y+1)*64)).tobytes()==frame.tobytes()


def test_loop_and_job_validation_before_render():
    j=job()
    j["tracks"]["south"][-1]["rotations"]={"right_upper_arm":.1}
    with pytest.raises(ValueError,match="closure"):
        anim.run(j,sem.digest(j),lambda _:pytest.fail("invalid loop"))
    j=job()
    with pytest.raises(ValueError,match="frozen"):
        anim.prepare(j,"0"*64)
    j["tracks"]["south"][1]["rotations"]={"unknown":.1}
    with pytest.raises(ValueError,match="rotations"):
        anim.prepare(j,sem.digest(j))


def test_nonloop_includes_final_pose():
    j=job()
    j["loop"]=False
    for track in j["tracks"].values():
        track[-1]={"frame":3,"rotations":{"right_upper_arm":.6}}
    planned=anim.prepare(j,sem.digest(j))
    assert planned[-1][0]["views"]["west"]["pose"]["rotations"]["right_upper_arm"]==pytest.approx(.6)


def test_temporal_limit_blocks_export_and_preserves_frames():
    j=job()
    j["maxJointStepPx"]=.1
    report,assets=anim.run(j,sem.digest(j),runner)
    assert report["validFrames"]==4
    assert any(not t["passed"] for t in report["transitions"])
    assert report["status"]=="blocked" and "spritesheet.png" not in assets
    assert "frame-00/south/view.png" in assets


def test_rejected_or_forged_pose_blocks_full_sheet():
    j=job()
    def broken(v):
        r,a=runner(v)
        if v["pose"]["rotations"]["right_upper_arm"]>.3:
            a["pose-frames.json"]["right_hand"]["center"][0]+=.1
        return r,a
    report,assets=anim.run(j,sem.digest(j),broken)
    assert report["validFrames"]==3 and report["frames"][2]["status"]=="error"
    assert report["status"]=="blocked" and "spritesheet.png" not in assets


def test_static_output_cannot_pass_as_motion():
    j=job()
    def static(v):
        r,a=runner(v)
        original,_=receipt(v,picture(v["appearance"]["parts"]["head"]["color"][0]-100))
        _,png=receipt(v,picture(v["appearance"]["parts"]["head"]["color"][0]-100))
        a.update(png)
        return original,a
    report,assets=anim.run(j,sem.digest(j),static)
    assert report["validFrames"]==4 and all(n==1 for n in report["distinctFrames"].values())
    assert report["status"]=="blocked" and "spritesheet.png" not in assets
