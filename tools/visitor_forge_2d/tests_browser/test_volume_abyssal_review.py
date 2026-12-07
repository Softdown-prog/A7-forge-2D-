"""Generate real V3 / material-study / V4 anatomy comparisons in CI."""
import base64
import json
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_color_depth import rgb565
from visitor_forge_2d.volume_materials import ShadowMap, settings
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render

ROOT=Path(__file__).resolve().parents[1]
OUT=Path("out/browser-review/abyssal-v4")


def test_anatomy_preview():
    size=112
    OUT.mkdir(parents=True,exist_ok=True)
    board=Image.new("RGB",(size*4,(size+20)*3),(58,67,70))
    draw=ImageDraw.Draw(board)
    names=("volumetric_skeleton_pirate_03","volumetric_abyssal_pirate_04_material_study",
           "volumetric_abyssal_pirate_04")
    for row,name in enumerate(names):
        recipe=json.loads((ROOT/"examples"/(name+".json")).read_text())
        triangles=mesh(recipe)
        # Geometry and world-space light are identical for all four directions.
        _, light, _, _, _, shadows = settings(recipe)
        shadow = ShadowMap(triangles, light) if shadows else None
        for col,direction in enumerate(DIRECTIONS):
            im=render(recipe,triangles,direction,size,supersample=2,shadow_map=shadow)
            reduced=rgb565(im)
            assert im.getchannel("A").tobytes()==reduced.getchannel("A").tobytes()
            x,y=col*size,row*(size+20)
            board.paste(reduced,(x,y+20),reduced)
            draw.text((x+3,y+3),f"{('V3','Study','V4')[row]} {direction}",fill="white")
            if row==2:
                reduced.save(OUT/(direction+".png"),optimize=True)
                assert (OUT/(direction+".png")).stat().st_size<1_000_000
    board.save(OUT/"comparison.png")
    url="data:image/png;base64,"+base64.b64encode((OUT/"comparison.png").read_bytes()).decode()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in ("desktop","mobile"):
            context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":900,"height":850}}))
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#3a4346;color:white;margin:8px}img{width:100%;max-width:896px;image-rendering:pixelated}</style><h2>V4 anatomy study</h2><img id="board">')
            dimensions=page.evaluate("""async url=>{
                const image=document.querySelector('#board');
                image.src=url;await image.decode();
                return [image.naturalWidth,image.naturalHeight];
            }""",url)
            assert dimensions==[size*4,(size+20)*3] and not errors
            page.screenshot(path=str(OUT/(device+".png")),full_page=True)
            context.close()
        browser.close()
