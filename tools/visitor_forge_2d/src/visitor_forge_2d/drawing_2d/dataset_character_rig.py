"""V4.5: explicit frontal anatomy rig and pose handoff, not neural inference."""
import argparse
import base64
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

from . import dataset_bridge as bridge
from . import dataset_inference as inference
from . import dataset_planner as planner
from . import native_visual_review as native
from . import semantic_knowledge as sem

RIG="A7_ANATOMY_RIG_V1"
STYLE="A7_ANATOMY_APPEARANCE_V1"
POSE="A7_ANATOMY_POSE_V1"
RESULT="A7_CHARACTER_RIG_HANDOFF_V1"
REVISION=bridge.ANATOMY_UPSTREAM_SHA
VERSION=bridge.ANATOMY_UPSTREAM_VERSION
PARENTS={"torso":None,"pelvis":"torso","neck":"torso","head":"neck"}
for side in ("left","right"):
    PARENTS.update({side+"_upper_arm":"torso",side+"_forearm":side+"_upper_arm",
                    side+"_hand":side+"_forearm",side+"_thigh":"pelvis",
                    side+"_shin":side+"_thigh",side+"_foot":side+"_shin"})
FAMILIES={"balanced","slender","sturdy","compact","long_limbed"}

# Use the exact upstream FK, height fields, contact rule and anatomy renderer.
# Appearance is explicit data, never extracted from a training/target image.
WORKER=r"""
import base64
from io import BytesIO
import json
import sys
sys.path.insert(0,sys.argv[1])
from PIL import Image
from a7_dataset import __version__
from a7_dataset.anatomy import SCHEMA, PARENTS, assemble, _contact
from a7_dataset.anatomy_rig import forward_kinematics
from a7_dataset.render import fields
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
job=json.load(sys.stdin)
rig=job["rig"]
rest=forward_kinematics(rig)
pose=forward_kinematics(rig,job["deltas"])
result={"rest":rest,"pose":pose,"recipe":None,"png":None,"reason":None}
style=job["appearance"]
if style is not None:
    size=rig["condition"]["canvas"]
    light=style["light"]
    recipe={"schema":SCHEMA,"family":rig["condition"]["category"],
            "size":size,"view":"front","light":light,"parts":[],"joints":[]}
    try:
        masks={}
        for role,parent in PARENTS.items():
            frame=pose[role]
            appearance=style["parts"][role]
            p={**appearance,"size":size,"light":light,"center":frame["center"],
               "rx":frame["radii"][0],"ry":frame["radii"][1],
               "depth":frame["depth"],"angle":frame["angle"]}
            anchor=frame["pivot"] if parent else None
            recipe["parts"].append({"id":role,"parent":parent,"anchor":anchor,"primitive":p})
            masks[role]=fields(p)[1]
            if parent:
                recipe["joints"].append({"parent":parent,"child":role,
                    "pixel":_contact(anchor,masks[parent],masks[role])})
        _,_,_,_,rgba=assemble(recipe,shaded=True)
        output=BytesIO()
        Image.fromarray(rgba).save(output,format="PNG",compress_level=6)
        result.update(recipe=recipe,png=base64.b64encode(output.getvalue()).decode("ascii"))
    except ValueError as exc:
        result["reason"]=str(exc)
print(json.dumps(result,allow_nan=False))
"""


def number(v,lo,hi):
    return type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi


def vector(v,n,lo,hi):
    return isinstance(v,list) and len(v)==n and all(number(x,lo,hi) for x in v)


def validate(rig,deltas,appearance):
    if (not isinstance(rig,dict) or set(rig)!={"schema","condition","bones"} or rig["schema"]!=RIG):
        raise ValueError("Expected anatomy rig")
    attrs=rig["condition"]
    if (not isinstance(attrs,dict) or set(attrs)!={"kind","category","canvas","view"}
            or attrs["kind"]!="anatomy" or attrs["category"] not in FAMILIES
            or attrs["view"]!="front" or type(attrs["canvas"]) is not int
            or not 64<=attrs["canvas"]<=256):
        raise ValueError("Expected frontal anatomy condition")
    bones=rig["bones"]
    if not isinstance(bones,list) or len(bones)!=len(PARENTS):
        raise ValueError("Expected 16 rig bones")
    for bone,(role,parent) in zip(bones,PARENTS.items(),strict=True):
        if (not isinstance(bone,dict) or set(bone)!={"id","parent","joint_offset","center_offset",
                "rotation","radii","depth"} or bone["id"]!=role or bone["parent"]!=parent
                or not vector(bone["joint_offset"],2,-2,2)
                or not vector(bone["center_offset"],2,-2,2)
                or not vector(bone["radii"],2,.025,.85)
                or not number(bone["depth"],.025,.85) or not number(bone["rotation"],-math.pi,math.pi)
                or (parent is None and bone["center_offset"]!=[0.,0.])):
            raise ValueError("Invalid anatomy bone")
    if not isinstance(deltas,dict) or any(k not in PARENTS or not number(v,-math.pi,math.pi)
                                         for k,v in deltas.items()):
        raise ValueError("Invalid local joint rotations")
    if appearance is not None:
        if (not isinstance(appearance,dict) or set(appearance)!={"schema","light","parts"}
                or appearance["schema"]!=STYLE or not vector(appearance["light"],3,-1,1)
                or appearance["light"][2]<=0 or abs(sum(v*v for v in appearance["light"])-1)>1e-6
                or not isinstance(appearance["parts"],dict) or set(appearance["parts"])!=set(PARENTS)):
            raise ValueError("Explicit appearance for every bone required")
        required={"formula","color","ambient","specular"}
        for part in appearance["parts"].values():
            if (not isinstance(part,dict) or set(part) not in (required,required|{"material"})
                    or part["formula"] not in ("ellipsoid","capsule")
                    or not vector(part["color"],3,0,255)
                    or not number(part["ambient"],0,1) or not number(part["specular"],0,1)):
                raise ValueError("Invalid explicit part appearance")
            # Material parameters are validated by upstream assemble, not inferred.
    return attrs["canvas"]


def backend(checkout,rig,deltas,appearance):
    root=bridge.checked_checkout(checkout,REVISION)
    payload={"rig":rig,"deltas":deltas,"appearance":appearance}
    done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),VERSION],
        input=bridge.canonical(payload),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,REVISION)
    if len(done.stdout)>bridge.MAX_JSON+2*bridge.MAX_PNG:
        raise ValueError("Anatomy response exceeds format budget")
    return bridge.strict_json(done.stdout)


def validate_frames(rig,rest,pose):
    if not isinstance(rest,dict) or not isinstance(pose,dict) or set(rest)!=set(PARENTS) or set(pose)!=set(PARENTS):
        raise ValueError("Missing rig frames")
    max_error=0.
    for bone in rig["bones"]:
        role,parent=bone["id"],bone["parent"]
        for frames in (rest,pose):
            f=frames[role]
            if (not isinstance(f,dict) or set(f)!={"pivot","center","angle","radii","depth"}
                    or not vector(f["pivot"],2,-40,40) or not vector(f["center"],2,-40,40)
                    or not number(f["angle"],-math.pi,math.pi)
                    or f["radii"]!=bone["radii"] or f["depth"]!=bone["depth"]):
                raise ValueError("Invalid transformed frame")
            center_distance=math.dist(f["center"],f["pivot"])
            max_error=max(max_error,abs(center_distance-math.hypot(*bone["center_offset"])))
            if parent:
                distance=math.dist(f["pivot"],frames[parent]["pivot"])
                max_error=max(max_error,abs(distance-math.hypot(*bone["joint_offset"])))
    if max_error>1e-9:
        raise ValueError("Local bone length changed")
    return max_error


def skeleton(frames,size):
    # Diagnostic only: a front-view rig diagram, not a character sprite.
    image=Image.new("RGBA",(size,size))
    draw=ImageDraw.Draw(image)
    def xy(p):
        return tuple((v+1)*size/2-.5 for v in p)
    for role,parent in PARENTS.items():
        if parent:
            draw.line([xy(frames[parent]["pivot"]),xy(frames[role]["pivot"])],
                      fill=(80,190,220,255),width=max(1,size//96))
    for f in frames.values():
        x,y=xy(f["pivot"])
        r=max(1,size//80)
        draw.ellipse((x-r,y-r,x+r,y+r),fill=(255,205,90,255))
    raw=BytesIO()
    image.save(raw,format="PNG")
    return raw.getvalue()


def run(rig,rig_sha,deltas,appearance,render):
    inference.check_sha(rig_sha)
    if bridge.digest(bridge.canonical(rig))!=rig_sha:
        raise ValueError("Exact rig identity required")
    size=validate(rig,deltas,appearance)
    data=render(deepcopy(rig),deepcopy(deltas),deepcopy(appearance))
    if not isinstance(data,dict) or set(data)!={"rest","pose","recipe","png","reason"}:
        raise ValueError("Invalid anatomy backend response")
    error=validate_frames(rig,data["rest"],data["pose"])
    outside=[role for role,f in data["pose"].items()
             if any(abs(v)>=1 for v in f["pivot"]+f["center"])]
    assets={"rig.json":deepcopy(rig),"pose.json":{"schema":POSE,"rotations":deepcopy(deltas)},
            "rest-frames.json":data["rest"],"pose-frames.json":data["pose"],
            "rig-preview.png":skeleton(data["pose"],size)}
    report={"contract":RESULT,"rigSha256":rig_sha,
            "poseSha256":bridge.digest(bridge.canonical(deltas)),
            "appearanceSha256":bridge.digest(bridge.canonical(appearance)) if appearance is not None else None,
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "view":"front","boneCount":len(PARENTS),"maxLengthErrorNormalized":error,
            "outsideCanvasFrames":outside,"status":"rig_only","reason":None,
            "validatedContacts":None,"candidatePngSha256":None,"recipeSha256":None,
            "neuralInference":False,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    if appearance is not None:
        assets["appearance.json"]=deepcopy(appearance)
        if data["recipe"] is None and data["png"] is None and isinstance(data["reason"],str):
            report.update(status="rejected_pose",reason=data["reason"])
        else:
            recipe=data["recipe"]
            if (not isinstance(recipe,dict) or recipe.get("schema")!="A7_ANATOMY_RECIPE_V1"
                    or recipe.get("family")!=rig["condition"]["category"] or recipe.get("size")!=size
                    or recipe.get("view")!="front" or recipe.get("light")!=appearance["light"]
                    or data["reason"] is not None or outside
                    or len(recipe["parts"])!=len(PARENTS) or len(recipe["joints"])!=len(PARENTS)-1):
                raise ValueError("Invalid anatomy candidate")
            for part,(role,parent) in zip(recipe["parts"],PARENTS.items(),strict=True):
                frame=data["pose"][role]
                expected={**appearance["parts"][role],"size":size,"light":appearance["light"],
                          "center":frame["center"],"rx":frame["radii"][0],"ry":frame["radii"][1],
                          "depth":frame["depth"],"angle":frame["angle"]}
                if (part["id"]!=role or part["parent"]!=parent
                        or part["anchor"]!=(frame["pivot"] if parent else None)
                        or bridge.canonical(part["primitive"])!=bridge.canonical(expected)):
                    raise ValueError("Anatomy candidate changed explicit geometry or appearance")
            raw=base64.b64decode(data["png"],validate=True)
            bridge.rgba(raw,size)
            assets.update({"candidate.png":raw,"anatomy-recipe.json":recipe})
            report.update(status="review_required",validatedContacts=len(recipe["joints"]),
                          candidatePngSha256=bridge.digest(raw),recipeSha256=bridge.digest(bridge.canonical(recipe)))
    elif any(data[k] is not None for k in ("recipe","png","reason")):
        raise ValueError("Unexpected rendering without appearance")
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("rig","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--rig-sha",required=True)
    parser.add_argument("--pose",type=Path)
    parser.add_argument("--appearance",type=Path)
    args=parser.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        pose=read(args.pose) if args.pose else {"schema":POSE,"rotations":{}}
        if not isinstance(pose,dict) or set(pose)!={"schema","rotations"} or pose["schema"]!=POSE:
            raise ValueError("Invalid pose contract")
        report,assets=run(read(args.rig),args.rig_sha,pose["rotations"],
                          read(args.appearance) if args.appearance else None,
                          lambda rig,deltas,style:backend(args.dataset_checkout,rig,deltas,style))
        assets["handoff.json"]=report
        planner.save(args.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 3 if report["status"]=="rejected_pose" else 0
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Character rig handoff failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
