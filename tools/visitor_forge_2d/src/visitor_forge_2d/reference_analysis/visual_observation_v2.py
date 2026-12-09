"""Offline native-resolution visual pilot; no automatic training or persistence."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops, ImageDraw, UnidentifiedImageError

from . import reference_shape as shape
from . import reference_recognition as rec
from . import reference_knowledge as knowledge
from . import visual_observation as v1

VERSION = "a7-drive-visual-v2-pilot"
LAYOUT = "A7_NATIVE_LAYOUT_V1"
MAX_SHEET_PIXELS = 4_000_000
MAX_CELL_PIXELS = 1_000_000
MAX_SIDE = 4096
MAX_CELLS = 16
MAX_BYTES = 8 * 1024**2
MAX_OUTPUT = 32 * 1024**2


def contrast(image):
    """Conservative L-infinity RGB distance against a nearly uniform border."""
    rgb = image.convert("RGB")
    w,h = rgb.size
    border = [*rgb.crop((0,0,w,1)).getdata(), *rgb.crop((0,h-1,w,h)).getdata(),
              *rgb.crop((0,0,1,h)).getdata(), *rgb.crop((w-1,0,w,h)).getdata()]
    if any(max(c[i] for c in border)-min(c[i] for c in border)>12 for i in range(3)):
        return None
    color=tuple(round(median(c[i] for c in border)) for i in range(3))
    channels=ImageChops.difference(rgb,Image.new("RGB",rgb.size,color)).split()
    distance=ImageChops.lighter(ImageChops.lighter(channels[0],channels[1]),channels[2])
    return distance.point(lambda v:255 if v>=30 else 0)


def native_mask(image):
    alpha=image.getchannel("A")
    if alpha.getextrema()!=(255,255):
        return "alpha-threshold",alpha.point(lambda v:255 if v>=128 else 0)
    return "opaque-border-contrast",contrast(image)


def grid(mask):
    w,h=mask.size
    xs=v1.spans(mask.crop((x,0,x+1,h)).getbbox() for x in range(w))
    ys=v1.spans(mask.crop((0,y,w,y+1)).getbbox() for y in range(h))
    count=len(xs)*len(ys)
    if count<2:
        return [(0,0,w,h)],"single_region_candidate"
    if count>MAX_CELLS or not(v1.comparable(xs) and v1.comparable(ys)):
        return [],"ambiguous_gutters"
    boxes=[(x0,y0,x1,y1) for y0,y1 in ys for x0,x1 in xs]
    nonempty=sum(mask.crop(box).getbbox() is not None for box in boxes)
    # A sparse matrix can represent independent decoration rather than a sheet.
    if nonempty<2 or nonempty/count<.75:
        return [],"ambiguous_sparse_grid"
    return boxes,"spatial_grid_candidate" if nonempty==count else "partial_grid_candidate"


def explicit_boxes(layout, digest, size):
    if (not isinstance(layout,dict) or set(layout)!={"contract","sourceSha256","size","boxes"}
            or layout["contract"]!=LAYOUT or layout["sourceSha256"]!=digest
            or layout["size"]!=list(size)):
        raise ValueError("Layout source identity mismatch")
    boxes=layout["boxes"]
    if not isinstance(boxes,list) or not 1<=len(boxes)<=MAX_CELLS:
        raise ValueError("Invalid layout cell count")
    checked=[]
    w,h=size
    for box in boxes:
        if (not isinstance(box,list) or len(box)!=4 or any(type(v) is not int for v in box)
                or not 0<=box[0]<box[2]<=w or not 0<=box[1]<box[3]<=h):
            raise ValueError("Invalid native crop")
        if any(max(box[0],b[0])<min(box[2],b[2]) and max(box[1],b[1])<min(box[3],b[3]) for b in checked):
            raise ValueError("Overlapping native crops")
        checked.append(tuple(box))
    return checked


def enclosed_candidates(mask):
    # Preserve original contrast mask. A border-connected flood labels only
    # exterior background. Interior background-like pixels remain uncertain.
    padded=Image.new("L",(mask.width+2,mask.height+2),0)
    padded.paste(mask,(1,1))
    ImageDraw.floodfill(padded,(0,0),127,thresh=0)
    interior=padded.crop((1,1,mask.width+1,mask.height+1))
    return interior.point(lambda v:255 if v==0 else 0)


def signature(mask):
    bounds=mask.getbbox()
    if not bounds:
        return None
    crop=mask.crop(bounds)
    scale=24/max(crop.size)
    small=crop.resize(tuple(max(1,round(v*scale)) for v in crop.size),Image.Resampling.BOX)
    canvas=Image.new("L",(24,24))
    canvas.paste(small,((24-small.width)//2,(24-small.height)//2))
    return shape.encode({(i%24,i//24) for i,v in enumerate(canvas.tobytes()) if v>=64})


def inspect(raw, layout=None, *, max_sheet=MAX_SHEET_PIXELS, max_cell=MAX_CELL_PIXELS):
    if (not 0<len(raw)<=MAX_BYTES or type(max_sheet) is not int or type(max_cell) is not int
            or not 1<=max_sheet<=MAX_SHEET_PIXELS or not 1<=max_cell<=MAX_CELL_PIXELS):
        raise ValueError("Invalid input or pixel budget")
    digest=sha256(raw).hexdigest()
    try:
        with Image.open(BytesIO(raw),formats=sorted(v1.FORMATS)) as source:
            w,h=source.size
            if w*h>max_sheet or max(w,h)>MAX_SIDE:
                raise v1.InvalidImage("sheet_pixel_limit")
            if getattr(source,"n_frames",1)!=1:
                raise v1.InvalidImage("multi_frame_requires_separate_pipeline")
            source.verify()
        with Image.open(BytesIO(raw),formats=sorted(v1.FORMATS)) as source:
            image=source.convert("RGBA")
    except Image.DecompressionBombError as exc:
        raise v1.InvalidImage("sheet_pixel_limit") from exc
    except (UnidentifiedImageError,SyntaxError,OSError,EOFError) as exc:
        raise v1.InvalidImage("invalid_image") from exc
    mode,mask=native_mask(image)
    if layout is not None:
        boxes=explicit_boxes(layout,digest,image.size)
        structure="explicit_layout"
    elif mask is None:
        boxes,structure=[],"opaque_background_unresolved"
    elif not mask.getbbox():
        boxes,structure=[],"foreground_unresolved"
    else:
        boxes,structure=grid(mask)
    # On opaque sheets infer gutters from the sheet border; measure each cell
    # against that same border model rather than using tight crop edges.
    assets={}
    records=[]
    budget=0
    for i,box in enumerate(boxes):
        x,y,r,b=box
        row={"index":i,"box":list(box),"size":[r-x,b-y],"state":"unresolved",
             "trainingEligible":False}
        records.append(row)
        if (r-x)*(b-y)>max_cell:
            row["reason"]="cell_pixel_limit"
            continue
        crop=image.crop(box)
        if mask is not None:
            cell_mode,cell_mask=mode,mask.crop(box)
        else:
            cell_mode,cell_mask=native_mask(crop)
        if cell_mask is None or not cell_mask.getbbox():
            row["reason"]="cell_background_unresolved" if cell_mask is None else "empty_cell"
            continue
        row["background"]=cell_mode
        row["occupiedPixels"]=cell_mask.histogram()[255]
        left,top,right,bottom=cell_mask.getbbox()
        row["bounds"]=[x+left,y+top,x+right,y+bottom]
        candidates={f"mask-{i}.png":v1.image_bytes(cell_mask),
                    f"crop-{i}.png":v1.image_bytes(crop)}
        if cell_mode=="opaque-border-contrast":
            uncertain=enclosed_candidates(cell_mask)
            row["uncertainInteriorPixels"]=uncertain.histogram()[255]
            if row["uncertainInteriorPixels"]:
                candidates[f"uncertain-{i}.png"]=v1.image_bytes(uncertain)
                row["reason"]="interior_background_like_pixels_require_review"
            else:
                row["reason"]="opaque_contrast_requires_review"
        else:
            row["uncertainInteriorPixels"]=0
            row["reason"]="alpha_candidate_requires_review"
        sig=signature(cell_mask)
        descriptor=rec.descriptor(sig) if sig else None
        if descriptor:
            geometry=knowledge.mask_geometry(sig)
            if geometry["path"]:
                candidates[f"silhouette-{i}.svg"]=(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
                    f'shape-rendering="crispEdges"><path d="{geometry["path"]}"/></svg>\n').encode("ascii")
        cost=sum(map(len,candidates.values()))
        if budget+cost>MAX_OUTPUT:
            row["reason"]="output_budget"
            continue
        budget+=cost
        assets.update(candidates)
        row.update(state="candidate",mask24Hex=sig,
                   descriptor=descriptor["vector"] if descriptor else None,
                   assets={name:sha256(content).hexdigest() for name,content in sorted(candidates.items())})
    report={"contract":"A7_NATIVE_VISUAL_PILOT_V1","extractorVersion":VERSION,
            "sourceSha256":digest,"size":list(image.size),"structure":structure,
            "coordinateSpace":"original-raster","sequence":"unknown",
            "descriptorModel":rec.MODEL,"descriptorOrigin":"native-mask-centered-grid-v2",
            "regions":records,"trainingEligible":False,"artApproved":False,
            "sourceModified":False,"coverage":"candidate" if records and all(
                r["state"]=="candidate" for r in records) else "partial_or_unresolved"}
    return report,assets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--layout",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        with args.source.open("rb") as stream:
            raw=stream.read(MAX_BYTES+1)
        layout=None
        if args.layout:
            with args.layout.open("rb") as stream:
                encoded=stream.read(64*1024+1)
            if len(encoded)>64*1024:
                raise ValueError("Layout exceeds budget")
            layout=json.loads(encoded)
        report,assets=inspect(raw,layout)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,content in assets.items():
            with (args.output/name).open("xb") as stream:
                stream.write(content)
        with (args.output/"report.json").open("xb") as stream:
            stream.write(v1.json_bytes(report))
        print(json.dumps({"sourceSha256":report["sourceSha256"],"structure":report["structure"],
                          "regions":len(report["regions"]),"trainingEligible":False}))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Native visual pilot failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    main()
