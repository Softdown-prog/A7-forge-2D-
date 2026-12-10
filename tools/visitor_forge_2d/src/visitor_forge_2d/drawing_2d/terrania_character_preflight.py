"""V5.5: lossless experimental locomotion atlas against pinned Terrania contracts."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from PIL import Image

from . import dataset_bridge as bridge
from . import dataset_character_animation as animation
from . import dataset_character_appearance as outfit
from . import dataset_character_rig as character
from . import dataset_character_views as views
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_TERRANIA_LOCOMOTION_PREFLIGHT_JOB_V1"
RESULT="A7_TERRANIA_LOCOMOTION_PREFLIGHT_V1"
TERRANIA_REVISION="e203f2700075f1686ee5f3e3a37659b94cccb364"
ROWS=("south","north","east","west")
HERO_CELL=160
HERO_ANCHOR=[80,123]
IDLE_HEIGHT={"knight":86,"mage":105,"druid":78,"archer":72}
# ADR 0261 scopes these budgets to creatures/NPCs. Apply as an explicit
# conservative experimental budget for this hero pilot, not a game rule.
MAX_PNG=1048576
MAX_DECODED=8388608


def prepare(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","hero","profile","idle","walk"}
            or job["contract"]!=JOB or sem.digest(job)!=expected
            or job["hero"] not in IDLE_HEIGHT
            or job["profile"] not in ("experimental96","hero160")):
        raise ValueError("Exact Terrania preflight job required")
    clips={}
    for name,count in (("idle",2),("walk",6)):
        entry=job[name]
        if not isinstance(entry,dict) or set(entry)!={"job","sha256"}:
            raise ValueError("Explicit clip identity required")
        clip=entry["job"]
        animation.prepare(clip,entry["sha256"])
        if clip["frameCount"]!=count or clip["loop"] is not True:
            raise ValueError("Locomotion requires two idle and six walk samples")
        clips[name]=clip
    if clips["idle"]["viewsJobSha256"]!=clips["walk"]["viewsJobSha256"]:
        raise ValueError("Idle and walk must share exact directional character")
    source=clips["idle"]["viewsJob"]
    size=96 if job["profile"]=="experimental96" else HERO_CELL
    if source["canvas"]!=size:
        raise ValueError("Profile requires native cell size; no resizing")
    if job["profile"]=="hero160" and source["anchor"]!=HERO_ANCHOR:
        raise ValueError("Hero reader requires exact pivot")
    return clips,source


def run(job,expected,runner):
    clips,source=prepare(job,expected)
    size=source["canvas"]
    report={"contract":RESULT,"jobSha256":expected,"hero":job["hero"],"profile":job["profile"],
            "terraniaRevision":TERRANIA_REVISION,"status":"blocked","reason":None,
            "canvas":size,"anchor":deepcopy(source["anchor"]),"rowOrder":list(ROWS),
            "columnOrder":["idle_rest","idle_breath"]+[f"walk_{i}" for i in range(6)],
            "clips":{},"cells":[],"bytes":None,"decodedRgbaBytes":size*size*32*4,
            "sheetSha256":None,"sourcePixelsPreserved":False,"heroReaderDimensionsMatch":size==HERO_CELL,
            "heroReaderPivotMatches":source["anchor"]==HERO_ANCHOR,
            "heroReaderIdleHeightMatches":None,"gameRuntimeTested":False,
            "artApproved":False,"runtimePromotion":False,"trainingEligible":False,
            "targetUsed":False,"quantization":"none","resizing":False}
    assets={"preflight-job.json":deepcopy(job)}
    def finish():
        return {**report,"resultSha256":sem.digest(report)},assets
    images={}
    for name,clip in clips.items():
        digest=job[name]["sha256"]
        result,outputs=animation.run(clip,digest,runner)
        if result["jobSha256"]!=digest or result["resultSha256"]!=views.receipt_hash(result):
            raise ValueError("Invalid clip receipt")
        report["clips"][name]={"status":result["status"],"resultSha256":result["resultSha256"],
                              "validFrames":result["validFrames"]}
        assets[name+"/animation.json"]=result
        for path,value in outputs.items():
            # Keep source and diagnostics, never advertise them as game assets.
            assets[name+"/"+("source-sheet.png" if path=="spritesheet.png" else path)]=value
        if result["status"]!="review_required":
            continue
        if bridge.digest(outputs["spritesheet.png"])!=result["sheetSha256"]:
            raise ValueError("Source atlas hash mismatch")
        for d in ROWS:
            for i in range(clip["frameCount"]):
                path=f"frame-{i:02d}/{d}/view.png"
                images[name,d,i]=bridge.rgba(outputs[path],size)
    if len(images)!=32:
        report["reason"]="source_clip_blocked"
        return finish()
    atlas=Image.new("RGBA",(8*size,4*size))
    for row,d in enumerate(ROWS):
        for col in range(8):
            name,index=("idle",col) if col<2 else ("walk",col-2)
            im=images[name,d,index]
            b=im.getchannel("A").getbbox()
            if not b or b[0]==0 or b[1]==0 or b[2]==size or b[3]==size:
                report["reason"]="empty_or_clipped_cell"
                return finish()
            x,y=col*size,row*size
            atlas.paste(im,(x,y))
            if atlas.crop((x,y,x+size,y+size)).tobytes()!=im.tobytes():
                raise ValueError("Packing changed source pixels")
            report["cells"].append({"direction":d,"column":col,"row":row,"clip":name,
                "sourceIndex":index,"bounds":list(b),"rgbaSha256":bridge.digest(im.tobytes())})
    raw=outfit.encode(atlas)
    report["bytes"]=len(raw)
    report["sourcePixelsPreserved"]=True
    south=images["idle","south",0].getchannel("A").getbbox()
    height=south[3]-south[1]
    report["southIdleHeightPx"]=height
    report["heroReaderIdleHeightMatches"]=height==IDLE_HEIGHT[job["hero"]]
    if len(raw)>MAX_PNG or report["decodedRgbaBytes"]>MAX_DECODED:
        report["reason"]="experimental_atlas_budget_exceeded"
        return finish()
    if job["profile"]=="hero160" and not report["heroReaderIdleHeightMatches"]:
        report["reason"]="hero_reader_scale_mismatch"
        assets["diagnostic-atlas.png"]=raw
        return finish()
    # The 96 profile is never a current-game-compatible candidate. Even
    # the 160 profile is only a static preflight, not an approved asset.
    report.update(status="review_required",reason=None,sheetSha256=bridge.digest(raw))
    assets["experimental-locomotion.png"]=raw
    return finish()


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
        assets["preflight.json"]=report
        for name,value in assets.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Terrania preflight failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
