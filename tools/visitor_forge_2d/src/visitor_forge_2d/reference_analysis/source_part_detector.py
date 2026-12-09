"""Bounded native-pixel part proposals, with optional reviewed-shape recognition."""
import argparse
from collections import deque
from hashlib import sha256
from io import BytesIO
import heapq
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw
from . import visual_observation_v2 as pilot
from . import native_visual_review as native
from . import source_semantic_parts as semantic
from . import reference_recognition as rec
from . import semantic_knowledge as sem

CONTRACT = "A7_SOURCE_PART_PROPOSALS_V1"
MAX_PER_REGION = 12
MAX_PROPOSALS = 48
MAX_OUTPUT = 32*1024**2
MIN_PIXELS = 12
COLOR_BIN = 48


def components(image, support, by_color, limit=MAX_PER_REGION):
    """Keep largest connected candidates; memory linear in native cell area."""
    w,h=support.size
    fg=support.tobytes()
    rgb=image.convert("RGB").tobytes() if by_color else None
    keys=bytearray(w*h)
    if by_color:
        # Six buckets per channel; 216 values fit in a byte. Zero is background.
        for i,on in enumerate(fg):
            if on:
                r,g,b=rgb[3*i:3*i+3]
                keys[i]=1+36*(r//COLOR_BIN)+6*(g//COLOR_BIN)+b//COLOR_BIN
    else:
        keys[:]=fg
    # Mark at enqueue time, so each pixel enters the queue once.
    best=[]
    discarded=0
    for i,key in enumerate(keys):
        if not key:
            continue
        keys[i]=0
        pending=deque([i])
        members=[]
        x0=x1=i%w
        y0=y1=i//w
        while pending:
            j=pending.popleft()
            members.append(j)
            x,y=j%w,j//w
            x0,x1=min(x0,x),max(x1,x)
            y0,y1=min(y0,y),max(y1,y)
            for k,ok in ((j-1,x>0),(j+1,x+1<w),(j-w,y>0),(j+w,y+1<h)):
                if ok and keys[k]==key:
                    keys[k]=0
                    pending.append(k)
        if len(members)<MIN_PIXELS:
            discarded+=1
            continue
        # At most limit retained, deterministic ties prefer top-left seed.
        rank=(len(members),-i)
        if len(best)==limit and rank<=best[0][:2]:
            discarded+=1
            continue
        box=(x0,y0,x1+1,y1+1)
        cw,ch=box[2]-box[0],box[3]-box[1]
        pixels=bytearray(cw*ch)
        for j in members:
            pixels[(j//w-y0)*cw+j%w-x0]=255
        entry=(*rank,box,bytes(pixels),key)
        if len(best)==limit:
            heapq.heapreplace(best,entry)
            discarded+=1
        else:
            heapq.heappush(best,entry)
    result=[]
    for count,_,box,raw,key in sorted(best,reverse=True):
        result.append((box,Image.frombytes("L",(box[2]-box[0],box[3]-box[1]),raw),
                       count,key if by_color else None))
    return result,discarded


def inspect(raw, layout=None, corpus=None, expected=None):
    report,assets=pilot.inspect(raw,layout)
    fitted=None
    if corpus is not None:
        fitted=semantic.fit(semantic.validate(corpus,expected))
    elif expected is not None:
        raise ValueError("Corpus hash without corpus")
    proposals=[]
    output={}
    region_reports=[]
    used=0
    for row in report["regions"]:
        region={"index":row["index"],"box":row["box"],"state":row["state"],
                "reason":row["reason"],"proposalIds":[],"discardedComponents":0}
        region_reports.append(region)
        if row["state"]!="candidate":
            continue
        i=row["index"]
        crop=Image.open(BytesIO(assets[f"crop-{i}.png"])).convert("RGBA")
        support=native.binary(assets[f"mask-{i}.png"],row["size"])
        # No proposal can escape the extracted support; opaque support is uncertain.
        observed=native.count(support)
        seen={}
        for method,by_color in (("connected_foreground",False),("connected_color_bin",True)):
            groups,dropped=components(crop,support,by_color)
            region["discardedComponents"]+=dropped
            for box,mask,pixels,color in groups:
                absolute=[box[0]+row["box"][0],box[1]+row["box"][1],
                          box[2]+row["box"][0],box[3]+row["box"][1]]
                raw_mask=pilot.v1.image_bytes(mask)
                mask_hash=sha256(raw_mask).hexdigest()
                identity=(tuple(absolute),mask_hash)
                if identity in seen:
                    seen[identity]["methods"].append(method)
                    continue
                if len(proposals)>=MAX_PROPOSALS:
                    region["discardedComponents"]+=1
                    region["reason"]="proposal_budget"
                    continue
                sig=pilot.signature(mask)
                measured=rec.descriptor(sig) if sig else None
                if not measured:
                    region["discardedComponents"]+=1
                    continue
                identifier=f"part-{len(proposals):03d}"
                native_crop=crop.crop(box)
                color_overlay=Image.composite(Image.new("RGBA",mask.size,(255,75,30,125)),
                                              Image.new("RGBA",mask.size),mask)
                preview=Image.alpha_composite(native_crop,color_overlay)
                preview_raw=pilot.v1.image_bytes(preview)
                if used+len(raw_mask)+len(preview_raw)>MAX_OUTPUT:
                    region["reason"]="output_budget"
                    region["discardedComponents"]+=1
                    continue
                used+=len(raw_mask)+len(preview_raw)
                candidate={"id":identifier,"region":i,"box":absolute,
                           "size":list(mask.size),"pixels":pixels,
                           "fractionOfRegion":pixels/observed,
                           "methods":[method],"colorBin":color,
                           "maskSha256":mask_hash,"previewSha256":sha256(preview_raw).hexdigest(),
                           "mask24Hex":sig,"vector":measured["vector"],
                           "shapeFeatures":measured["features"],
                           "recognition":semantic.recognize(measured["vector"],fitted) if fitted else None,
                           "trainingEligible":False,"artApproved":False}
                seen[identity]=candidate
                proposals.append(candidate)
                region["proposalIds"].append(identifier)
                output[identifier+"-mask.png"]=raw_mask
                output[identifier+"-overlay.png"]=preview_raw
    result={"contract":CONTRACT,"sourceSha256":report["sourceSha256"],
            "sourceSize":report["size"],"extractorVersion":pilot.VERSION,
            "sourceReportSha256":sem.digest(report),"structure":report["structure"],
            "coordinateSpace":"original-raster","descriptorModel":rec.MODEL,
            "corpusSha256":expected if fitted else None,
            "regions":region_reports,"proposals":proposals,
            "semanticSegmentationConfirmed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    return {**result,"reportSha256":sem.digest(result)},output


def evaluate(report,assets,annotations):
    """Proposal recall against explicit native masks; not an art approval metric.

    annotations: iterable of (form, raw source bytes, annotation PNG bytes).
    Recompute review against originals and compare exact native-coordinate masks.
    """
    if (report.get("contract")!=CONTRACT or report.get("reportSha256")!=
            sem.digest({k:v for k,v in report.items() if k!="reportSha256"})):
        raise ValueError("Proposal report integrity mismatch")
    proposals=[]
    for row in report["proposals"]:
        raw=assets[row["id"]+"-mask.png"]
        if sha256(raw).hexdigest()!=row["maskSha256"]:
            raise ValueError("Proposal mask checksum mismatch")
        proposals.append((row,native.binary(raw,row["size"])))
    results=[]
    seen=set()
    for form,source,annotation in annotations:
        if len(results)>=semantic.MAX_SAMPLES:
            raise ValueError("Evaluation annotation budget")
        receipt,_=semantic.prepare(form,source,annotation)
        if receipt["sourceSha256"]!=report["sourceSha256"] or receipt["partId"] in seen:
            raise ValueError("Evaluation source or part mismatch")
        seen.add(receipt["partId"])
        ax,ay,ar,ab=receipt["box"]
        truth=native.binary(annotation,[ar-ax,ab-ay])
        truth_count=native.count(truth)
        best=None
        for row,mask in proposals:
            x,y,r,b=row["box"]
            left,top,right,bottom=max(x,ax),max(y,ay),min(r,ar),min(b,ab)
            intersection=0
            if left<right and top<bottom:
                intersection=native.count(ImageChops.darker(
                    truth.crop((left-ax,top-ay,right-ax,bottom-ay)),
                    mask.crop((left-x,top-y,right-x,bottom-y))))
            union=truth_count+native.count(mask)-intersection
            iou=intersection/union
            if best is None or iou>best["iou"]:
                best={"proposalId":row["id"],"iou":iou}
        results.append({"partId":receipt["partId"],"role":receipt["role"],
                        "reviewSha256":sem.digest(receipt),
                        "best":best})
    if not results:
        raise ValueError("Need explicit evaluation annotations")
    def recall(threshold):
        return sum(r["best"] is not None and r["best"]["iou"]>=threshold
                   for r in results)/len(results)
    return {"sourceSha256":report["sourceSha256"],"proposalReportSha256":report["reportSha256"],
            "annotations":len(results),"recallAt50":recall(.5),"recallAt75":recall(.75),
            "recallAt90":recall(.9),"parts":results,
            "artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--layout",type=Path)
    parser.add_argument("--corpus",type=Path)
    parser.add_argument("--corpus-sha")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        if bool(args.corpus)!=bool(args.corpus_sha):
            raise ValueError("Corpus and exact hash required together")
        raw=native.read(args.source,pilot.MAX_BYTES)
        layout=json.loads(native.read(args.layout,65536)) if args.layout else None
        corpus=semantic.read_json(args.corpus) if args.corpus else None
        report,assets=inspect(raw,layout,corpus,args.corpus_sha)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,content in assets.items():
            with (args.output/name).open("xb") as stream:
                stream.write(content)
        semantic.write_json(args.output/"report.json",report)
        print(json.dumps({"sourceSha256":report["sourceSha256"],
                          "proposals":len(report["proposals"]),"trainingEligible":False}))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,"Part detector failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    main()
