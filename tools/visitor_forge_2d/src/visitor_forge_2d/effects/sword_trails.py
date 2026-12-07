"""Independent procedural sword trails for 2D game sprites."""
import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image

from .export import DIRECTIONS, export

CONTRACT = "A7_SWORD_TRAIL_V1"
KINDS = ("steel", "fire", "energy")
FIELDS = {"contract", "assetId", "kind", "size", "frameCount",
          "frameDurationMs", "radius", "thickness", "sweepDegrees",
          "trailFraction", "clockwise", "baseColor", "accentColor"}


def validate(recipe):
    if not isinstance(recipe, dict) or set(recipe) != FIELDS or recipe["contract"] != CONTRACT:
        raise ValueError("Invalid sword trail contract")
    name = recipe["assetId"]
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", name):
        raise ValueError("Invalid assetId")
    if recipe["kind"] not in KINDS:
        raise ValueError("Unsupported sword trail")
    for key, low, high in (("size", 48, 128), ("frameCount", 6, 16),
                           ("frameDurationMs", 20, 250), ("sweepDegrees", 45, 160)):
        value = recipe[key]
        if type(value) is not int or not low <= value <= high:
            raise ValueError("Invalid " + key)
    for key, low, high in (("radius", .40, .72), ("thickness", .06, .20),
                           ("trailFraction", .25, .85)):
        value = recipe[key]
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError("Invalid " + key)
    if type(recipe["clockwise"]) is not bool:
        raise ValueError("Invalid clockwise")
    for key in ("baseColor", "accentColor"):
        value = recipe[key]
        if not isinstance(value, list) or len(value) != 3 or any(
                type(c) is not int or not 0 <= c <= 255 for c in value):
            raise ValueError("Invalid " + key)
    return recipe


def clamp(value):
    return max(0., min(1., value))


def profile(kind, radial, age, t):
    """Return opacity and highlight across the ribbon, including a soft edge."""
    edge = clamp(1-abs(radial))
    outer = clamp(1-abs(radial-.57)/.38)
    if kind == "steel":
        return max(edge*.78, outer), max(edge*.45, outer)
    if kind == "fire":
        flicker = .70+.30*math.sin(27*age+7*radial-8*t)**2
        return max(edge**.7*flicker, outer*.85), max(edge**3, outer*.9)
    inner = clamp(1-abs(radial+.42)/.24)
    pulse = .77+.23*math.cos(22*age-9*t)**2
    return max(edge*.65, outer, inner*.74)*pulse, max(outer, inner*.8)


def render(recipe, direction, frame):
    validate(recipe)
    count, size = recipe["frameCount"], recipe["size"]
    if direction not in DIRECTIONS or type(frame) is not int or not 0 <= frame < count:
        raise ValueError("Invalid direction or frame")
    image = Image.new("RGBA", (size, size))
    if frame in (0, count-1):
        return image
    t = frame/(count-1)
    envelope = math.sin(math.pi*t)**.65
    sweep = math.radians(recipe["sweepDegrees"])
    # Coordinates: screen x right, y down; increasing angle is clockwise.
    sign = 1 if recipe["clockwise"] else -1
    facing = DIRECTIONS.index(direction)*math.pi/4
    head = -sweep/2+sweep*t
    length = min(sweep*t, sweep*recipe["trailFraction"])
    radius, thickness = recipe["radius"], recipe["thickness"]
    base, accent = recipe["baseColor"], recipe["accentColor"]
    pixels = []
    for j in range(size):
        y = (j+.5-size/2)*2/size
        for i in range(size):
            x = (i+.5-size/2)*2/size
            r = math.hypot(x, y)
            if abs(r-radius) >= thickness:
                pixels.append((0, 0, 0, 0))
                continue
            local = math.atan2(y, x)-facing
            relative = sign*math.atan2(math.sin(local), math.cos(local))
            age = (head-relative)/length
            if not 0 < age < 1:
                pixels.append((0, 0, 0, 0))
                continue
            # Taper both ends without changing the pivot or facing.
            taper = math.sin(math.pi*age)**.45
            width = thickness*(.35+.65*taper)
            radial = (r-radius)/width
            opacity, light = profile(recipe["kind"], radial, age, t)
            alpha = round(255*clamp(opacity*envelope*taper*(1-.45*age)))
            if not alpha:
                pixels.append((0, 0, 0, 0))
                continue
            rgb = tuple(round(b+(a-b)*clamp(light)) for b, a in zip(base, accent))
            pixels.append((*rgb, alpha))
    image.putdata(pixels)
    return image


def run(recipe, output):
    validate(recipe)
    manifest = export(recipe, render, output)
    manifest.update({"loop": False, "anchor": "actorCenter",
                     "clockwise": recipe["clockwise"], "sweepDegrees": recipe["sweepDegrees"]})
    (Path(output)/"effect.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(json.loads(args.recipe.read_text(encoding="utf-8")), args.output), indent=2))


if __name__ == "__main__":
    main()
