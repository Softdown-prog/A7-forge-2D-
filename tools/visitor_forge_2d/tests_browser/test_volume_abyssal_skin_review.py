"""Four-direction rendered idle preview with the production flexible rig."""
import base64
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_animation_preview import export_clip
from visitor_forge_2d.volume_color_depth import rgb565
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"examples"
OUT=Path("out/browser-review/abyssal-v4-flexible-idle")
STEM="volumetric_abyssal_pirate_04"


def test_flexible_idle_preview():
    recipe=json.loads((ROOT/(STEM+".json")).read_text())
    clips=json.loads((ROOT/(STEM+".clips.json")).read_text())
    clip=next(c for c in clips if c["id"]=="idle")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    size=96
    report=export_clip(recipe,triangles,rig,clip,OUT,size)
    assert report["rowOrder"]==["south","east","north","west"]
    with Image.open(OUT/"spritesheet.png") as sheet:
        reduced=rgb565(sheet)
        assert sheet.getchannel("A").tobytes()==reduced.getchannel("A").tobytes()
        assert sheet.size==(size*clip["frameCount"],size*4)
        reduced.save(OUT/"rgb565.png",optimize=True)
    assert (OUT/"rgb565.png").stat().st_size<=1_000_000
    url="data:image/png;base64,"+base64.b64encode((OUT/"rgb565.png").read_bytes()).decode()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in ("desktop","mobile"):
            context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":900,"height":650}}))
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#3a4346;color:white}canvas{width:100%;max-width:576px;image-rendering:pixelated}</style><h2>V4 flexible idle — four directions</h2><canvas id="view" width="192" height="192"></canvas>')
            dimensions=page.evaluate("""async ({url,size,count})=>{
                const image=new Image(); image.src=url; await image.decode();
                const ctx=document.querySelector('#view').getContext('2d');
                const draw=index=>{
                    ctx.clearRect(0,0,size*2,size*2);
                    for(let d=0;d<4;d++) ctx.drawImage(image,index*size,d*size,size,size,(d%2)*size,Math.floor(d/2)*size,size,size);
                };
                draw(Math.floor(count/2));
                return [image.naturalWidth,image.naturalHeight];
            }""",{"url":url,"size":size,"count":clip["frameCount"]})
            assert dimensions==[size*clip["frameCount"],size*4] and not errors
            page.screenshot(path=str(OUT/(device+".png")))
            context.close()
        browser.close()
