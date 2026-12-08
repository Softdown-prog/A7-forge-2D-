"""Opt-in material variant batches and RGB565 review with intact alpha."""
import argparse
import copy
import json
import re
from pathlib import Path

from PIL import Image

from .volume_color_depth import rgb565 as rgb565_preview

from .volume_masks import run as export_masks, validate_spec
from .volume_validation import validate_recipe

CONTRACT = "A7_VOLUME_COLOR_BATCH_V1"
PNG_LIMIT = 1_000_000


def prepare_variants(recipe, batch):
    validate_recipe(recipe)
    if (not isinstance(batch, dict) or set(batch) != {"contract", "variants"}
            or batch["contract"] != CONTRACT):
        raise ValueError("Invalid color batch contract")
    variants = batch["variants"]
    if not isinstance(variants, dict) or not 1 <= len(variants) <= 16:
        raise ValueError("Expected 1..16 variants")
    prepared = {}
    for name, colors in variants.items():
        if (not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", name)
                or name in {"con", "prn", "aux", "nul"}
                or re.fullmatch(r"(com|lpt)[1-9]", name)):
            raise ValueError("Invalid variant identifier")
        if not isinstance(colors, dict) or set(colors) - set(recipe["materials"]):
            raise ValueError("Unknown material in variant")
        variant = copy.deepcopy(recipe)
        for material, rgb in colors.items():
            if (not isinstance(rgb, list) or len(rgb) != 3
                    or any(type(v) is not int or not 0 <= v <= 255 for v in rgb)):
                raise ValueError("Expected RGB byte triplet")
            variant["materials"][material] = list(rgb)
        validate_recipe(variant)
        prepared[name] = variant
    return prepared


def run(recipe, spec, batch, output, size=112):
    """Render each recipe with existing depth masks; no source asset mutation."""
    variants = prepare_variants(recipe, batch)
    validate_spec(recipe, spec)
    if type(size) is not int or not 32 <= size <= 256:
        raise ValueError("Expected size 32..256")
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"contract": CONTRACT, "size": size, "pngLimitBytes": PNG_LIMIT,
                "format": "RGBA8 PNG; optional RGB565-quantized RGB with alpha8",
                "variants": {}, "artApproved": False, "runtimePromotion": False}
    for name, variant in variants.items():
        folder = output / name
        masks = export_masks(variant, spec, folder, size)
        (folder / "recipe.json").write_text(json.dumps(variant, indent=2) + "\n", encoding="utf-8")
        entry = {"recipe": f"{name}/recipe.json", "masks": f"{name}/masks.json",
                 "directions": {}}
        for direction, view in masks["directions"].items():
            source = folder / view["beauty"]
            preview = source.with_name("rgb565.png")
            with Image.open(source) as image:
                rgb565_preview(image).save(preview, optimize=True)
            entry["directions"][direction] = {
                "rgba": source.relative_to(output).as_posix(),
                "rgb565": preview.relative_to(output).as_posix(),
                "rgbaBytes": source.stat().st_size, "rgb565Bytes": preview.stat().st_size}
        for png in folder.rglob("*.png"):
            if png.stat().st_size > PNG_LIMIT:
                raise ValueError(f"PNG exceeds asset ceiling: {png.name}")
        manifest["variants"][name] = entry
    (output / "color_batch.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def run_animated(recipe, clips, spec, batch, output, size=112):
    """Independent color recipes and verified mask alignment."""
    from .volume_color_qa import run as export_animations
    from hashlib import sha256
    variants = prepare_variants(recipe, batch)
    validate_spec(recipe, spec)
    if type(size) is not int or not 32 <= size <= 256:
        raise ValueError("Expected size 32..256")
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    result = {"contract":"A7_VOLUME_ANIMATED_COLOR_BATCH_V1","size":size,
              "budgetBytes":PNG_LIMIT,"variants":{},"artApproved":False,
              "runtimePromotion":False}
    reference = None
    for name, variant in variants.items():
        folder = output/name
        manifest = export_animations(variant, clips, spec, folder, size,
                                     formats=("rgba8888","rgb565"))
        (folder/"recipe.json").write_text(json.dumps(variant,indent=2)+"\n",encoding="utf-8")
        paths = [path for entry in manifest["actions"].values()
                 for path in [entry["partIds"]] + [p for family in entry["maskFamilies"].values()
                                                    for p in family.values()]]
        current = {path:sha256((folder/path).read_bytes()).hexdigest() for path in paths}
        if reference is None:
            reference = current
        elif current != reference:
            raise ValueError("Color variant changed animated mask ownership")
        if any(not fmt["withinBudget"] for action in manifest["actions"].values()
               for fmt in action["formats"].values()):
            raise ValueError("Animation sheet exceeds asset ceiling")
        result["variants"][name] = {"recipe":f"{name}/recipe.json",
                                   "manifest":f"{name}/color-qa.json",
                                   "totalSheetBytes":manifest["totalSheetBytes"],
                                   "withinCombinedBudget":manifest["withinCombinedBudget"],
                                   "maskBytes":sum(a["maskBytes"] for a in manifest["actions"].values())}
    (output/"animated_color_batch.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("recipe", "spec", "batch", "output"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--size", type=int, default=112)
    parser.add_argument("--clips", type=Path, help="Export animated rather than static variants")
    args = parser.parse_args()
    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))
    recipe, spec, batch = read(args.recipe), read(args.spec), read(args.batch)
    result = (run_animated(recipe, read(args.clips), spec, batch, args.output, args.size)
              if args.clips else run(recipe, spec, batch, args.output, args.size))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
