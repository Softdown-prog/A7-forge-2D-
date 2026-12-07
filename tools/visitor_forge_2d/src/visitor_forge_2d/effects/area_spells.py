"""Independent CPU rasterizer for one-shot ground-centered magical effects."""
import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image

from .export import export

CONTRACT = "A7_AREA_SPELL_V1"
KINDS = ("fire", "frost", "arcane")
FIELDS = {"contract", "assetId", "kind", "size", "frameCount",
          "frameDurationMs", "radius", "groundAspect", "baseColor", "accentColor"}


def validate(recipe):
    if not isinstance(recipe, dict) or set(recipe) != FIELDS or recipe["contract"] != CONTRACT:
        raise ValueError("Invalid area spell contract")
    name = recipe["assetId"]
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", name):
        raise ValueError("Invalid assetId")
    if recipe["kind"] not in KINDS:
        raise ValueError("Unsupported area spell")
    for key, low, high in (("size", 48, 128), ("frameCount", 6, 16),
                           ("frameDurationMs", 20, 250)):
        value = recipe[key]
        if type(value) is not int or not low <= value <= high:
            raise ValueError("Invalid " + key)
    for key, low, high in (("radius", .35, .82), ("groundAspect", .45, .85)):
        value = recipe[key]
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError("Invalid " + key)
    for key in ("baseColor", "accentColor"):
        value = recipe[key]
        if not isinstance(value, list) or len(value) != 3 or any(
                type(c) is not int or not 0 <= c <= 255 for c in value):
            raise ValueError("Invalid " + key)
    return recipe


def clamp(value):
    return max(0., min(1., value))


def band(distance, center, width):
    return clamp(1 - abs(distance-center)/width)


def fire(r, angle, t):
    front = .20 + .59*t
    tongues = .045*math.sin(11*angle+5*t) + .035*math.cos(17*angle-8*t)
    wave = band(r, front+tongues, .15)
    glow = .58*band(r, front, .25)
    sparks = band(r, front+.09, .095)*max(0., math.cos(19*angle-7*t))**12
    core = .50*clamp(1-r/(front+.02))*(1-t)
    return max(wave, glow, sparks*.9, core), max(wave**2, sparks)


def frost(r, angle, t):
    front = .13 + .68*t
    ring = band(r, front, .062)
    spokes = max(0., math.cos(6*angle+.24))**16
    branches = max(0., math.cos(12*angle+.48))**22
    extent = clamp((front+.07-r)/.11)
    crystals = max(spokes, .65*branches*band(r, front*.64, .19))*extent*clamp(r/.10)
    glow = .35*clamp(1-r/(front+.1))
    return max(ring*.75, crystals, glow), max(ring*.85, crystals**2)


def arcane(r, angle, t):
    front = .22 + .54*t
    outer = band(r, front, .055)
    inner = band(r, front*.58, .035)
    runes = band(r, front*.81, .075)*max(0., math.cos(12*angle+2*t))**10
    rays = band(r, front*.79, .14)*max(0., math.cos(4*angle-3*t))**18
    glow = .40*band(r, front*.72, .28)
    return max(outer, inner*.8, runes, rays*.75, glow), max(outer**2, runes, rays)


PATTERNS = {"fire": fire, "frost": frost, "arcane": arcane}


def render(recipe, direction, frame):
    validate(recipe)
    count, size = recipe["frameCount"], recipe["size"]
    if direction != "center" or type(frame) is not int or not 0 <= frame < count:
        raise ValueError("Invalid direction or frame")
    image = Image.new("RGBA", (size, size))
    # Explicit empty endpoints allow the game to play the effect once, then clear it.
    if frame in (0, count-1):
        return image
    t = frame/(count-1)
    envelope = math.sin(math.pi*t)**.7
    radius, aspect = recipe["radius"], recipe["groundAspect"]
    pattern = PATTERNS[recipe["kind"]]
    base, accent = recipe["baseColor"], recipe["accentColor"]
    pixels = []
    for j in range(size):
        y = (j+.5-size/2)*2/(size*radius*aspect)
        for i in range(size):
            x = (i+.5-size/2)*2/(size*radius)
            r = math.hypot(x, y)
            if r >= 1:
                pixels.append((0, 0, 0, 0))
                continue
            a, light = pattern(r, math.atan2(y, x), t)
            a = round(255*clamp(a*envelope*clamp((1-r)/.08)))
            if not a:
                pixels.append((0, 0, 0, 0))
                continue
            light = clamp(light)
            rgb = tuple(round(b+(c-b)*light) for b, c in zip(base, accent))
            pixels.append((*rgb, a))
    image.putdata(pixels)
    return image


def run(recipe, output):
    validate(recipe)
    manifest = export(recipe, render, output, directions=("center",))
    manifest.update({"loop": False, "anchor": "groundCenter",
                     "groundAspect": recipe["groundAspect"], "radius": recipe["radius"]})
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
