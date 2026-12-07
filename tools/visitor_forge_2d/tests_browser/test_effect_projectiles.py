"""Review independent game projectile sheets in Chromium desktop and mobile."""
import base64
import json
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright
from visitor_forge_2d.effects.projectiles import run

ROOT=Path(__file__).resolve().parents[1]
OUT=Path("out/browser-review/projectiles")


@pytest.fixture(scope="module")
def sheets():
    results=[]
    for kind in ("arrow","shot","orb"):
        spec=json.loads((ROOT/"examples"/("projectile_"+kind+".json")).read_text())
        folder=OUT/kind
        manifest=run(spec,folder)
        urls={key:"data:image/png;base64,"+base64.b64encode((folder/entry["file"]).read_bytes()).decode()
              for key,entry in manifest["formats"].items()}
        results.append((kind,manifest,urls))
    return results


@pytest.mark.parametrize("device",["desktop","mobile"])
def test_projectiles_in_browser(sheets,device):
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":1000,"height":800}}))
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#35463c;color:white;font:16px sans-serif}canvas{width:100%;max-width:768px;image-rendering:pixelated}</style><h2 id="title"></h2><canvas id="preview"></canvas>')
        for kind,m,urls in sheets:
            result=page.evaluate("""async ({kind,m,urls})=>{
                const imgs={};
                for(const [key,url] of Object.entries(urls)){
                    const im=new Image();im.src=url;await im.decode();imgs[key]=im;
                }
                const size=m.size, count=m.frameCount;
                const sheet=document.createElement('canvas');sheet.width=size*count;sheet.height=size*8;
                const ctx=sheet.getContext('2d',{willReadFrequently:true});
                const alpha=[];
                for(const im of Object.values(imgs)){
                    if(im.width!==sheet.width||im.height!==sheet.height)throw Error('sheet size');
                    ctx.clearRect(0,0,sheet.width,sheet.height);ctx.drawImage(im,0,0);
                    alpha.push(ctx.getImageData(0,0,sheet.width,sheet.height).data.filter((v,i)=>i%4===3));
                }
                if(!alpha[0].every((v,i)=>v===alpha[1][i]))throw Error('alpha mismatch');
                const canvas=document.querySelector('#preview');canvas.width=size*4;canvas.height=size*4;
                const draw=canvas.getContext('2d');draw.imageSmoothingEnabled=false;
                const seen=new Set();let start;
                await new Promise(resolve=>{
                    function tick(now){
                        if(start===undefined)start=now;
                        const frame=Math.min(count-1,Math.floor((now-start)/m.frameDurationMs));
                        seen.add(frame);draw.clearRect(0,0,canvas.width,canvas.height);
                        for(let d=0;d<8;d++)for(let f=0;f<2;f++)
                            draw.drawImage(Object.values(imgs)[f],frame*size,d*size,size,size,
                            (d%4)*size,(Math.floor(d/4)+2*f)*size,size,size);
                        if(now-start>=count*m.frameDurationMs)resolve();else requestAnimationFrame(tick);
                    }requestAnimationFrame(tick);
                });
                document.querySelector('#title').textContent=kind+' — RGBA / RGB565 — eight directions';
                return seen.size;
            }""",{"kind":kind,"m":m,"urls":urls})
            assert result>=2
            page.screenshot(path=str(OUT/f"{device}-{kind}.png"))
        assert not errors
        context.close()
        browser.close()
