"""Optional offline Canvas2D pilots; Chromium via Playwright, not game runtime."""
import argparse
import base64
from io import BytesIO
import json
from importlib.resources import files
from pathlib import Path

from PIL import Image

from . import area_spells, projectiles
from .export import DIRECTIONS, export

SCRIPTS = ("canvas_common.js", "canvas_arrow.js", "canvas_frost.js",
           "canvas_shot.js", "canvas_orb.js")


def validate(recipe):
    if not isinstance(recipe, dict):
        raise ValueError("Expected effect recipe")
    if recipe.get("contract") == projectiles.CONTRACT and recipe.get("kind") in projectiles.KINDS:
        projectiles.validate(recipe)
        return DIRECTIONS
    if recipe.get("contract") == area_spells.CONTRACT and recipe.get("kind") == "frost":
        area_spells.validate(recipe)
        return ("center",)
    raise ValueError("Canvas2D pilot supports projectiles and frost only")


def install_renderer(page):
    for script in SCRIPTS:
        page.add_script_tag(content=files(__package__).joinpath(script).read_text(encoding="utf-8"))


def frame(page, recipe, direction, index):
    directions = validate(recipe)
    if direction not in directions or type(index) is not int or not 0 <= index < recipe["frameCount"]:
        raise ValueError("Invalid direction or frame")
    url = page.evaluate(
        "([r,d,i])=>window.A7CanvasDetail.frame(r,d,i)", [recipe, direction, index])
    prefix = "data:image/png;base64,"
    if not url.startswith(prefix):
        raise ValueError("Expected PNG data URL")
    with Image.open(BytesIO(base64.b64decode(url[len(prefix):], validate=True))) as image:
        return image.convert("RGBA")


def run(recipe, output):
    directions = validate(recipe)
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise RuntimeError("Install the optional canvas dependency and Chromium") from error
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page()
            install_renderer(page)
            manifest = export(recipe, lambda r,d,i:frame(page,r,d,i), output, directions)
        finally:
            browser.close()
    manifest.update({"renderer":"A7_CANVAS_DETAIL_V1","supersample":4,
                     "loop":recipe["contract"]==projectiles.CONTRACT,
                     "anchor":"projectileCenter" if recipe["contract"]==projectiles.CONTRACT else "groundCenter"})
    if recipe["kind"] == "frost":
        manifest.update({"radius":recipe["radius"],"groundAspect":recipe["groundAspect"]})
    (output/"effect.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(json.loads(args.recipe.read_text(encoding="utf-8")),args.output),indent=2))


if __name__ == "__main__":
    main()
