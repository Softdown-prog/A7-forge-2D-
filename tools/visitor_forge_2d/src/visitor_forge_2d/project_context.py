"""Native-pixel placement mockups on a caller-supplied project capture."""
import math
from pathlib import Path
import shutil

from PIL import Image


def add_arguments(parser):
    parser.add_argument("--context-background", type=Path)
    parser.add_argument("--context-origin", type=int, nargs=2, metavar=("X", "Y"))
    parser.add_argument("--context-source", help="Capture provenance, zoom and scene")


def from_arguments(args):
    values = (args.context_background, args.context_origin, args.context_source)
    if all(v is None for v in values):
        return None
    if any(v is None for v in values) or not values[2].strip():
        raise ValueError("Context requires background, origin X Y and source description")
    return values


def build(output, asset, report, actions, views, context, record):
    background, origin, source = context
    if (not isinstance(source, str) or not source.strip() or len(source) > 1000
            or not isinstance(origin, (list, tuple)) or len(origin) != 2
            or any(type(v) is not int for v in origin)):
        raise ValueError("Invalid context provenance or ground origin")
    background = Path(background)
    # Copy only a bounded PNG. No remote fetching or inferred game camera.
    with Image.open(background) as im:
        if im.format != "PNG" or not all(1 <= n <= 2048 for n in im.size):
            raise ValueError("Context background must be PNG, at most 2048 px per side")
        im.verify()
    evidence = "evidence/context-background.png"
    shutil.copyfile(background, output / evidence)
    record(evidence, "supplied-context-background")
    size = report["scale"]["size"]
    directions = report["rowOrder"]
    anchors = report["scale"]["groundOriginPx"]
    clip = report["referenceClip"] if actions else None
    if clip is not None and clip not in actions:
        raise ValueError("Missing reference animation")
    placements = []
    with Image.open(output / evidence) as im:
        base = im.convert("RGBA")
    try:
        width, height = base.size
        if not (0 <= origin[0] < width and 0 <= origin[1] < height):
            raise ValueError("Context origin is outside background")
        cols = min(2, len(directions))
        rows = math.ceil(len(directions) / cols)
        with Image.new("RGBA", (cols*width, rows*height)) as board:
            atlas = Image.open(output / actions[clip]["atlas"]) if clip is not None else None
            try:
                for row, direction in enumerate(directions):
                    if atlas is None:
                        with Image.open(views[row]) as sprite:
                            frame = sprite.convert("RGBA")
                    else:
                        frame = atlas.crop((0, row*size, size, (row+1)*size)).convert("RGBA")
                    with frame:
                        anchor = anchors[direction]
                        if len(anchor) != 2 or not all(math.isfinite(v) for v in anchor):
                            raise ValueError("Invalid sprite ground origin")
                        x, y = (round(origin[i] - anchor[i]) for i in range(2))
                        bounds = frame.getchannel("A").getbbox()
                        if not bounds or (x+bounds[0] < 0 or y+bounds[1] < 0
                                          or x+bounds[2] > width or y+bounds[3] > height):
                            raise ValueError("Context would clip visible sprite: " + direction)
                        with base.copy() as panel:
                            with frame.crop(bounds) as visible:
                                panel.alpha_composite(visible, (x+bounds[0], y+bounds[1]))
                            col, line = row % cols, row // cols
                            board.paste(panel, (col*width, line*height))
                        placements.append({"direction": direction, "panel": [col, line],
                                           "frameTopLeftPx": [x, y],
                                           "spriteGroundOriginPx": anchor})
            finally:
                if atlas is not None:
                    atlas.close()
            name = "review/" + asset + "_4dir_context.png"
            board.save(output / name, optimize=True)
        record(name, "context-composite-not-runtime")
    finally:
        base.close()
    return {"kind": "native-pixel-composite", "runtimeCapture": False,
            "sourceDescription": source, "background": evidence, "board": name,
            "backgroundSizePx": [width, height], "groundOriginPx": list(origin),
            "scaleFactor": 1, "clip": clip, "frame": 0 if clip else None,
            "placements": placements}
