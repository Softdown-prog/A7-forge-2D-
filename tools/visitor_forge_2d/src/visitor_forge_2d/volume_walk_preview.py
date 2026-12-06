"""Render the pirate walking pilot with the native CPU renderer."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image

from .volume_pirate_walk import walk_frames
from .volumetric import DIRECTIONS, render
from .volume_materials import settings, ShadowMap


def export_review_gifs(output, manifest):
    """Encode the actual CPU frames on an opaque review background.

    GIF cannot preserve partial alpha. Original PNGs remain untouched.
    Use nearest-neighbor enlargement to expose pixel-scale defects.
    """
    count = manifest["frameCount"]
    size = manifest["size"]
    durations = [130 if index % 2 else 120 for index in range(count)]
    frames = {}
    names = {}
    for direction, paths in manifest["directions"].items():
        frames[direction] = []
        for filename in paths:
            with Image.open(output / filename) as source:
                background = Image.new("RGBA", (size, size), (82, 100, 84, 255))
                background.alpha_composite(source.convert("RGBA"))
                frames[direction].append(background.convert("RGB"))
        names[direction] = f"walk-{direction}.gif"

    def save(sequence, filename):
        enlarged = [frame.resize((frame.width * 3, frame.height * 3),
                                  Image.Resampling.NEAREST) for frame in sequence]
        enlarged[0].save(output / filename, save_all=True,
                         append_images=enlarged[1:], duration=durations,
                         loop=0, disposal=2, optimize=False)

    for direction, sequence in frames.items():
        save(sequence, names[direction])
    overview = []
    order = ("south", "east", "north", "west")
    for index in range(count):
        canvas = Image.new("RGB", (size * 2, size * 2), (82, 100, 84))
        for position, direction in enumerate(order):
            canvas.paste(frames[direction][index],
                         ((position % 2) * size, (position // 2) * size))
        overview.append(canvas)
    save(overview, "walk-overview.gif")
    return {"directions": names, "overview": "walk-overview.gif",
            "overviewOrder": list(order), "scale": 3,
            "background": "#526454", "frameDurationsMs": durations}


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
    manifest["reviewGifs"] = export_review_gifs(output, manifest)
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
