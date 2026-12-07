"""Semantic, depth-aware procedural masks; no Blender or color-key dependency."""
import argparse
import json
from pathlib import Path

from PIL import Image

from .volume_materials import settings, ShadowMap
from .volume_validation import fields, obj, array, fail, validate_recipe
from .volumetric import DIRECTIONS, mesh, render

CONTRACT = "A7_VOLUME_MASKS_V1"


def validate_masks(recipe, definition):
    validate_recipe(recipe)
    data = fields(definition, "masks", {"contract", "assetId", "regions", "slots"}, set())
    if data["contract"] != CONTRACT:
        fail("masks.contract", "Unsupported mask contract")
    if not recipe.get("assetId") or data["assetId"] != recipe["assetId"]:
        fail("masks.assetId", "Must match the recipe assetId")
    ids = {p["id"] for p in recipe["parts"]}
    for kind in ("regions", "slots"):
        partition = obj(data[kind], "masks."+kind)
        if not 1 <= len(partition) <= 64:
            fail("masks."+kind, "Expected 1..64 groups")
        seen = set()
        for group, parts in partition.items():
            path = f"masks.{kind}.{group}"
            if not isinstance(group, str) or not group.isascii() or not group.isidentifier():
                fail(path, "Expected ASCII identifier")
            for part in array(parts, path, 1, 256):
                if not isinstance(part, str) or part not in ids:
                    fail(path, "Unknown part")
                if part in seen:
                    fail(path, "Duplicate part in partition")
                seen.add(part)
        if seen != ids:
            fail("masks."+kind, "Every recipe part must be assigned exactly once")
    return data


def mask_index(recipe, definition):
    """Stable IDs follow recipe order; 0 is background, 1..256 are objects."""
    validate_masks(recipe, definition)
    index = {p["id"]: i+1 for i,p in enumerate(recipe["parts"])}
    groups = {kind: {name: [index[p] for p in members]
                     for name,members in definition[kind].items()}
              for kind in ("regions", "slots")}
    groups["materials"] = {}
    for part in recipe["parts"]:
        groups["materials"].setdefault(part["material"], []).append(index[part["id"]])
    # Existing identifiers can be Unicode, but material names are never used
    # as paths directly: the numbered filenames below are portable.
    return index, groups


def export_view(recipe, triangles, direction, size, index, groups, output, shadow_map=None):
    """Works on bind or posed triangles with the same part identities."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    beauty, owners = render(recipe, triangles, direction, size, shadow_map=shadow_map,
                            with_part_ids=True)
    beauty.save(output/"beauty.png")
    packed = Image.new("RGB", (size, size))
    packed.putdata([(i & 255, i >> 8, 0) for i in owners])
    packed.save(output/"part_ids.png")
    files = {}
    for kind, partition in groups.items():
        files[kind] = {}
        for n, (name, members) in enumerate(sorted(partition.items())):
            selected = set(members)
            filename = f"{kind}_{n:03}.png"
            image = Image.frombytes("L", (size,size), bytes(255 if i in selected else 0 for i in owners))
            image.save(output/filename)
            files[kind][name] = filename
    return {"beauty": "beauty.png", "partIds": "part_ids.png", "masks": files}


def run(recipe, definition, output, size=112):
    if type(size) is not int or not 32 <= size <= 256:
        raise ValueError("Expected size 32..256")
    index, groups = mask_index(recipe, definition)
    triangles = mesh(recipe)
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    _, light, _, _, _, shadows = settings(recipe)
    shadow = ShadowMap(triangles, light) if shadows else None
    views = {d: export_view(recipe, triangles, d, size, index, groups, output/d, shadow)
             for d in DIRECTIONS}
    result = {"contract": CONTRACT, "assetId": recipe["assetId"], "size": size,
              "supersample": 1, "partIds": index, "groups": groups,
              "idEncoding": "RGB8: R + 256*G; B=0; background=0",
              "maskEncoding": "L8: 0=outside; 255=visible",
              "objectNames": {p: p for p in index},
              "views": views, "artApproved": False, "runtimePromotion": False}
    (output/"masks.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True, type=Path)
    parser.add_argument("--masks", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--size", type=int, default=112)
    args = parser.parse_args()
    recipe = json.loads(args.recipe.read_text(encoding="utf-8"))
    definition = json.loads(args.masks.read_text(encoding="utf-8"))
    print(json.dumps(run(recipe, definition, args.output, args.size), indent=2))


if __name__ == "__main__":
    main()
