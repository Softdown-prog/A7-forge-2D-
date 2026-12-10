"""V5.3: procedural 2D skeletal clips over four explicitly authored views."""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess

from PIL import Image

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_character_views as views
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_ANIMATION_JOB_V1"
RESULT="A7_CHARACTER_ANIMATION_V1"


def rotations(base,overrides):
    if (not isinstance(overrides,dict) or any(k not in character.PARENTS or
            not character.number(v,-math.pi,math.pi) for k,v in overrides.items())):
        raise ValueError("Invalid keyframe rotations")
    return {role:overrides.get(role,base.get(role,0.)) for role in character.PARENTS}


def sample(track,index,baseline):
    """Linear interpolation of local angular deltas; no wrap or pose guessing."""
    for a,b in zip(track,track[1:]):
        if a["frame"]<=index<=b["frame"]:
            before=rotations(baseline,a["rotations"])
            after=rotations(baseline,b["rotations"])
            t=(index-a["frame"])/(b["frame"]-a["frame"])
            return {role:before[role]+(after[role]-before[role])*t for role in character.PARENTS}
    raise ValueError("Frame outside authored track")


def prepare(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","clipId","viewsJob","viewsJobSha256",
            "frameCount","frameDurationMs","loop","maxJointStepPx","tracks"}
            or job["contract"]!=JOB or sem.digest(job)!=expected
            or not isinstance(job["clipId"],str) or not views.ID.fullmatch(job["clipId"])):
        raise ValueError("Exact frozen animation job required")
    source=job["viewsJob"]
    views.preflight(source,job["viewsJobSha256"])
    n=job["frameCount"]
    if (type(n) is not int or not 2<=n<=16
            or type(job["frameDurationMs"]) is not int or not 20<=job["frameDurationMs"]<=2000
            or type(job["loop"]) is not bool
            or not character.number(job["maxJointStepPx"],.1,source["canvas"])):
        raise ValueError("Invalid clip timing or temporal gate")
    tracks=job["tracks"]
    if not isinstance(tracks,dict) or set(tracks)!=set(views.DIRECTIONS):
        raise ValueError("Explicit track required for each direction")
    end=n if job["loop"] else n-1
    for direction in views.DIRECTIONS:
        base=source["views"][direction]["pose"]["rotations"]
        track=tracks[direction]
        if not isinstance(track,list) or not 2<=len(track)<=end+1:
            raise ValueError("Invalid keyframe count")
        previous=-1
        for key in track:
            if (not isinstance(key,dict) or set(key)!={"frame","rotations"}
                    or type(key["frame"]) is not int or not previous<key["frame"]<=end):
                raise ValueError("Keyframe indices must strictly increase")
            rotations(base,key["rotations"])
            previous=key["frame"]
        if track[0]["frame"]!=0 or previous!=end:
            raise ValueError("Missing first or final keyframe")
        if job["loop"] and rotations(base,track[0]["rotations"])!=rotations(base,track[-1]["rotations"]):
            raise ValueError("Loop closure must be explicit and exact")
    frames=[]
    for i in range(n):
        frame=deepcopy(source)
        for direction in views.DIRECTIONS:
            v=frame["views"][direction]
            v["pose"]["rotations"]=sample(tracks[direction],i,v["pose"]["rotations"])
        digest=sem.digest(frame)
        views.preflight(frame,digest)
        frames.append((frame,digest))
    return frames


def verified_pose(view,outputs,direction):
    prefix=direction+"/"
    frames=outputs[prefix+"pose-frames.json"]
    if outputs[prefix+"pose.json"]!=view["pose"]:
        raise ValueError("Rendered pose does not match sampled keyframe")
    if outfit.sha(outputs[prefix+"rig.json"])!=view["rigSha256"]:
        raise ValueError("Animation rig changed")
    character.validate_frames(view["rig"],frames,frames)
    # Verify every pivot, center and angle against local forward kinematics.
    # Reuse the existing local rotation helper; no alternative rig solver.
    expected={}
    for bone in view["rig"]["bones"]:
        role,parent=bone["id"],bone["parent"]
        angle=bone["rotation"]+view["pose"]["rotations"].get(role,0.)
        if parent:
            prev=expected[parent]
            angle+=prev["angle"]
            pivot=[a+b for a,b in zip(prev["pivot"],outfit.rotate(bone["joint_offset"],prev["angle"]),strict=True)]
        else:
            pivot=bone["joint_offset"]
        angle=(angle+math.pi)%(2*math.pi)-math.pi
        center=[a+b for a,b in zip(pivot,outfit.rotate(bone["center_offset"],angle),strict=True)]
        expected[role]={"pivot":pivot,"center":center,"angle":angle}
        actual=frames[role]
        delta=(actual["angle"]-angle+math.pi)%(2*math.pi)-math.pi
        if (math.dist(actual["pivot"],pivot)>1e-9 or math.dist(actual["center"],center)>1e-9
                or abs(delta)>1e-9):
            raise ValueError("Rendered frames disagree with authored local rotations")
    return frames


def temporal(a,b,size):
    # Screen-space pivot motion, not foot contact or physical locomotion.
    steps={role:math.dist(a[role]["pivot"],b[role]["pivot"])*size/2 for role in character.PARENTS}
    role=max(steps,key=steps.get)
    return {"maxJointStepPx":steps[role],"joint":role}


def run(job,expected,runner):
    planned=prepare(job,expected)
    size=job["viewsJob"]["canvas"]
    rows=[]
    images={}
    poses={}
    assets={"animation-job.json":deepcopy(job)}
    for index,(frame,digest) in enumerate(planned):
        prefix=f"frame-{index:02d}/"
        row={"index":index,"timeMs":index*job["frameDurationMs"],"viewsJobSha256":digest,
             "viewsResultSha256":None,"status":"error","reason":None}
        rows.append(row)
        try:
            report,outputs=views.run(frame,digest,runner)
            row["viewsResultSha256"]=report["resultSha256"]
            assets[prefix+"views.json"]=report
            assets[prefix+"job.json"]=frame
            # Preserve per-direction receipts and diagnostics, not redundant
            # per-frame sheets. No failed frame can become an exported cell.
            for name,value in outputs.items():
                if name in ("job.json","spritesheet.png"):
                    continue
                path=Path(name)
                if (path.is_absolute() or len(path.parts)!=2
                        or path.parts[0] not in views.DIRECTIONS
                        or path.parts[1] in ("",".","..")):
                    raise ValueError("Unexpected animation artifact path")
                assets[prefix+name]=value
            if report["status"]!="review_required":
                row.update(status="blocked",reason="directional_frame_rejected")
                continue
            frame_images={}
            frame_poses={}
            for direction in views.DIRECTIONS:
                raw=outputs[direction+"/view.png"]
                image=bridge.rgba(raw,size)
                if bridge.digest(image.tobytes())!=report["views"][direction]["rgbaSha256"]:
                    raise ValueError("Frame raster identity mismatch")
                frame_images[direction]=image
                frame_poses[direction]=verified_pose(frame["views"][direction],outputs,direction)
            images[index]=frame_images
            poses[index]=frame_poses
            row.update(status="review_required",reason=None)
        except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
            row.update(status="error",reason=type(exc).__name__)
    transitions=[]
    pairs=[(i,i+1) for i in range(len(planned)-1)]
    if job["loop"]:
        pairs.append((len(planned)-1,0))
    for direction in views.DIRECTIONS:
        for i,j in pairs:
            row={"direction":direction,"from":i,"to":j,"seam":j==0,
                 "maxJointStepPx":None,"joint":None,"passed":False}
            if i in poses and j in poses:
                row.update(temporal(poses[i][direction],poses[j][direction],size))
                row["passed"]=row["maxJointStepPx"]<=job["maxJointStepPx"]
            transitions.append(row)
    motion={d:len({bridge.digest(img[d].tobytes()) for img in images.values()}) for d in views.DIRECTIONS}
    complete=(len(images)==len(planned) and all(t["passed"] for t in transitions)
              and all(n>=2 for n in motion.values()))
    report={"contract":RESULT,"jobSha256":expected,"clipId":job["clipId"],
            "characterId":job["viewsJob"]["characterId"],"canvas":size,
            "anchor":deepcopy(job["viewsJob"]["anchor"]),"directionOrder":list(views.DIRECTIONS),
            "frameCount":len(planned),"frameDurationMs":job["frameDurationMs"],
            "loop":job["loop"],"durationMs":len(planned)*job["frameDurationMs"],
            "frames":rows,"validFrames":len(images),"transitions":transitions,"distinctFrames":motion,
            "status":"review_required" if complete else "blocked","sheetSha256":None,"sheetLayout":None,
            "interpolation":"linear_local_joint_rotations","footContactSolved":False,
            "neuralAnimation":False,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    if complete:
        sheet=Image.new("RGBA",(size*len(planned),size*4))
        layout=[]
        for row,direction in enumerate(views.DIRECTIONS):
            for index in range(len(planned)):
                sheet.paste(images[index][direction],(index*size,row*size))
                layout.append({"direction":direction,"index":index,
                    "frame":[index*size,row*size,size,size],"anchor":deepcopy(report["anchor"]),
                    "durationMs":job["frameDurationMs"]})
        raw=outfit.encode(sheet)
        assets["spritesheet.png"]=raw
        report.update(sheetSha256=bridge.digest(raw),sheetLayout=layout)
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--job-sha",required=True)
    args=parser.parse_args()
    try:
        job=bridge.strict_json(native.read(args.job,bridge.MAX_JSON))
        def runner(v):
            return outfit.run(v["rig"],v["rigSha256"],v["pose"]["rotations"],v["appearance"],v["outfit"],
                lambda r,d,s:character.backend(args.dataset_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(args.dataset_checkout,r,i))
        report,assets=run(job,args.job_sha,runner)
        args.output.mkdir(parents=True,exist_ok=False)
        assets["animation.json"]=report
        for name,value in assets.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"validFrames":report["validFrames"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Character animation failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
