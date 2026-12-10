"""V6.2: fixed frontal pilot suite and honest review board for a single model pair."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw

from . import dataset_bridge as bridge
from . import dataset_character_models as models
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_character_benchmark as benchmark
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_PILOT_JOB_V1"
RESULT="A7_CHARACTER_PILOT_V1"
SUITE="frontal-pilot-96-v1"
FAMILIES=("balanced","slender","sturdy")
STYLES=("traveler","guard","mage")
SIZE=96


def base_appearance():
    """Explicit common base; no corpus recipe, image or geometry target."""
    specs={}
    for role in character.PARENTS:
        suffix=role.split("_",1)[-1] if role.startswith(("left_","right_")) else role
        color=([192,139,105] if suffix in ("head","neck","forearm","hand") else
               [65,49,40] if suffix=="foot" else [65,72,86] if suffix in ("pelvis","thigh","shin")
               else [102,112,105])
        specs[role]={"formula":"capsule" if suffix in ("neck","upper_arm","forearm","thigh","shin","foot")
                     else "ellipsoid","color":color,"ambient":.34,"specular":.08}
    return {"schema":character.STYLE,"light":[-.48,-.36,.8],"parts":specs}


def cases(include_validation=False):
    if type(include_validation) is not bool:
        raise ValueError("Explicit validation-family policy required")
    return [{"id":f"{family}-{style}","attributes":{"kind":"anatomy","category":family,
             "canvas":SIZE,"view":"front"},"style":style,"baseAppearance":base_appearance(),
             "allowExtrapolation":family=="compact"}
            for family in FAMILIES+(("compact",) if include_validation else ()) for style in STYLES]


def plan(identities,include_validation=False):
    if not isinstance(identities,dict) or set(identities)!=set(benchmark.KINDS):
        raise ValueError("Both model identities required")
    for identity in identities.values():
        if not isinstance(identity,dict) or set(identity)!={"reportSha256","weightsSha256"}:
            raise ValueError("Exact model identities required")
        for v in identity.values():
            inference.check_sha(v)
    return {"contract":JOB,"suite":SUITE,"models":deepcopy(identities),
            "includeValidationFamily":include_validation,"cases":cases(include_validation)}


def validate(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","suite","models","includeValidationFamily","cases"}
            or sem.digest(job)!=expected
            or job!=plan(job["models"],job["includeValidationFamily"])):
        raise ValueError("Exact frozen pilot suite required")


def board(rows,images):
    # Diagnostic board only, not a sprite. Keep native RGBA files separately.
    width,height=132,152
    sheet=Image.new("RGB",(width*3,height*(len(rows)//3)),(25,30,39))
    draw=ImageDraw.Draw(sheet)
    for i,row in enumerate(rows):
        x=(i%3)*width
        y=(i//3)*height
        draw.text((x+5,y+5),row["id"],fill=(230,235,240))
        draw.rectangle((x+17,y+21,x+17+SIZE-1,y+21+SIZE-1),outline=(85,94,108))
        for yy in range(0,SIZE,8):
            for xx in range(0,SIZE,8):
                c=(53,61,73) if (xx//8+yy//8)%2 else (42,49,60)
                draw.rectangle((x+17+xx,y+21+yy,x+24+xx,y+28+yy),fill=c)
        im=images.get(row["id"])
        if im is not None:
            sheet.paste(im,(x+17,y+21),im.getchannel("A"))
        else:
            draw.text((x+26,y+60),"NO CANDIDATE",fill=(235,155,130))
        draw.text((x+5,y+124),row["status"],fill=(130,220,170) if im else (235,155,130))
    return outfit.encode(sheet)


def run(job,expected,runner):
    validate(job,expected)
    rows=[]
    images={}
    assets={"pilot-job.json":deepcopy(job)}
    for case in job["cases"]:
        row={"id":case["id"],"attributes":deepcopy(case["attributes"]),"style":case["style"],
             "allowExtrapolation":case["allowExtrapolation"],"status":"error","reason":None,
             "receiptSha256":None,"candidatePngSha256":None,"raster":None,
             "anatomyDomain":None,"appearanceDomain":None}
        rows.append(row)
        try:
            receipt,outputs=runner(deepcopy(case),deepcopy(job["models"]))
            raster=benchmark.inspect(receipt,outputs,case,job["models"])
            if any(not isinstance(name,str) or Path(name).name!=name or name in
                   ("",".","..","character-models.json") for name in outputs):
                raise ValueError("Unexpected pilot evidence path")
            prefix=case["id"]+"/"
            for name,value in outputs.items():
                assets[prefix+name]=value
            assets[prefix+"character-models.json"]=receipt
            row.update(status=receipt["status"],reason=receipt["reason"],
                       receiptSha256=receipt["resultSha256"],raster=raster,
                       candidatePngSha256=receipt["candidatePngSha256"])
            for kind in benchmark.KINDS:
                pred=outputs.get(kind+"-inference.json")
                if pred is not None:
                    row[kind+"Domain"]=pred["family_domain"]
            if raster is not None:
                images[case["id"]]=bridge.rgba(outputs["candidate.png"],SIZE)
        except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
            row["reason"]=type(exc).__name__
    raw=board(rows,images)
    assets["review-board.png"]=raw
    counts={s:sum(row["status"]==s for row in rows) for s in benchmark.STATUSES}
    report={"contract":RESULT,"suite":SUITE,"jobSha256":expected,"models":deepcopy(job["models"]),
            "conditionSetSha256":sem.digest(job["cases"]),"cases":rows,"counts":counts,
            "coverage":len(images)/len(rows),"candidateCount":len(images),"caseCount":len(rows),
            "reviewBoardSha256":bridge.digest(raw),
            "status":"review_required" if images else "no_valid_candidates",
            "independentTestEvaluated":False,"neuralMultiView":False,"targetUsed":False,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    make=sub.add_parser("plan")
    make.add_argument("--identities",type=Path,required=True)
    make.add_argument("--output",type=Path,required=True)
    make.add_argument("--include-validation-family",action="store_true")
    execute=sub.add_parser("execute")
    for k in ("job","dataset-checkout","render-checkout","anatomy-run","appearance-run","output"):
        execute.add_argument("--"+k,type=Path,required=True)
    execute.add_argument("--job-sha",required=True)
    a=p.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        if a.command=="plan":
            job=plan(read(a.identities),a.include_validation_family)
            parts.write_json(a.output,job)
            print(sem.digest(job))
            return 0
        job=read(a.job)
        def runner(case,ids):
            def predict(kind,attrs,allow,rig=None):
                ident=ids[kind]
                return models.model_backend(a.dataset_checkout,kind,attrs,getattr(a,kind+"_run"),
                    ident["reportSha256"],ident["weightsSha256"],allow,rig)
            return models.run(case["attributes"],case["style"],case["baseAppearance"],ids,
                case["allowExtrapolation"],lambda attrs,allow:predict("anatomy",attrs,allow),
                lambda attrs,rig,allow:predict("appearance",attrs,allow,rig),
                lambda r,d,s:character.backend(a.render_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.render_checkout,r,i))
        report,assets=run(job,a.job_sha,runner)
        a.output.mkdir(parents=True,exist_ok=False)
        assets["pilot.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"counts":report["counts"],"candidateCount":report["candidateCount"],
                          "resultSha256":report["resultSha256"]}))
        return 3 if report["counts"]["error"] or not report["candidateCount"] else 0
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Character pilot failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
