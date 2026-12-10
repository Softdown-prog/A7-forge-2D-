"""V5.1: explicit wardrobe and bone-local procedural equipment, frontal only."""
import argparse
import base64
from copy import deepcopy
from io import BytesIO
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image, ImageChops

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_inference as inference
from . import dataset_planner as planner
from . import native_visual_review as native
from . import semantic_knowledge as sem

OUTFIT="A7_CHARACTER_OUTFIT_V1"
RESULT="A7_CHARACTER_OUTFIT_HANDOFF_V1"
ID=re.compile(r"[a-zA-Z0-9_-]{1,48}")
FORMULAS={"ellipsoid","capsule","bevel","cone","ring","diamond","hexagon","cross","scallop","crescent"}
STYLE_KEYS={"color","ambient","specular","material"}

WORKER=r"""
import base64
from io import BytesIO
import json
import sys
sys.path.insert(0,sys.argv[1])
from PIL import Image
from a7_dataset import __version__
from a7_dataset.anatomy import assemble
from a7_dataset.commands import validate_primitive
from a7_dataset.render import fields,render
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
job=json.load(sys.stdin)
recipe=job["recipe"]
assemble(recipe)
def encode(raw):
    return base64.b64encode(raw).decode("ascii")
masks={}
for part in recipe["parts"]:
    if part["id"] in job["bones"]:
        mask=fields(part["primitive"])[1]
        output=BytesIO()
        Image.fromarray(mask.astype("uint8")*255).save(output,format="PNG")
        masks[part["id"]]=encode(output.getvalue())
items={}
for item in job["items"]:
    try:
        pieces=[]
        for p in item["primitives"]:
            validate_primitive({k:v for k,v in p.items() if k!="center"})
            if any(abs(v)>=1 for v in p["center"]):
                raise ValueError("equipment center outside canvas")
            raw,_=render(p)
            pieces.append(encode(raw))
        items[item["id"]]={"pieces":pieces,"reason":None}
    except ValueError as exc:
        items[item["id"]]={"pieces":None,"reason":str(exc)}
print(json.dumps({"masks":masks,"items":items},allow_nan=False))
"""


def sha(value):
    return bridge.digest(bridge.canonical(value))


def style_part(p):
    if not isinstance(p,dict) or not p or not set(p)<=STYLE_KEYS:
        raise ValueError("Wardrobe can change appearance only")
    for key,value in p.items():
        if key=="color" and not character.vector(value,3,0,255):
            raise ValueError("Invalid wardrobe color")
        if key in ("ambient","specular") and not character.number(value,0,1):
            raise ValueError("Invalid wardrobe lighting")
        if key=="material" and value is not None:
            if (not isinstance(value,dict) or set(value)!={"version","name","phase","frequency","strength"}
                    or type(value["version"]) is not int or value["version"]!=1
                    or value["name"] not in ("wood","metal","stone","leather","fabric")
                    or not character.number(value["phase"],0,2*math.pi)
                    or not character.number(value["frequency"],5,9)
                    or not character.number(value["strength"],.13,.24)):
                raise ValueError("Invalid wardrobe material")


def prepare(rig,deltas,appearance,outfit):
    character.validate(rig,deltas,appearance)
    if appearance is None:
        raise ValueError("Explicit base appearance required")
    if (not isinstance(outfit,dict) or set(outfit)!={"schema","wardrobe","equipment"}
            or outfit["schema"]!=OUTFIT or not isinstance(outfit["wardrobe"],dict)
            or not set(outfit["wardrobe"])<=set(character.PARENTS)
            or not isinstance(outfit["equipment"],list) or len(outfit["equipment"])>8):
        raise ValueError("Invalid outfit contract")
    dressed=deepcopy(appearance)
    for role,patch in outfit["wardrobe"].items():
        style_part(patch)
        for key,value in patch.items():
            if key=="material" and value is None:
                dressed["parts"][role].pop(key,None)
            else:
                dressed["parts"][role][key]=deepcopy(value)
    character.validate(rig,deltas,dressed)
    seen=set()
    count=0
    for item in outfit["equipment"]:
        if (not isinstance(item,dict) or set(item)!={"id","bone","layer","contact","minVisible","pieces"}
                or not isinstance(item["id"],str) or not ID.fullmatch(item["id"])
                or item["id"] in seen or item["bone"] not in character.PARENTS
                or item["layer"] not in ("behind","front")
                or not character.vector(item["contact"],2,-1,1)
                or not character.number(item["minVisible"],.05,1)
                or not isinstance(item["pieces"],list) or not 1<=len(item["pieces"])<=8):
            raise ValueError("Invalid equipment item")
        seen.add(item["id"])
        count+=len(item["pieces"])
        for piece in item["pieces"]:
            required={"formula","center","radii","depth","angle","color","ambient","specular"}
            if (not isinstance(piece,dict) or set(piece) not in (required,required|{"material"})
                    or piece["formula"] not in FORMULAS
                    or not character.vector(piece["center"],2,-1,1)
                    or not character.vector(piece["radii"],2,.025,.85)
                    or not character.number(piece["depth"],.025,.85)
                    or not character.number(piece["angle"],-math.pi,math.pi)):
                raise ValueError("Invalid local equipment primitive")
            style_part({k:v for k,v in piece.items() if k in STYLE_KEYS})
            if "material" in piece and piece["material"] is None:
                raise ValueError("Equipment material must be complete")
    if count>32:
        raise ValueError("Equipment primitive contract exceeds 32 pieces")
    return dressed


def rotate(v,a):
    c,s=math.cos(a),math.sin(a)
    return [c*v[0]-s*v[1],s*v[0]+c*v[1]]


def project(outfit,frames,size,light):
    items=[]
    for item in outfit["equipment"]:
        frame=frames[item["bone"]]
        def point(local):
            return [a+b for a,b in zip(frame["pivot"],rotate(local,frame["angle"]),strict=True)]
        world={k:deepcopy(v) for k,v in item.items() if k!="pieces"}
        world["contact"]=point(item["contact"])
        world["primitives"]=[]
        for piece in item["pieces"]:
            p={k:deepcopy(v) for k,v in piece.items() if k not in ("center","radii","angle")}
            p.update(size=size,light=deepcopy(light),center=point(piece["center"]),
                     rx=piece["radii"][0],ry=piece["radii"][1],
                     angle=(piece["angle"]+frame["angle"]+math.pi)%(2*math.pi)-math.pi)
            world["primitives"].append(p)
        items.append(world)
    return items


def equipment_backend(checkout,recipe,items):
    root=bridge.checked_checkout(checkout,character.REVISION)
    payload={"recipe":recipe,"items":items,"bones":sorted({i["bone"] for i in items})}
    done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),character.VERSION],
        input=bridge.canonical(payload),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,character.REVISION)
    # Transport format budget, not a training resource limit.
    if len(done.stdout)>64*1024*1024:
        raise ValueError("Equipment response exceeds format budget")
    return bridge.strict_json(done.stdout)


def encode(image):
    raw=BytesIO()
    image.save(raw,format="PNG")
    return raw.getvalue()


def compose(body,items,response):
    """Raster contact, connectivity, clipping and visible-area gates."""
    size=body.width
    if body.size!=(size,size) or body.mode!="RGBA":
        raise ValueError("Expected square RGBA body")
    if (not isinstance(response,dict) or set(response)!={"masks","items"}
            or set(response["masks"])!={i["bone"] for i in items}
            or set(response["items"])!={i["id"] for i in items}):
        raise ValueError("Unexpected equipment backend response")
    masks={k:native.binary(base64.b64decode(v,validate=True),(size,size))
           for k,v in response["masks"].items()}
    layers={}
    checks=[]
    for item in items:
        r=response["items"][item["id"]]
        if not isinstance(r,dict) or set(r)!={"pieces","reason"}:
            raise ValueError("Unexpected equipment result")
        check={"id":item["id"],"bone":item["bone"],"layer":item["layer"],
               "contactPixel":None,"visibleFraction":None,"passed":False,"reason":r["reason"]}
        checks.append(check)
        if r["pieces"] is None:
            if not isinstance(r["reason"],str) or not r["reason"]:
                raise ValueError("Missing equipment rejection reason")
            continue
        if r["reason"] is not None or len(r["pieces"])!=len(item["primitives"]):
            raise ValueError("Incomplete equipment primitives")
        pieces=[bridge.rgba(base64.b64decode(raw,validate=True),size) for raw in r["pieces"]]
        alpha=[im.getchannel("A") for im in pieces]
        if any(a.getbbox()[0]==0 or a.getbbox()[1]==0 or a.getbbox()[2]==size or a.getbbox()[3]==size for a in alpha):
            check["reason"]="equipment_clipped"
            continue
        connected={0}
        while True:
            expanded=connected|{j for j in range(len(alpha)) if any(
                ImageChops.darker(alpha[j],alpha[i]).getbbox() for i in connected)}
            if expanded==connected:
                break
            connected=expanded
        if len(connected)!=len(alpha):
            check["reason"]="disconnected_equipment_pieces"
            continue
        layer=Image.new("RGBA",body.size)
        for piece in pieces:
            layer.alpha_composite(piece)
        joint=[round((v+1)*size/2-.5) for v in item["contact"]]
        check["contactPixel"]=joint
        if (not all(0<=v<size for v in joint)
                or masks[item["bone"]].getpixel(tuple(joint))!=255
                or layer.getchannel("A").getpixel(tuple(joint))!=255):
            check["reason"]="equipment_contact_outside_shared_mask"
            continue
        layers[item["id"]]=layer
        check["passed"]=True
    ordered=[(i["id"],layers[i["id"]]) for i in items if i["layer"]=="behind" and i["id"] in layers]
    ordered+=[(None,body)]
    ordered += [(i["id"],layers[i["id"]]) for i in items if i["layer"]=="front" and i["id"] in layers]
    composite=Image.new("RGBA",body.size)
    for _,layer in ordered:
        composite.alpha_composite(layer)
    coverage=Image.new("L",body.size)
    by_id={i["id"]:i for i in items}
    by_check={c["id"]:c for c in checks}
    for item_id,layer in reversed(ordered):
        a=layer.getchannel("A")
        if item_id is not None:
            visible=ImageChops.subtract(a,coverage)
            fraction=native.count(visible)/native.count(a)
            c=by_check[item_id]
            c["visibleFraction"]=fraction
            if fraction<by_id[item_id]["minVisible"]:
                c.update(passed=False,reason="equipment_visibility_below_minimum")
        coverage=ImageChops.lighter(coverage,a)
    return composite,checks


def run(rig,rig_sha,deltas,appearance,outfit,render_body,render_equipment):
    dressed=prepare(rig,deltas,appearance,outfit)
    base,base_assets=character.run(rig,rig_sha,deltas,appearance,render_body)
    report={"contract":RESULT,"rigSha256":rig_sha,"outfitSha256":sha(outfit),
            "baseHandoffSha256":base["resultSha256"],"dressedHandoffSha256":None,
            "status":"rejected_pose","reason":base["reason"],"equipmentChecks":[],
            "geometryPreserved":False,"candidatePngSha256":None,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    assets={"rig.json":deepcopy(rig),"outfit.json":deepcopy(outfit),"base-appearance.json":deepcopy(appearance),
            "dressed-appearance.json":dressed,"base-handoff.json":base}
    def finish():
        return {**report,"resultSha256":sem.digest(report)},assets
    if base["status"]!="review_required":
        return finish()
    dressed_receipt,styled=character.run(rig,rig_sha,deltas,dressed,render_body)
    report["dressedHandoffSha256"]=dressed_receipt["resultSha256"]
    assets.update({"base.png":base_assets["candidate.png"],"dressed-handoff.json":dressed_receipt})
    if dressed_receipt["status"]!="review_required":
        report["reason"]=dressed_receipt["reason"]
        return finish()
    size=rig["condition"]["canvas"]
    before=bridge.rgba(base_assets["candidate.png"],size)
    after=bridge.rgba(styled["candidate.png"],size)
    if (before.getchannel("A").tobytes()!=after.getchannel("A").tobytes()
            or base_assets["pose-frames.json"]!=styled["pose-frames.json"]):
        raise ValueError("Wardrobe changed body geometry")
    # Compare all non-appearance recipe fields, including the exact contacts.
    def geometry(recipe):
        r=deepcopy(recipe)
        for part in r["parts"]:
            part["primitive"]={k:v for k,v in part["primitive"].items() if k not in STYLE_KEYS}
        return r
    if geometry(base_assets["anatomy-recipe.json"])!=geometry(styled["anatomy-recipe.json"]):
        raise ValueError("Wardrobe changed anatomy recipe")
    report["geometryPreserved"]=True
    assets.update({"dressed.png":styled["candidate.png"],"anatomy-recipe.json":styled["anatomy-recipe.json"],
                   "pose-frames.json":styled["pose-frames.json"],"pose.json":styled["pose.json"]})
    items=project(outfit,styled["pose-frames.json"],size,dressed["light"])
    assets["equipment-recipe.json"]={"items":items}
    response=render_equipment(styled["anatomy-recipe.json"],items) if items else {"masks":{},"items":{}}
    image,checks=compose(after,items,response)
    report["equipmentChecks"]=checks
    raw=encode(image)
    if all(c["passed"] for c in checks):
        report.update(status="review_required",reason=None,candidatePngSha256=bridge.digest(raw))
        assets["candidate.png"]=raw
    else:
        report.update(status="rejected_equipment",reason="equipment_validation_failed")
        assets["diagnostic.png"]=raw
    return finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("rig","appearance","outfit","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--rig-sha",required=True)
    parser.add_argument("--pose",type=Path)
    args=parser.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        pose=read(args.pose) if args.pose else {"schema":character.POSE,"rotations":{}}
        if not isinstance(pose,dict) or set(pose)!={"schema","rotations"} or pose["schema"]!=character.POSE:
            raise ValueError("Invalid pose contract")
        report,assets=run(read(args.rig),args.rig_sha,pose["rotations"],read(args.appearance),read(args.outfit),
            lambda r,d,s:character.backend(args.dataset_checkout,r,d,s),
            lambda r,i:equipment_backend(args.dataset_checkout,r,i))
        assets["outfit-handoff.json"]=report
        planner.save(args.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Character outfit failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
