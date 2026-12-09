"""Reviewed material appearance learning and editable 2D palette candidates."""
import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from statistics import median

from PIL import Image
from . import knowledge_composition as comp
from . import knowledge_component_review as review
from . import source_semantic_parts as parts
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from . import reference_material_texture as texture
from . import semantic_knowledge as sem

RECEIPT="A7_MATERIAL_SAMPLE_V1"
MANIFEST="A7_MATERIAL_LEARNING_MANIFEST_V1"
CORPUS="A7_REVIEWED_MATERIAL_CORPUS_V1"
MODEL="A7_MATERIAL_PALETTE_MODEL_V1"
MAX_SAMPLES=128
MAX_SIDE=256
MIN_PIXELS=32
BANDS=8
MIN_FAMILIES=2


def hashed(data,key):
    return {**data,key:sem.digest(data)}


def check(data,key,expected,contract):
    if (not isinstance(data,dict) or data.get("contract")!=contract
            or data.get(key)!=expected
            or sem.digest({k:v for k,v in data.items() if k!=key})!=expected
            or data.get("artApproved") is not False or data.get("runtimePromotion") is not False):
        raise ValueError("Material artifact identity mismatch")


def sample(form,raw,annotation,part_sha,material):
    material=comp.name(material)
    part,_=parts.prepare(form,raw,annotation)
    if sem.digest(part)!=part_sha:
        raise ValueError("Exact reviewed part receipt required")
    x,y,r,b=part["box"]
    w,h=comp.dimensions([r-x,b-y],MAX_SIDE)
    mask=native.binary(annotation,[w,h])
    with Image.open(BytesIO(raw)) as src:
        crop=src.convert("RGBA").crop((x,y,r,b))
    # Only fully opaque reviewed pixels: avoid colors mixed with background.
    pixels=crop.load()
    marks=mask.load()
    pts={(i,j):pixels[i,j][:3] for j in range(h) for i in range(w)
         if marks[i,j] and pixels[i,j][3]==255}
    desc=texture.describe(pts)
    if len(pts)<MIN_PIXELS or desc is None:
        raise ValueError("Insufficient opaque material evidence")
    buckets=[[] for _ in range(BANDS)]
    for (_,j),rgb in pts.items():
        t=(j+.5)/h
        buckets[min(BANDS-1,int(t*BANDS))].append((t,rgb))
    bands=[{"count":len(group),"y":sum(t for t,_ in group)/len(group),
            "rgb":[sum(c[k] for _,c in group)/len(group) for k in range(3)]}
           for group in buckets if group]
    if len(bands)<3 or bands[-1]["y"]-bands[0]["y"]<.4:
        raise ValueError("Material evidence needs vertical coverage")
    result={"contract":RECEIPT,"projectId":part["projectId"],"material":material,
            "sourceSha256":part["sourceSha256"],"partReviewSha256":part_sha,
            "annotationSha256":part["annotationSha256"],"pixels":len(pts),
            "descriptor":{"color":list(desc["color"]),"texture":list(desc["texture"]),
                          "pixels":desc["pixels"]},"bands":bands,
            "artApproved":False,"runtimePromotion":False}
    return hashed(result,"sampleSha256")


def build(spec,load):
    comp.fields(spec,{"contract","projectId","examples"})
    if spec["contract"]!=MANIFEST:
        raise ValueError("Unsupported material manifest")
    project=comp.name(spec["projectId"])
    rows=spec["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_SAMPLES:
        raise ValueError("Expected 1..128 reviewed material samples")
    result=[]
    for row in rows:
        comp.fields(row,{"family","split","form","source","annotation","partReviewSha256",
                         "material","acceptedSampleSha256"})
        form,raw,annotation=load(row)
        receipt=sample(form,raw,annotation,row["partReviewSha256"],row["material"])
        if receipt["projectId"]!=project or receipt["sampleSha256"]!=row["acceptedSampleSha256"]:
            raise ValueError("Exact accepted material sample required")
        result.append({"family":row["family"],"split":row["split"],"sample":receipt})
    result.sort(key=lambda e:(e["split"],e["family"],e["sample"]["sampleSha256"]))
    data=hashed({"contract":CORPUS,"projectId":project,"examples":result,
                 "artApproved":False,"runtimePromotion":False},"corpusSha256")
    validated(data,data["corpusSha256"])
    return data


def validated(data,expected):
    check(data,"corpusSha256",expected,CORPUS)
    project=comp.name(data["projectId"])
    rows=data["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_SAMPLES:
        raise ValueError("Material corpus size")
    families,sources,seen={}, {}, set()
    for row in rows:
        comp.fields(row,{"family","split","sample"})
        family=comp.name(row["family"])
        split=row["split"]
        if split not in parts.SPLITS or families.setdefault(family,split)!=split:
            raise ValueError("Material family crosses splits")
        s=row["sample"]
        check(s,"sampleSha256",s["sampleSha256"],RECEIPT)
        if s["projectId"]!=project:
            raise ValueError("Cross-project sample")
        comp.name(s["material"])
        for key in ("sourceSha256","partReviewSha256","annotationSha256"):
            if not isinstance(s[key],str) or not sem.SHA.fullmatch(s[key]):
                raise ValueError("Invalid sample source hash")
        if sources.setdefault(s["sourceSha256"],(family,split))!=(family,split):
            raise ValueError("Material source crosses families or splits")
        key=s["partReviewSha256"]
        if key in seen:
            raise ValueError("Duplicate reviewed part")
        seen.add(key)
        n=s["pixels"]
        if type(n) is not int or not MIN_PIXELS<=n<=MAX_SIDE**2:
            raise ValueError("Invalid sample pixel count")
        d=s["descriptor"]
        comp.fields(d,{"color","texture","pixels"})
        if d["pixels"]!=n or any(not isinstance(d[k],list) or len(d[k])!=3
             or any(not 0<=comp.number(v)<=1 for v in d[k]) for k in ("color","texture")):
            raise ValueError("Invalid material descriptor")
        bands=s["bands"]
        if not isinstance(bands,list) or not 3<=len(bands)<=BANDS:
            raise ValueError("Invalid material bands")
        last=-1
        total=0
        for band in bands:
            comp.fields(band,{"count","y","rgb"})
            if type(band["count"]) is not int or band["count"]<1 or not last<comp.number(band["y"])<=1:
                raise ValueError("Invalid material band position")
            last=band["y"]
            total+=band["count"]
            if not isinstance(band["rgb"],list) or len(band["rgb"])!=3 or any(
                    not 0<=comp.number(v)<=255 for v in band["rgb"]):
                raise ValueError("Invalid material RGB")
        if total!=n or bands[-1]["y"]-bands[0]["y"]<.4:
            raise ValueError("Invalid material coverage")
    return rows


def fit_band(bands):
    total=sum(b["count"] for b in bands)
    mean=sum(b["count"]*b["y"] for b in bands)/total
    variance=sum(b["count"]*(b["y"]-mean)**2 for b in bands)
    def clamp(x):
        return max(0,min(255,x))
    top,bottom,flat=[],[],[]
    for k in range(3):
        avg=sum(b["count"]*b["rgb"][k] for b in bands)/total
        slope=sum(b["count"]*(b["y"]-mean)*(b["rgb"][k]-avg) for b in bands)/variance
        top.append(clamp(avg-slope*mean))
        bottom.append(clamp(avg+slope*(1-mean)))
        flat.append(avg)
    return {"top":top,"bottom":bottom,"flat":flat}


def fit(data,expected):
    rows=validated(data,expected)
    groups=defaultdict(lambda:defaultdict(list))
    for row in rows:
        if row["split"]=="train":
            groups[row["sample"]["material"]][row["family"]].append(row["sample"])
    profiles={}
    prototypes={}
    for label,families in sorted(groups.items()):
        if len(families)<MIN_FAMILIES:
            continue
        ramps=[]
        proto=[]
        for family,samples in sorted(families.items()):
            fitted=[fit_band(s["bands"]) for s in samples]
            ramps.append({key:[median(r[key][k] for r in fitted) for k in range(3)]
                          for key in ("top","bottom","flat")})
            proto.append({key:[median(s["descriptor"][key][k] for s in samples) for k in range(3)]
                          for key in ("color","texture")})
        profiles[label]={key:[round(median(r[key][k] for r in ramps)) for k in range(3)]
                         for key in ("top","bottom","flat")}
        profiles[label]["families"]=len(families)
        prototypes[label]=proto
    return hashed({"contract":MODEL,"projectId":data["projectId"],"corpusSha256":expected,
                   "profiles":profiles,"prototypes":prototypes,
                   "artApproved":False,"runtimePromotion":False},"modelSha256")


def classify(model,descriptor,with_texture=True):
    # One appearance label is not a classification task.
    if len(model["prototypes"])<2:
        return "unknown"
    return texture.predict(descriptor,model["prototypes"],texture=with_texture)


def palette(model,material):
    profile=model["profiles"].get(material)
    if profile is None:
        raise ValueError("No supported reviewed material profile")
    rgb=lambda key:"#"+"".join(f"{v:02x}" for v in profile[key])
    return {"top":rgb("top"),"bottom":rgb("bottom")}


def evaluate(data,expected,split="validation"):
    if split not in ("validation","test"):
        raise ValueError("Expected held-out split")
    model=fit(data,expected)
    rows=validated(data,expected)
    groups=defaultdict(list)
    counts={key:{"correct":0,"wrong":0,"unknown":0} for key in ("colorOnly","colorTexture")}
    unavailable=0
    for row in rows:
        if row["split"]!=split:
            continue
        s=row["sample"]
        label=s["material"]
        for key,enabled in (("colorOnly",False),("colorTexture",True)):
            guess=classify(model,s["descriptor"],enabled)
            counts[key]["unknown" if guess=="unknown" else "correct" if guess==label else "wrong"]+=1
        profile=model["profiles"].get(label)
        if profile is None:
            unavailable+=1
            continue
        def error(gradient):
            return sum(b["count"]*sum(abs(b["rgb"][k]-(profile["top"][k]*(1-b["y"])
                    +profile["bottom"][k]*b["y"] if gradient else profile["flat"][k]))
                    for k in range(3)) for b in s["bands"])/(3*s["pixels"])
        groups[row["family"]].append((error(False),error(True)))
    flat=[v for g in groups.values() for v in g]
    n=len(flat)
    return {"modelSha256":model["modelSha256"],"split":split,"paletteSamples":n,
            "unavailableProfiles":unavailable,"classification":counts,
            "flatBandMAE":sum(v[0] for v in flat)/n if n else None,
            "gradientBandMAE":sum(v[1] for v in flat)/n if n else None,
            "familyMacroGain":sum(sum(v[0]-v[1] for v in g)/len(g)
                                  for g in groups.values())/len(groups) if groups else None,
            "artApproved":False,"runtimePromotion":False}


def recolor(data,expected,form,source,component_sha,slot,material):
    model=fit(data,expected)
    if form["projectId"]!=model["projectId"]:
        raise ValueError("Cross-project palette")
    comp.dimensions(form["geometry"]["canvas"],MAX_SIDE)
    _,receipt,recipe,_,before=review.prepare(form,source)
    if sem.digest(receipt)!=component_sha:
        raise ValueError("Exact reviewed component receipt required")
    if slot not in {l["paletteSlot"] for l in form["geometry"]["layers"]}:
        raise ValueError("Unknown palette slot")
    candidate=deepcopy(form)
    candidate["palette"][slot]=palette(model,material)
    _,new_receipt,new_recipe,_,after=review.prepare(candidate,source)
    if before.getchannel("A").tobytes()!=after.getchannel("A").tobytes():
        raise ValueError("Palette changed geometry")
    result={"modelSha256":model["modelSha256"],"material":material,"paletteSlot":slot,
            "fill":candidate["palette"][slot],"baselineReceiptSha256":component_sha,
            "candidateReceiptSha256":sem.digest(new_receipt),
            "baselineRecipeSha256":sem.digest(recipe),"candidateRecipeSha256":sem.digest(new_recipe),
            "alphaPreserved":True,"sourcePixelsCopied":False,"artApproved":False,"runtimePromotion":False}
    return hashed(result,"paletteApplicationSha256"),{"component-form.json":candidate,
            "component-receipt.json":{"receipt":new_receipt,"receiptSha256":sem.digest(new_receipt)},
            "baseline.png":before,"candidate.png":after,"recipe.json":new_recipe}


def local(root,value):
    if not isinstance(value,str) or not value or Path(value).is_absolute():
        raise ValueError("Expected relative path")
    path=(root/value).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Path escapes manifest")
    return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    s=sub.add_parser("sample")
    for key in ("form","source","annotation"):
        s.add_argument("--"+key,type=Path,required=True)
    s.add_argument("--part-sha",required=True)
    s.add_argument("--material",required=True)
    b=sub.add_parser("build")
    b.add_argument("manifest",type=Path)
    for name in ("fit","evaluate","recolor"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--corpus",type=Path,required=True)
        cmd.add_argument("--corpus-sha",required=True)
        if name=="evaluate":
            cmd.add_argument("--split",choices=("validation","test"),default="validation")
        if name=="recolor":
            for key in ("form","source"):
                cmd.add_argument("--"+key,type=Path,required=True)
            for key in ("component-sha","slot","material"):
                cmd.add_argument("--"+key,required=True)
    for cmd in sub.choices.values():
        cmd.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    read=lambda path:native.read(path,pilot.MAX_BYTES)
    try:
        if args.command=="sample":
            result=sample(parts.read_json(args.form),read(args.source),read(args.annotation),args.part_sha,args.material)
        elif args.command=="build":
            root=args.manifest.resolve().parent
            result=build(parts.read_json(args.manifest),lambda row:(
                parts.read_json(local(root,row["form"])),read(local(root,row["source"])),read(local(root,row["annotation"]))))
        else:
            data=parts.read_json(args.corpus)
            if args.command=="fit":
                result=fit(data,args.corpus_sha)
            elif args.command=="evaluate":
                result=evaluate(data,args.corpus_sha,args.split)
            else:
                result,artifacts=recolor(data,args.corpus_sha,parts.read_json(args.form),
                    read(args.source),args.component_sha,args.slot,args.material)
                args.output.mkdir(parents=True,exist_ok=False)
                for name,value in artifacts.items():
                    if name.endswith(".png"):
                        value.save(args.output/name,format="PNG")
                    else:
                        parts.write_json(args.output/name,value)
                parts.write_json(args.output/"application.json",result)
                return 0
        parts.write_json(args.output,result)
        print(json.dumps({"status":"written","contract":result.get("contract")}))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Material learning failed ("+type(exc).__name__+"): "+str(exc)+"\n")


if __name__=="__main__":
    raise SystemExit(main())
