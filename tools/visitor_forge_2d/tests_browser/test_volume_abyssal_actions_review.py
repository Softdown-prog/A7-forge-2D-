"""Render and decode the three new V4 actions in four directions."""
import base64
import json
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_animation import clip_frames
from visitor_forge_2d.volume_animation_preview import export_clip
from visitor_forge_2d.volume_materials import ShadowMap, settings
from visitor_forge_2d.volume_color_depth import rgb565
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render

ROOT=Path(__file__).resolve().parents[1]/"examples"
OUT=Path("out/browser-review/abyssal-v4-new-actions")
STEM="volumetric_abyssal_pirate_04"


def test_new_actions_review():
    recipe=json.loads((ROOT/(STEM+".json")).read_text())
    clips=json.loads((ROOT/(STEM+".clips.json")).read_text())
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    selected=[c for c in clips if c["id"] in ("run","interact","get_hit")]
    assert len(selected)==3
    OUT.mkdir(parents=True,exist_ok=True)
    size=96
    entries=[]
    metrics={}
    for clip in selected:
        name,count=clip["id"],clip["frameCount"]
        folder=OUT/name
        report=export_clip(recipe,triangles,rig,clip,folder,size)
        assert report["rowOrder"]==["south","east","north","west"]
        with Image.open(folder/"spritesheet.png") as sheet:
            reduced=rgb565(sheet)
            assert reduced.getchannel("A").tobytes()==sheet.getchannel("A").tobytes()
        for row in range(4):
            frames=[]
            for col in range(count):
                tile=reduced.crop((col*size,row*size,(col+1)*size,(row+1)*size))
                bounds=tile.getchannel("A").getbbox()
                assert bounds and 0<bounds[0]<bounds[2]<size and 0<bounds[1]<bounds[3]<size
                frames.append(tile.tobytes())
            assert len(set(frames))>=3
        path=folder/"rgb565.png"
        reduced.save(path,optimize=True)
        metrics[name]={"rgb565Bytes":path.stat().st_size,
                       "rgbaBytes":(folder/"spritesheet.png").stat().st_size}
        assert metrics[name]["rgb565Bytes"]<=1_000_000
        if name=="run":
            # Compare identical poses with and without lift; no per-frame crop
            # or recentering may erase the vertical motion in the final atlas.
            grounded=list(clip_frames(triangles,rig,
                                      {k:v for k,v in clip.items() if k!="airPhases"}))
            _,light,_,_,_,shadows=settings(recipe)
            expected=.18*size/recipe["camera"]["span"]*math.cos(math.radians(recipe["camera"]["elevation"]))
            measured={}
            for col in (3,7):
                posed=grounded[col]
                shadow=ShadowMap(posed,light) if shadows else None
                measured[str(col)]={}
                for row,direction in enumerate(DIRECTIONS):
                    baseline=render(recipe,posed,direction,size,shadow_map=shadow).getbbox()
                    tile=reduced.crop((col*size,row*size,(col+1)*size,(row+1)*size))
                    airborne=tile.getbbox()
                    shift=[baseline[1]-airborne[1],baseline[3]-airborne[3]]
                    assert all(abs(v-expected)<=1.5 for v in shift), (direction,col,shift)
                    measured[str(col)][direction]=shift
            metrics[name]["airborneShiftPx"]=measured
        entries.append({"name":name,"count":count,"url":"data:image/png;base64,"+
                        base64.b64encode(path.read_bytes()).decode()})
    (OUT/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in ("desktop","mobile"):
            options=pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":900,"height":850}}
            context=browser.new_context(**options)
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#3a4346;color:white}canvas{width:100%;max-width:768px;image-rendering:pixelated}</style><h2>Run / Interact / Get hit</h2><canvas width="384" height="288"></canvas>')
            result=page.evaluate("""async ({entries,size})=>{
                const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
                const output=[];
                for(let row=0;row<entries.length;row++){
                    const e=entries[row],im=new Image();im.src=e.url;await im.decode();
                    const seen=new Set();
                    const draw=i=>{
                        ctx.clearRect(0,row*size,size*4,size);
                        for(let d=0;d<4;d++)ctx.drawImage(im,i*size,d*size,size,size,d*size,row*size,size,size);
                    };
                    for(let i=0;i<e.count;i++){draw(i);seen.add(canvas.toDataURL());}
                    draw(e.name==='run'?3:Math.floor(e.count/2));
                    output.push({width:im.naturalWidth,height:im.naturalHeight,distinct:seen.size});
                }
                return output;
            }""",{"entries":entries,"size":size})
            for entry,actual in zip(entries,result,strict=True):
                assert actual["width"]==entry["count"]*size
                assert actual["height"]==4*size and actual["distinct"]>=3
            assert not errors
            page.screenshot(path=str(OUT/(device+".png")))
            context.close()
        browser.close()
