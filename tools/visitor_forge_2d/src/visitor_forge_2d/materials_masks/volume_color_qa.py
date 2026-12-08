"""Generate lossless, indexed and RGB565 comparisons from identical posed geometry."""
import argparse
import json
from pathlib import Path

from PIL import Image

from .volume_animation import clip_frames, validate_clip
from .volume_color_depth import indexed256, rgb565
from .volume_masks import groups, view_masks
from .volume_materials import settings, ShadowMap
from .volume_pirate_walk import walk_frames
from .volume_rig_catalog import rig_for_recipe
from .volumetric import DIRECTIONS, MAX_FRAME_SIZE, mesh

BUDGET = 1_000_000  # decimal bytes per animation sheet; also report sum per variant
FORMATS = ("indexed256", "rgb565", "rgba8888")
# Ceiling for estimated buffers, not preallocated RAM or a process RSS guarantee.
MAX_BUFFER_BYTES = 2 * 1024**3


def validate_sheet_capacity(size, count, directions, grouped):
    """Bound per-action image allocations before creating any output.

    Include RGBA/ID sheets, conversions/decoding, mask planes and a
    per-frame scratch allowance for rasterization and mask coverage.
    """
    if type(size) is not int or not 32 <= size <= MAX_FRAME_SIZE:
        raise ValueError(f"Expected size 32..{MAX_FRAME_SIZE}")
    groups_count = sum(len(entries) for entries in grouped.values())
    estimate = size**2 * (count*len(directions)*(24+groups_count)
                          + 128 + 2*groups_count)
    if estimate > MAX_BUFFER_BYTES:
        raise ValueError(f"Estimated atlas buffers {estimate} exceed {MAX_BUFFER_BYTES}; "
                         "preserve scale; split export or reduce auxiliary mask groups")
    return estimate


def metrics(reference, candidate):
    original = reference.getdata()
    pixels = candidate.convert("RGBA").getdata()
    count = 0
    error = 0
    colors = set()
    for a,b in zip(original,pixels):
        if a[3] != b[3]:
            raise ValueError("Alpha changed")
        if a[3]:
            colors.add(b[:3])
            count += 1
            error += sum(abs(x-y) for x,y in zip(a[:3],b[:3]))
    return {"visibleColors": len(colors), "meanAbsoluteRgbError": error/(3*count) if count else 0}


def run(recipe, clips, spec, output, size=112, *, formats=FORMATS,
        directions=tuple(DIRECTIONS), strict_bounds=False):
    if type(size) is not int or not 32 <= size <= MAX_FRAME_SIZE:
        raise ValueError(f"Expected size 32..{MAX_FRAME_SIZE}")
    if not isinstance(directions,(tuple,list)) or not directions or any(
            not isinstance(d,str) or d not in DIRECTIONS for d in directions
            ) or len(set(directions))!=len(directions):
        raise ValueError("Expected unique supported directions")
    if type(strict_bounds) is not bool:
        raise ValueError("Expected boolean strict_bounds")
    grouped = groups(recipe, spec)
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    if not isinstance(clips, list) or not 1 <= len(clips) <= 8:
        raise ValueError("Expected 1..8 clips")
    for clip in clips:
        validate_clip(clip, rig)
    names = [clip["id"] for clip in clips]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate clip ID")
    if not isinstance(formats, (tuple, list)) or not formats or len(set(formats)) != len(formats) or not set(formats) <= set(FORMATS):
        raise ValueError("Unsupported color formats")
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    _, light, _, _, _, shadows = settings(recipe)
    actions = [(c["id"], c["frameCount"], c["frameDurationMs"], c["loop"],
                clip_frames(triangles,rig,c)) for c in clips]
    # Explicit rigs export only the supplied clips. The implicit pirate
    # walk belongs to the legacy path and must not animate unrelated rigs.
    if "walk" not in names and "rig" not in recipe:
        if recipe.get("assetId") == "volumetric_abyssal_pirate_04":
            raise ValueError("V4 requires an explicit walk clip")
        actions.append(("walk",8,125,True,walk_frames(recipe,8)))
    estimates = {name:validate_sheet_capacity(size,count,directions,grouped)
                 for name,count,_,_,_ in actions}
    output.mkdir(parents=True, exist_ok=True)
    result = {"contract":"A7_COLOR_QA_V1","size":size,"rowOrder":list(directions),
              "budgetBytes":BUDGET,"formats":list(formats),"actions":{},
              "maxEstimatedBufferBytes":max(estimates.values()),
              "bufferLimitBytes":MAX_BUFFER_BYTES,
              "assetId":recipe.get("assetId"),"groups":grouped,
              "objects":[{"code":i+1,"part":p["id"],"material":p["material"]} for i,p in enumerate(recipe["parts"])],
              "idEncoding":"R+256*G; B=0; 0=background",
              "artApproved":False,"runtimePromotion":False,
              "formatNotes":{"indexed256":"PNG P, 255 opaque colors + transparent index",
                             "rgb565":"5/6/5 RGB levels stored in PNG RGBA8; alpha unchanged",
                             "rgba8888":"PNG RGBA8, no indexed palette"}}
    totals = dict.fromkeys(formats,0)
    for name,count,duration,loop,frames in actions:
        folder = output/name
        folder.mkdir()
        shape = (size*count,size*len(directions))
        sheet = Image.new("RGBA",shape)
        id_sheet = Image.new("RGB",shape)
        masks = {family:{name:Image.new("L",shape) for name in entries}
                 for family,entries in grouped.items()}
        actual_count = 0
        for col,posed in enumerate(frames):
            actual_count += 1
            shadow = ShadowMap(posed,light) if shadows else None
            for row,direction in enumerate(directions):
                beauty,ids,by_family = view_masks(recipe,posed,spec,direction,size,shadow_map=shadow)
                bounds = beauty.getbbox()
                if not bounds:
                    raise ValueError("Empty animation frame")
                if strict_bounds and min(bounds[0],bounds[1],size-bounds[2],size-bounds[3])<1:
                    raise ValueError("Clipped animation frame")
                for family in by_family.values():
                    if list(map(sum,zip(*(m.getdata() for m in family.values())))) != list(beauty.getchannel("A").getdata()):
                        raise ValueError("Mask coverage mismatch")
                xy = (col*size,row*size)
                sheet.paste(beauty,xy)
                id_sheet.paste(ids,xy)
                for family,entries in by_family.items():
                    for group,image in entries.items():
                        masks[family][group].paste(image,xy)
        if actual_count != count:
            raise ValueError("Frame count mismatch")
        entry = {"frameCount":count,"frameDurationMs":duration,"loop":loop,
                 "formats":{},"masks":{},"maskFamilies":{},
                 "partIds":f"{name}/part_ids.png"}
        id_sheet.save(output/entry["partIds"], optimize=True)
        converters = {"rgba8888":lambda im:im,"rgb565":rgb565,"indexed256":indexed256}
        for key in formats:
            image = converters[key](sheet)
            path = folder/(key+".png")
            image.save(path, optimize=True)
            with Image.open(path) as decoded:
                measured = metrics(sheet,decoded)
                measured["mode"] = decoded.mode
            measured.update({"file":f"{name}/{path.name}","bytes":path.stat().st_size,
                             "withinBudget":path.stat().st_size<=BUDGET})
            totals[key] += measured["bytes"]
            entry["formats"][key] = measured
            if image is not sheet:
                image.close()
        for family,entries in masks.items():
            entry["maskFamilies"][family] = {}
            for index,(group,image) in enumerate(entries.items()):
                filename = "mask_"+group+".png" if family == "slots" else f"{family}_{index:03}.png"
                path = folder/filename
                image.save(path,optimize=True)
                entry["maskFamilies"][family][group] = f"{name}/{filename}"
        entry["masks"] = entry["maskFamilies"]["slots"]
        entry["maskBytes"] = (output/entry["partIds"]).stat().st_size + sum(
            (output/path).stat().st_size for family in entry["maskFamilies"].values()
            for path in family.values())
        result["actions"][name] = entry
        # Release the previous action's atlas buffers before allocating the next.
        sheet.close()
        id_sheet.close()
        for entries in masks.values():
            for image in entries.values():
                image.close()
    result["totalSheetBytes"] = totals
    result["withinCombinedBudget"] = {k:v<=BUDGET for k,v in totals.items()}
    (output/"color-qa.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","clips","spec","output"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--size", type=int, default=112)
    args = parser.parse_args()
    def load(path):
        return json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(run(load(args.recipe),load(args.clips),load(args.spec),args.output,args.size),indent=2))


if __name__ == "__main__":
    main()
