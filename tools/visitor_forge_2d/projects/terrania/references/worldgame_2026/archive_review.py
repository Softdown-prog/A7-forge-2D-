"""Terrania-only archive measurement and candidate comparison. No training."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
from PIL import Image

REVISION = "a2ad28e6acec3e905d36a331c7b7a47dde54464c"
HEX = re.compile(r"[0-9a-f]{40}")
FLAGS = {"referenceOnly": True, "trainingEligible": False,
         "artApproved": False, "runtimePromotion": False}
HERE = Path(__file__).resolve().parent

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")

def safe(value, prefix, suffix):
    if not isinstance(value, str) or "\\" in value:
        raise ValueError("invalid relative path")
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or str(p) != value or not value.startswith(prefix) or not value.endswith(suffix):
        raise ValueError("invalid relative path: " + value)
    return value

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def blob_hash(raw):
    return sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def metrics(raw):
    # Pillow verifies the PNG before converting a single frame to RGBA.
    with Image.open(BytesIO(raw)) as im:
        if im.format != "PNG" or getattr(im, "n_frames", 1) != 1:
            raise ValueError("expected single-frame PNG")
        im.verify()
    with Image.open(BytesIO(raw)) as im:
        rgba = im.convert("RGBA")
    w, h = rgba.size
    pixels = list(rgba.getdata())
    alpha = Counter(p[3] for p in pixels)
    mask = bytes(int(p[3] >= 128) for p in pixels)
    support = sum(mask)
    if not support:
        raise ValueError("empty alpha support")
    box = rgba.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = box
    bw, bh = x1-x0, y1-y0
    grid, total = [0]*576, [0]*576
    rows, palette, sums = [], Counter(), [0,0,0]
    edge = perimeter = gradient = pairs = 0
    for y in range(y0,y1):
        runs, start = [], None
        for x in range(x0,x1):
            i = y*w+x
            g = min(23, (2*(y-y0)+1)*24//(2*bh))*24 + min(23,(2*(x-x0)+1)*24//(2*bw))
            total[g] += 1
            if not mask[i]:
                if start is not None:
                    runs.append([start,x])
                    start = None
                continue
            if start is None:
                start=x
            grid[g]+=1
            rgb=pixels[i][:3]
            palette[tuple(v//32*32+16 for v in rgb)]+=1
            for k,v in enumerate(rgb):
                sums[k]+=v
            edge+=int(x==0 or x==w-1 or y==0 or y==h-1)
            for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if not (0<=nx<w and 0<=ny<h) or not mask[ny*w+nx]:
                    perimeter+=1
            for nx,ny in ((x+1,y),(x,y+1)):
                if nx<w and ny<h and mask[ny*w+nx]:
                    gradient+=sum(abs(a-b) for a,b in zip(rgb,pixels[ny*w+nx][:3]))
                    pairs+=3
        if start is not None:
            runs.append([start,x1])
        if runs:
            rows.append([y,runs])
    return {"size":[w,h],"rgbaSha256":sha256(rgba.tobytes()).hexdigest(),
            "alpha":{"zero":alpha[0],"partial":w*h-alpha[0]-alpha[255],"opaque":alpha[255],
                     "threshold":128,"foreground":support,"foregroundFraction":round(support/(w*h),6),
                     "touchingCanvasEdgePixels":edge},
            "boundsXYXYExclusive":list(box),"aspectRatio":round(bw/bh,6),
            "bboxFill":round(support/(bw*bh),6),"perimeter4Pixels":perimeter,
            "meanRgb":[round(v/support,6) for v in sums],
            "paletteRgbBins":[{"rgb":list(rgb),"pixels":n,"fraction":round(n/support,6)}
                              for rgb,n in sorted(palette.items(),key=lambda kv:(-kv[1],kv[0]))[:8]],
            "meanInteriorNeighborAbsRgbGradient":round(gradient/pairs,6) if pairs else None,
            "maskRleRows":rows,"occupancy24x24":[round(v/n,6) if n else None for v,n in zip(grid,total)],
            "maskInterpretation":"opaque_canvas_not_certified_silhouette" if alpha[255]==w*h
                 else "alpha_threshold_observation_not_semantic_mask"}

def load_entries(catalog_dir, groups=None):
    catalog=json.loads((catalog_dir/"catalog.json").read_text(encoding="utf-8"))
    if (catalog["contract"]!="A7_TERRANIA_WORLDGAME_ARCHIVE_V1" or catalog["projectId"]!="terrania"
            or catalog["source"]["revision"]!=REVISION or any(catalog.get(k) is not v for k,v in FLAGS.items())):
        raise ValueError("invalid archive identity or flags")
    known={g["group"] for g in catalog["groups"]}
    if groups and not set(groups)<=known:
        raise ValueError("unknown group")
    entries=[]
    for g in catalog["groups"]:
        if groups and g["group"] not in groups:
            continue
        idx=json.loads((catalog_dir/safe(g["index"],"indexes/",".json")).read_text(encoding="utf-8"))
        if (idx["contract"]!="A7_TERRANIA_ARCHIVE_INDEX_V1" or idx["projectId"]!="terrania"
                or idx["sourceRevision"]!=REVISION or idx["group"]!=g["group"]
                or len(idx["entries"])!=g["count"] or any(idx.get(k) is not v for k,v in FLAGS.items())):
            raise ValueError("invalid group index")
        for row in idx["entries"]:
            path=safe(row["path"],"assets/"+g["group"]+"/",".png")
            if not HEX.fullmatch(row["gitBlobSha1"]) or type(row["bytes"]) is not int or row["bytes"]<=0:
                raise ValueError("invalid blob record")
            entries.append({**row,"path":path,"group":g["group"]})
    if len({r["path"] for r in entries})!=len(entries):
        raise ValueError("duplicate path")
    if not groups and (len(entries)!=catalog["counts"]["pngFiles"] or
            len({r["gitBlobSha1"] for r in entries})!=catalog["counts"]["distinctGitBlobs"]):
        raise ValueError("archive count mismatch")
    return entries

def extract(source, output, groups=None, catalog_dir=HERE):
    source,output,catalog_dir=Path(source),Path(output),Path(catalog_dir)
    entries=load_entries(catalog_dir,groups)
    if git(source,"rev-parse",REVISION+"^{commit}").decode().strip()!=REVISION:
        raise ValueError("historical source revision missing")
    # Read the immutable Git tree, never the checkout's potentially changed files.
    tree={}
    for row in git(source,"ls-tree","-r","-z",REVISION,"--","assets").split(b"\0"):
        if row:
            head,path=row.split(b"\t",1)
            mode,kind,sha=head.decode("ascii").split()
            if kind=="blob" and mode in ("100644","100755"):
                tree[path.decode("utf-8")]=sha
    aliases=defaultdict(list)
    for e in entries:
        if tree.get(e["path"])!=e["gitBlobSha1"]:
            raise ValueError("source tree mismatch: "+e["path"])
        aliases[e["gitBlobSha1"]].append(e)
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".archive-review-",dir=output.parent))
    try:
        (stage/"evidence").mkdir()
        records,errors=[],[]
        rgba_groups=defaultdict(list)
        for sha,rows in sorted(aliases.items()):
            raw=git(source,"cat-file","blob",sha)
            if blob_hash(raw)!=sha or any(r["bytes"]!=len(raw) for r in rows):
                raise ValueError("source bytes mismatch: "+sha)
            try:
                m=metrics(raw)
            except (ValueError,OSError,Image.DecompressionBombError,SyntaxError) as exc:
                errors.append({"gitBlobSha1":sha,"paths":[r["path"] for r in rows],"error":str(exc)})
                continue
            relative="evidence/"+sha+".json"
            dump(stage/relative,{"contract":"A7_TERRANIA_ARCHIVE_PIXEL_BATCH_ITEM_V1",
                 "projectId":"terrania","sourceRevision":REVISION,"gitBlobSha1":sha,
                 "sourceSha256":sha256(raw).hexdigest(),"aliases":rows,**FLAGS,**m})
            records.append({"path":relative,"gitBlobSha1":sha,"aliases":len(rows),"rgbaSha256":m["rgbaSha256"],
                            "maskInterpretation":m["maskInterpretation"]})
            rgba_groups[(tuple(m["size"]),m["rgbaSha256"])].append(sha)
        report={"contract":"A7_TERRANIA_ARCHIVE_PIXEL_BATCH_V1","projectId":"terrania",
                "sourceRevision":REVISION,"selectedGroups":groups or "all","paths":len(entries),
                "distinctBlobs":len(aliases),"decoded":len(records),"errors":errors,"records":records,
                "duplicateDecodedRgbaGroups":[v for v in rgba_groups.values() if len(v)>1],
                "complete":not errors,**FLAGS}
        dump(stage/"index.json",report)
        if output.exists():
            raise FileExistsError(output)
        stage.rename(output)
        return report
    finally:
        if stage.exists():
            shutil.rmtree(stage)

def compare(reference, candidate, candidate_revision):
    if (reference.get("projectId")!="terrania" or reference.get("contract") not in
            ("A7_TERRANIA_ARCHIVE_PIXEL_EVIDENCE_V1","A7_TERRANIA_ARCHIVE_PIXEL_BATCH_ITEM_V1")
            or any(reference.get(k) is not v for k,v in FLAGS.items()) or not HEX.fullmatch(candidate_revision)):
        raise ValueError("invalid reference or explicit candidate revision")
    m=metrics(candidate)
    warnings=[]
    iou=None
    if any(x["maskInterpretation"]=="opaque_canvas_not_certified_silhouette" for x in (reference,m)):
        warnings.append("Opaque canvas: silhouette score unavailable.")
    else:
        a,b=reference["occupancy24x24"],m["occupancy24x24"]
        if len(a)!=576 or len(b)!=576:
            raise ValueError("invalid occupancy grid")
        common=[(x,y) for x,y in zip(a,b) if x is not None and y is not None]
        den=sum(max(x,y) for x,y in common)
        iou=round(sum(min(x,y) for x,y in common)/den,6) if den else None
    if any(x["alpha"]["touchingCanvasEdgePixels"] for x in (reference,m)):
        warnings.append("Foreground touches canvas edge; clipping or tight crop requires review.")
    warnings.append("Normalized shape ignores absolute size and is not artistic equivalence; camera may differ.")
    return {"contract":"A7_TERRANIA_ARCHIVE_COMPARISON_V1","projectId":"terrania",
            "reference":reference.get("source",{"gitBlobSha1":reference.get("gitBlobSha1"),"revision":reference.get("sourceRevision")}),
            "candidateRevision":candidate_revision,"candidateSha256":sha256(candidate).hexdigest(),
            "candidateSize":m["size"],"softOccupancyIoU24":iou,
            "aspectRatioDelta":round(m["aspectRatio"]-reference["aspectRatio"],6),
            "bboxFillDelta":round(m["bboxFill"]-reference["bboxFill"],6),
            "meanRgbDelta":[round(a-b,6) for a,b in zip(m["meanRgb"],reference["meanRgb"])],
            "warnings":warnings,"status":"review_required",**FLAGS}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    e=sub.add_parser("extract")
    e.add_argument("--source",type=Path,required=True)
    e.add_argument("--output",type=Path,required=True)
    e.add_argument("--group",action="append")
    c=sub.add_parser("compare")
    c.add_argument("--reference",type=Path,required=True)
    c.add_argument("--candidate",type=Path,required=True)
    c.add_argument("--candidate-revision",required=True)
    c.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.action=="extract":
        r=extract(a.source,a.output,a.group)
        print(json.dumps({k:v for k,v in r.items() if k not in ("records","errors")}))
        return 0 if r["complete"] else 3
    result=compare(json.loads(a.reference.read_text(encoding="utf-8")),a.candidate.read_bytes(),a.candidate_revision)
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2,allow_nan=False)
        out.write("\n")
    print(json.dumps(result))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
