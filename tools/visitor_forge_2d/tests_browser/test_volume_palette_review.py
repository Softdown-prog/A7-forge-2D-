"""A real side-by-side color comparison artifact; no synthetic mockup."""
import json
from pathlib import Path

from PIL import Image, ImageDraw
from visitor_forge_2d.volume_materials import ShadowMap, settings
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render

ROOT = Path(__file__).resolve().parents[1]


def test_palette_review():
    size = 112
    board = Image.new("RGB", (size*4, (size+20)*2), (82,100,84))
    draw = ImageDraw.Draw(board)
    for row, version in enumerate((2,3)):
        recipe = json.loads((ROOT / f"examples/volumetric_skeleton_pirate_{version:02}.json").read_text(encoding="utf-8"))
        triangles = mesh(recipe)
        # Geometry and world-space light are identical for all four directions.
        _, light, _, _, _, shadows = settings(recipe)
        shadow = ShadowMap(triangles, light) if shadows else None
        for col, direction in enumerate(DIRECTIONS):
            image = render(recipe, triangles, direction, size, shadow_map=shadow)
            assert image.getbbox()
            x, y = col*size, row*(size+20)
            board.paste(image, (x,y+20), image)
            draw.text((x+4,y+3), f"V{version} {direction}", fill="white")
    output = Path("out/browser-review/palette")
    output.mkdir(parents=True, exist_ok=True)
    board.resize((board.width*3,board.height*3), Image.Resampling.NEAREST).save(output/"v2-v3.png")
