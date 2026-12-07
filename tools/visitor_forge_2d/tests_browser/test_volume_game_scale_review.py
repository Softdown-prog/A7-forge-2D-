"""Measure the V4 reference at native 96 px and fit all animated poses."""
import base64
from itertools import chain
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_animation import clip_frames
from visitor_forge_2d.volume_game_scale import plan_scale
from visitor_forge_2d.volume_materials import ShadowMap, settings
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render

ROOT = Path(__file__).resolve().parents[1]/"examples"
STEM = "volumetric_abyssal_pirate_04"
OUT = Path("out/browser-review/abyssal-v4-game-scale")


def test_v4_native_scale():
    recipe = json.loads((ROOT/(STEM+".json")).read_text())
    clips = json.loads((ROOT/(STEM+".clips.json")).read_text())
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    idle = next(c for c in clips if c["id"] == "idle")
    reference = next(clip_frames(triangles, rig, idle))
    poses = chain.from_iterable(clip_frames(triangles, rig, c) for c in clips)
    plan = plan_scale(recipe["camera"], reference, poses, 96)
    adjusted = {**recipe,"camera":plan["camera"]}
    size = plan["size"]
    OUT.mkdir(parents=True,exist_ok=True)
    _,light,_,_,_,shadows = settings(recipe)
    shadow = ShadowMap(reference,light) if shadows else None
    urls, heights = [], {}
    for direction in DIRECTIONS:
        im = render(adjusted,reference,direction,size,shadow_map=shadow)
        box = im.getbbox()
        assert box and min(box[0],box[1],size-box[2],size-box[3]) >= 3
        heights[direction] = box[3]-box[1]
        path = OUT/(direction+".png")
        im.save(path)
        urls.append("data:image/png;base64,"+base64.b64encode(path.read_bytes()).decode())
    assert abs(heights["south"]-96)<=3
    plan.update({"actualRestHeightsPx":heights,"artApproved":False,"runtimePromotion":False})
    (OUT/"scale.json").write_text(json.dumps(plan,indent=2)+"\n")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for device in ("desktop","mobile"):
            context = browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile"
                                             else {"viewport":{"width":1000,"height":800}}))
            page = context.new_page()
            errors = []
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#526454;color:white;margin:8px}canvas{image-rendering:pixelated}</style><h2>V4 — 96 px reference, native scale</h2><canvas></canvas>')
            result = page.evaluate("""async ({urls,size,columns})=>{
                const canvas=document.querySelector('canvas');
                canvas.width=size*columns;canvas.height=size*Math.ceil(urls.length/columns);
                const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;
                for(const [i,url] of urls.entries()){
                    const im=new Image();im.src=url;await im.decode();
                    if(im.naturalWidth!==size||im.naturalHeight!==size)throw Error('size mismatch');
                    ctx.drawImage(im,(i%columns)*size,Math.floor(i/columns)*size);
                }
                return {cssWidth:canvas.getBoundingClientRect().width,width:canvas.width};
            }""",{"urls":urls,"size":size,"columns":1 if device=="mobile" else 2})
            assert result["cssWidth"]==result["width"] and not errors
            page.screenshot(path=str(OUT/(device+".png")),full_page=True)
            context.close()
        browser.close()
