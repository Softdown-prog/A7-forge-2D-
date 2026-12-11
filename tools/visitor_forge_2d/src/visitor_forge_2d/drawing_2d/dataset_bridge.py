"""V4.0: lossless command handoff to an explicitly pinned Dataset Forge checkout.

Only data is exchanged. No native shape-recipe approximation, training,
checkpoint loading, catalog registration or deployment occurs.
"""
import argparse
import base64
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

SCHEMA="A7_DRAW_COMMANDS_V1"
RESULT="A7_DATASET_BRIDGE_V1"
UPSTREAM_REPO="Softdown-prog/A7-dataset-"
UPSTREAM_SHA="07c21aedf68b0a136d6801fcc7b87812a4a19e72"
UPSTREAM_VERSION="0.5.7"
OBJECT_UPSTREAM_SHA="d7c3c773793e11544a5a02f97c06ce45b6488c62"
OBJECT_UPSTREAM_VERSION="0.6.0"
ANATOMY_UPSTREAM_SHA="9f27cd70ac0d74fd352592f4e7908f6cc927b2bc"
ANATOMY_UPSTREAM_VERSION="0.6.2"
APPROVED_BACKENDS={(UPSTREAM_SHA,UPSTREAM_VERSION),(OBJECT_UPSTREAM_SHA,OBJECT_UPSTREAM_VERSION)}
CHARACTER_MODEL_SHA="66c7e9c630b285cf35d45beacfa5853171127e70"
CHARACTER_MODEL_VERSION="0.7.0"
DIRECTIONAL_UPSTREAM_SHA="42474dac1acdaf92342b33b0e270ef1dc72069f7"
DIRECTIONAL_UPSTREAM_VERSION="0.7.4"
ORGANIC_UPSTREAM_SHA="0f047f14b868db324ab60c18585eefb96d73847d"
GEOMETRY_FIRST_UPSTREAM_SHA="47def8bd88581cc68616ea371b74d3767042c1f2"
APPROVED_CHECKOUTS={sha for sha,_ in APPROVED_BACKENDS}|{ANATOMY_UPSTREAM_SHA,CHARACTER_MODEL_SHA,DIRECTIONAL_UPSTREAM_SHA,ORGANIC_UPSTREAM_SHA,GEOMETRY_FIRST_UPSTREAM_SHA}
MAX_JSON=2*1024*1024
MAX_PNG=2*1024*1024
OPS={"surface","begin_object","add_part","contact","end_object"}

# Fixed worker, never derived from a recipe. -I excludes ambient PYTHONPATH;
# the caller must supply a trusted, clean checkout of the known revision.
WORKER=r"""
import base64
import json
import sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.commands import decode,encode
from a7_dataset.render import render
if __version__ != sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
program=json.load(sys.stdin)
recipe=decode(program)
canonical=encode(recipe)
png,_=render(recipe)
print(json.dumps({"version":__version__,"recipe":recipe,"commands":canonical,
                  "png":base64.b64encode(png).decode("ascii")},allow_nan=False))
"""


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(value):
    # Match Dataset Forge's batch.json_bytes, including default ASCII escaping.
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def strict_json(raw):
    def pairs(items):
        out={}
        for key,value in items:
            if key in out:
                raise ValueError("Duplicate JSON field")
            out[key]=value
        return out
    def reject(value):
        raise ValueError("Nonfinite JSON number")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=reject)


def validate_program(program):
    if (not isinstance(program,dict) or set(program)!={"schema","commands"}
            or program["schema"]!=SCHEMA):
        raise ValueError("Unsupported Dataset Forge command contract")
    commands=program["commands"]
    if not isinstance(commands,list) or not 1<=len(commands)<=33:
        raise ValueError("Invalid command count")
    for command in commands:
        if (not isinstance(command,dict) or set(command)!={"op","params"}
                or not isinstance(command["op"],str) or command["op"] not in OPS
                or not isinstance(command["params"],dict)):
            raise ValueError("Unsupported data command")
    if len(commands)==1 and commands[0]["op"]=="surface":
        pass
    elif (commands[0]["op"]=="begin_object" and commands[-1]=={"op":"end_object","params":{}}
          and all(c["op"] in {"add_part","contact"} for c in commands[1:-1])):
        pass
    else:
        raise ValueError("Unsupported command sequence")
    size=commands[0]["params"].get("size")
    if type(size) is not int or not 32<=size<=256:
        raise ValueError("Invalid canvas")
    if len(canonical(program))>MAX_JSON:
        raise ValueError("Command data exceeds format budget")
    return size


def git(checkout,*args):
    return subprocess.run(["git","-C",str(checkout),*args],check=True,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True).stdout.strip()


def checked_checkout(checkout,revision=UPSTREAM_SHA):
    if revision not in APPROVED_CHECKOUTS:
        raise ValueError("Unknown backend revision")
    root=Path(checkout).resolve(strict=True)
    if Path(git(root,"rev-parse","--show-toplevel")).resolve()!=root:
        raise ValueError("Use Dataset Forge checkout root")
    if git(root,"rev-parse","HEAD")!=revision:
        raise ValueError("Unapproved Dataset Forge source revision")
    if git(root,"status","--porcelain","--untracked-files=all"):
        raise ValueError("Dataset Forge checkout must be clean")
    if not (root/"a7_dataset"/"commands.py").is_file():
        raise ValueError("Dataset Forge command codec missing")
    return root


def render_backend(checkout,program,revision=UPSTREAM_SHA,version=UPSTREAM_VERSION):
    if (revision,version) not in APPROVED_BACKENDS:
        raise ValueError("Unknown backend version")
    validate_program(program)
    root=checked_checkout(checkout,revision)
    completed=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),version],
        input=canonical(program),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,cwd=root)
    if len(completed.stdout)>MAX_JSON+2*MAX_PNG:
        raise ValueError("Backend response exceeds format budget")
    response=strict_json(completed.stdout)
    if (not isinstance(response,dict) or set(response)!={"version","recipe","commands","png"}
            or response["version"]!=version):
        raise ValueError("Unexpected Dataset Forge backend response")
    # Detect changes during the operation too; not a sandbox for untrusted code.
    if git(root,"rev-parse","HEAD")!=revision or git(root,"status","--porcelain","--untracked-files=all"):
        raise ValueError("Dataset Forge checkout changed during render")
    return response["recipe"],response["commands"],base64.b64decode(response["png"],validate=True)


def rgba(raw,size):
    if not isinstance(raw,bytes) or not 0<len(raw)<=MAX_PNG:
        raise ValueError("Invalid PNG bytes")
    with Image.open(BytesIO(raw)) as image:
        if (image.format!="PNG" or image.mode!="RGBA" or image.size!=(size,size)
                or getattr(image,"n_frames",1)!=1):
            raise ValueError("Expected native single-frame RGBA PNG")
        result=image.copy()
    alpha=result.getchannel("A")
    if alpha.getextrema()!=(0,255) or any(v not in (0,255) for v in alpha.getdata()):
        raise ValueError("Expected binary analytic foreground with background")
    if any(any(pixel[:3]) for pixel in result.getdata() if pixel[3]==0):
        raise ValueError("Nonzero RGB outside transparent foreground")
    return result


def verify(program,recipe,roundtrip,rendered,reference=None,reference_sha=None,*,
           revision=UPSTREAM_SHA,version=UPSTREAM_VERSION):
    if (revision,version) not in APPROVED_BACKENDS:
        raise ValueError("Unknown backend version")
    size=validate_program(program)
    if canonical(roundtrip)!=canonical(program):
        raise ValueError("Lossy or noncanonical command roundtrip")
    if not isinstance(recipe,dict) or recipe.get("size")!=size:
        raise ValueError("Unexpected decoded recipe")
    if (reference is None)!=(reference_sha is None):
        raise ValueError("Reference PNG requires its exact SHA-256")
    image=rgba(rendered,size)
    parity=None
    if reference is not None:
        if digest(reference)!=reference_sha:
            raise ValueError("Reference image hash mismatch")
        original=rgba(reference,size)
        parity={"pngBytesEqual":rendered==reference,
                "rgbaPixelsEqual":image.tobytes()==original.tobytes(),
                "silhouette":native.metrics(image.getchannel("A"),original.getchannel("A"))}
    envelope={"contract":RESULT,"renderer":"dataset-forge-analytic",
              "upstream":{"repository":UPSTREAM_REPO,"commit":revision,"version":version},
              "commandSha256":digest(canonical(program)),"recipeSha256":digest(canonical(recipe)),
              "commands":deepcopy(program),"recipe":deepcopy(recipe)}
    result={"contract":RESULT,"status":"review_required" if parity is None or parity["rgbaPixelsEqual"]
            else "reference_mismatch","envelopeSha256":sem.digest(envelope),
            "recipeSha256":envelope["recipeSha256"],"commandSha256":envelope["commandSha256"],
            "renderedPngSha256":digest(rendered),"renderedRgbaSha256":digest(image.tobytes()),
            "referencePngSha256":reference_sha,"referenceComparison":parity,
            "referenceParityVerified":bool(parity and parity["rgbaPixelsEqual"]),
            "nativeShapeRecipe":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    assets={"bridge-recipe.json":envelope,"decoded-recipe.json":deepcopy(recipe),
            "commands.json":deepcopy(program)}
    assets["candidate.png" if result["status"]=="review_required" else "diagnostic.png"]=rendered
    return {**result,"resultSha256":sem.digest(result)},assets


def run(program,checkout,reference=None,reference_sha=None,*,
        revision=UPSTREAM_SHA,version=UPSTREAM_VERSION):
    recipe,roundtrip,png=render_backend(checkout,program,revision,version)
    return verify(program,recipe,roundtrip,png,reference,reference_sha,revision=revision,version=version)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("commands","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--reference",type=Path)
    parser.add_argument("--reference-sha")
    args=parser.parse_args()
    try:
        program=strict_json(native.read(args.commands,MAX_JSON))
        raw=native.read(args.reference,MAX_PNG) if args.reference else None
        result,assets=run(program,args.dataset_checkout,raw,args.reference_sha)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in assets.items():
            path=args.output/name
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        parts.write_json(args.output/"bridge.json",result)
        print(json.dumps({"status":result["status"],"resultSha256":result["resultSha256"]}))
        return 0 if result["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Dataset bridge failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
