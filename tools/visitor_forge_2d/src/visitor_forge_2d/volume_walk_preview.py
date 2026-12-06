"""Render the pirate walking pilot with the native CPU renderer."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

from .volume_pirate_walk import walk_frames
from .volumetric import DIRECTIONS, render
from .volume_materials import settings, ShadowMap


def run(recipe, output, size=112, count=8):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    directions = {direction: [] for direction in DIRECTIONS}
    _, light, _, _, _, shadows = settings(recipe)
    for index, triangles in enumerate(walk_frames(recipe, count)):
        shadow = ShadowMap(triangles, light) if shadows else None
        for direction in DIRECTIONS:
            filename = f"{direction}_{index:02}.png"
            image = render(recipe, triangles, direction, size, shadow_map=shadow)
            image.save(output / filename)
            directions[direction].append(filename)
    manifest = {"contract": "A7_WALK_PREVIEW_V1", "size": size, "frameCount": count,
                "fps": 8, "directions": directions, "artApproved": False,
                "runtimePromotion": False}
    (output / "walk.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--review", type=Path, help="Optional review HTML to copy as index.html")
    parser.add_argument("--size", type=int, default=112)
    parser.add_argument("--count", type=int, default=8)
    args = parser.parse_args()
    run(json.loads(args.recipe.read_text(encoding="utf-8")), args.output, args.size, args.count)
    if args.review:
        copyfile(args.review, args.output / "index.html")


if __name__ == "__main__":
    main()
