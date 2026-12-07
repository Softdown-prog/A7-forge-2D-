"""Generate lossless, indexed and RGB565 comparisons from identical posed geometry."""
import argparse
import json
from pathlib import Path

from PIL import Image

from .volume_animation import clip_frames
from .volume_color_depth import indexed256, rgb565
from .volume_masks import groups, view_masks
from .volume_materials import settings, ShadowMap
from .volume_pirate_walk import pirate_rig, walk_frames
from .volumetric import DIRECTIONS, mesh

BUDGET = 1_000_000  # decimal bytes per animation sheet; also report sum per variant
FORMATS = ("indexed256", "rgb565", "rgba8888")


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


def run(recipe, clips, spec, output, size=112):
    if type(size) is not int or not 32 <= size <= 256:
        raise ValueError("Expected size 32..256")
    grouped = groups(recipe, spec)
    triangles = mesh(recipe)
    rig = pirate_rig(triangles)
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    _, light, _, _, _, shadows = settings(recipe)
    actions = [(c["id"], c["frameCount"], c["frameDurationMs"], c["loop"],
                clip_frames(triangles,rig,c)) for c in clips]
    actions.append(("walk",8,125,True,walk_frames(recipe,8)))
    result = {"contract":"A7_COLOR_QA_V1","size":size,"rowOrder":list(DIRECTIONS),
              "budgetBytes":BUDGET,"formats":list(FORMATS),"actions":{},
              "artApproved":False,"runtimePromotion":False,
              "formatNotes":{"indexed256":"PNG P, 255 opaque colors + transparent index",
                             "rgb565":"5/6/5 RGB levels stored in PNG RGBA8; alpha unchanged",
                             "rgba8888":"PNG RGBA8, no indexed palette"}}
    totals = dict.fromkeys(FORMATS,0)
    for name,count,duration,loop,frames in actions:
        folder = output/name
        folder.mkdir()
        shape = (size*count,size*4)
        sheet = Image.new("RGBA",shape)
        masks = {slot:Image.new("L",shape) for slot in grouped["slots"]}
        actual_count = 0
        for col,posed in enumerate(frames):
            actual_count += 1
            shadow = ShadowMap(posed,light) if shadows else None
            for row,direction in enumerate(DIRECTIONS):
                beauty,ids,by_family = view_masks(recipe,posed,spec,direction,size,shadow_map=shadow)
                if not beauty.getbbox():
                    raise ValueError("Empty animation frame")
                for family in by_family.values():
                    if list(map(sum,zip(*(m.getdata() for m in family.values())))) != list(beauty.getchannel("A").getdata()):
                        raise ValueError("Mask coverage mismatch")
                xy = (col*size,row*size)
                sheet.paste(beauty,xy)
                for slot,image in by_family["slots"].items():
                    masks[slot].paste(image,xy)
        if actual_count != count:
            raise ValueError("Frame count mismatch")
        entry = {"frameCount":count,"frameDurationMs":duration,"loop":loop,
                 "formats":{},"masks":{}}
        for key,image in (("rgba8888",sheet),("rgb565",rgb565(sheet)),("indexed256",indexed256(sheet))):
            path = folder/(key+".png")
            image.save(path, optimize=True)
            with Image.open(path) as decoded:
                measured = metrics(sheet,decoded)
                measured["mode"] = decoded.mode
            measured.update({"file":f"{name}/{path.name}","bytes":path.stat().st_size,
                             "withinBudget":path.stat().st_size<=BUDGET})
            totals[key] += measured["bytes"]
            entry["formats"][key] = measured
        for slot,image in masks.items():
            path = folder/("mask_"+slot+".png")
            image.save(path,optimize=True)
            entry["masks"][slot] = f"{name}/{path.name}"
        result["actions"][name] = entry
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
