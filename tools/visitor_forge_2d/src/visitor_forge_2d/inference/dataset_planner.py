"""V4.2: deterministic Portuguese semantic plans for the pinned neural backend."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import unicodedata

from . import dataset_bridge as bridge
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

PLAN="A7_DATASET_SEMANTIC_PLAN_V1"
RESULT="A7_DATASET_PLANNED_INFERENCE_V1"
MAX_TEXT=4096
SHAPES={"domo elipsoidal":"ellipsoid","elipsoide":"ellipsoid",
        "capsula":"capsule","placa chanfrada":"bevel","cone":"cone","anel":"ring",
        "losango":"diamond","hexagono":"hexagon","cruz":"cross",
        "contorno lobado":"scallop","crescente":"crescent"}
OBJECTS={"espada":"sword","escudo":"shield","arvore":"tree",
         "casa":"house","bau":"chest","torre":"tower"}
MATERIALS={"madeira":"wood","metal":"metal","pedra":"stone",
           "couro":"leather","tecido":"fabric"}
ASPECT={"largo":"wide","alto":"tall","equilibrado":"balanced"}
RELIEF={"baixo":"low","medio":"medium","alto":"high"}


def choices(mapping):
    return "(?:"+"|".join(re.escape(k) for k in sorted(mapping,key=lambda k:(-len(k),k)))+")"


# Full matches, not keyword extraction: unsupported extra instructions
# must not silently disappear. Match the dataset's own canonical prompt
# and a concise user-facing equivalent.
PREFIX=r"(?:crie um asset 2d de|desenhe (?:um |uma )?)"
SHAPE=choices(SHAPES)
OBJECT=choices(OBJECTS)
MAT=choices(MATERIALS)
ASP=choices(ASPECT)
REL=choices(RELIEF)
COLOR=r"(?P<color>rgb \d{1,3},\s*\d{1,3},\s*\d{1,3}|#[0-9a-f]{6})"
TAIL=rf"formato (?P<aspect>{ASP}), relevo (?P<relief>{REL}), cor {COLOR}"
PRIMITIVE=re.compile(
    rf"crie um asset 2d de (?P<shape>{SHAPE}) com relevo e fundo transparente, em (?P<size>\d{{1,3}}) px\. "
    +TAIL+rf"\.(?: aparencia de (?P<material>{MAT})\.)?")
COMPACT=re.compile(
    rf"desenhe (?:um |uma )?(?P<shape>{SHAPE}) em (?P<size>\d{{1,3}}) px, "
    +TAIL+rf"(?:, material (?P<material>{MAT}))?\.?")
COMPOSITION=re.compile(
    rf"crie um asset 2d de (?P<object>{OBJECT}) com relevo e fundo transparente, em (?P<size>\d{{1,3}}) px\."
    rf"(?: use a estrutura (?P<variant>padrao|alternativa)\.)? materiais: (?P<materials>{MAT}(?:, {MAT})*)\.")
OBJECT_SHORT=re.compile(rf"desenhe (?:um |uma )?(?P<object>{OBJECT})(?: de (?P<material>{MAT}))?\.?")
# Only identify a known subject for a useful blocked diagnostic; never
# make a runnable condition from a partial match.
SUBJECT=re.compile(rf"(?:crie um asset 2d de |desenhe (?:um |uma )?)(?P<subject>{SHAPE}|{OBJECT})(?=\s|[,.]|$)")


def normalize(text):
    if not isinstance(text,str) or not text.strip() or len(text.encode("utf-8"))>MAX_TEXT:
        raise ValueError("Expected nonempty bounded Portuguese request")
    if any(unicodedata.category(c).startswith("C") and c not in "\n\r\t" for c in text):
        raise ValueError("Control character in request")
    return " ".join("".join(c for c in unicodedata.normalize("NFD",text.casefold())
                           if unicodedata.category(c)!="Mn").split())


def rgb(value):
    if value.startswith("#"):
        return [int(value[i:i+2],16) for i in (1,3,5)]
    return [int(c.strip()) for c in value[4:].split(",")]


def plan(text):
    normalized=normalize(text)
    payload={"contract":PLAN,"language":"pt-BR","request":text,
             "normalizedRequest":normalized,"parser":"controlled-grammar-v1",
             "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":bridge.UPSTREAM_SHA,
                         "version":bridge.UPSTREAM_VERSION},
             "status":"blocked","reason":"unsupported_or_incomplete_request",
             "subject":None,"attributes":None,"compositionIntent":None,
             "modelSupportVerified":False,"targetUsed":False,"trainingEligible":False,
             "artApproved":False,"runtimePromotion":False}
    match=PRIMITIVE.fullmatch(normalized) or COMPACT.fullmatch(normalized)
    if match:
        g=match.groupdict()
        attrs={"kind":"primitive","category":SHAPES[g["shape"]],"canvas":int(g["size"]),
               "aspect":ASPECT[g["aspect"]],"relief":RELIEF[g["relief"]],"color":rgb(g["color"])}
        if g["material"]:
            attrs["material"]=MATERIALS[g["material"]]
        payload["subject"]=attrs["category"]
        if not 32<=attrs["canvas"]<=256 or any(not 0<=c<=255 for c in attrs["color"]):
            payload["reason"]="attribute_outside_contract"
        else:
            inference.validate_input(attrs)
            payload.update(status="ready_for_inference",reason=None,attributes=attrs)
    else:
        match=COMPOSITION.fullmatch(normalized) or OBJECT_SHORT.fullmatch(normalized)
        if match:
            g=match.groupdict()
            intent={"category":OBJECTS[g["object"]]}
            if "size" in g:
                intent["canvas"]=int(g["size"])
                materials=g["materials"].split(", ")
                intent["materials"]=[MATERIALS[k] for k in materials]
                if g["variant"]:
                    intent["variant"]="standard" if g["variant"]=="padrao" else "alternate"
                if not 64<=intent["canvas"]<=256 or len(set(materials))!=len(materials):
                    payload.update(subject=intent["category"],reason="attribute_outside_contract")
                    return {**payload,"planSha256":sem.digest(payload)}
            elif g["material"]:
                intent["requestedMaterial"]=MATERIALS[g["material"]]
            payload.update(subject=intent["category"],compositionIntent=intent,
                           reason="composition_inference_unavailable")
        else:
            subject=SUBJECT.match(normalized)
            if subject:
                name=subject["subject"]
                payload["subject"]=SHAPES.get(name,OBJECTS.get(name))
    return {**payload,"planSha256":sem.digest(payload)}


def execute(prepared,expected_sha,run_inference):
    # Rebuild every field; a hash alone does not make an edited plan valid.
    inference.check_sha(expected_sha)
    if not isinstance(prepared,dict) or "request" not in prepared:
        raise ValueError("Expected semantic plan")
    rebuilt=plan(prepared["request"])
    if (bridge.canonical(rebuilt)!=bridge.canonical(prepared)
            or rebuilt["planSha256"]!=expected_sha):
        raise ValueError("Exact recomputed semantic plan required")
    result={"contract":RESULT,"planSha256":expected_sha,"status":"blocked",
            "reason":rebuilt["reason"],"inferenceResultSha256":None,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,
            "runtimePromotion":False}
    assets={"plan.json":deepcopy(rebuilt)}
    if rebuilt["status"]=="ready_for_inference":
        attrs=deepcopy(rebuilt["attributes"])
        handoff,outputs=run_inference(attrs)
        if (handoff.get("contract")!=inference.RESULT
                or bridge.canonical(handoff.get("input"))!=bridge.canonical(rebuilt["attributes"])
                or handoff.get("status") not in ("rejected","review_required")
                or handoff.get("artApproved") is not False or handoff.get("runtimePromotion") is not False
                or handoff.get("resultSha256")!=sem.digest({k:v for k,v in handoff.items()
                                                          if k!="resultSha256"})):
            raise ValueError("Invalid planned inference handoff")
        result.update(status=handoff["status"],reason=handoff["reason"],
                      inferenceResultSha256=handoff["resultSha256"])
        assets.update(outputs)
        assets["handoff.json"]=handoff
        assets["attributes.json"]=deepcopy(rebuilt["attributes"])
    return {**result,"resultSha256":sem.digest(result)},assets


def save(output,assets):
    output.mkdir(parents=True,exist_ok=False)
    for name,value in assets.items():
        path=output/name
        if name.endswith(".png"):
            with path.open("xb") as stream:
                stream.write(value)
        else:
            parts.write_json(path,value)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="operation",required=True)
    prepare=sub.add_parser("plan")
    prepare.add_argument("--text",required=True)
    prepare.add_argument("--output",type=Path,required=True)
    run=sub.add_parser("execute")
    for key in ("plan","dataset-checkout","model-run","output"):
        run.add_argument("--"+key,type=Path,required=True)
    for key in ("plan-sha","report-sha","weights-sha"):
        run.add_argument("--"+key,required=True)
    args=parser.parse_args()
    try:
        if args.operation=="plan":
            report=plan(args.text)
            assets={"plan.json":report}
            if report["attributes"] is not None:
                assets["attributes.json"]=report["attributes"]
            save(args.output,assets)
            print(json.dumps({"status":report["status"],"reason":report["reason"],
                              "planSha256":report["planSha256"]}))
            return 0 if report["status"]=="ready_for_inference" else 3
        report,assets=execute(bridge.strict_json(native.read(args.plan,bridge.MAX_JSON)),
            args.plan_sha,lambda attrs:inference.run(attrs,args.dataset_checkout,args.model_run,
                                                      args.report_sha,args.weights_sha))
        assets["execution.json"]=report
        save(args.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Dataset planner failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
