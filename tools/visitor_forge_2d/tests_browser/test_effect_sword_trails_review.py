"""Chromium review of standalone sword trails, with real RGBA/RGB565 decoding."""
import base64
import json
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from visitor_forge_2d.effects.sword_trails import run

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("out/browser-review/sword-trails")


@pytest.fixture(scope="module")
def sheets():
    results = []
    for kind in ("steel","fire","energy"):
        spec = json.loads((ROOT/"examples"/("sword_trail_"+kind+".json")).read_text())
        folder = OUT/kind
        m = run(spec, folder)
        urls = {key:"data:image/png;base64,"+base64.b64encode((folder/v["file"]).read_bytes()).decode()
                for key,v in m["formats"].items()}
        results.append((kind,m,urls))
    return results


@pytest.mark.parametrize("device", ["desktop","mobile"])
def test_sword_trails_browser(sheets, device):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile"
                                       else {"viewport":{"width":1000,"height":800}}))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1">'
                         '<style>body{background:#35463c;color:white;font:16px sans-serif}'
                         'canvas{width:100%;max-width:768px;image-rendering:pixelated}</style>'
                         '<h2 id="title"></h2><canvas id="preview"></canvas>')
        for kind,m,urls in sheets:
            result = page.evaluate("""async ({kind,m,urls})=>{
                const imgs=[];
                for(const url of [urls.rgba8888,urls.rgb565]){
                    const im=new Image();im.src=url;await im.decode();imgs.push(im);
                }
                const s=m.size,n=m.frameCount;
                const sheet=document.createElement('canvas');sheet.width=s*n;sheet.height=s*8;
                const read=sheet.getContext('2d',{willReadFrequently:true});
                const alphas=[];
                for(const im of imgs){
                    if(im.width!==s*n||im.height!==s*8)throw Error('sheet dimensions');
                    read.clearRect(0,0,s*n,s*8);read.drawImage(im,0,0);
                    alphas.push(read.getImageData(0,0,s*n,s*8).data.filter((v,i)=>i%4===3));
                }
                if(!alphas[0].every((v,i)=>v===alphas[1][i]))throw Error('alpha mismatch');
                const canvas=document.querySelector('#preview');canvas.width=s*4;canvas.height=s*4;
                const ctx=canvas.getContext('2d',{willReadFrequently:true});
                ctx.imageSmoothingEnabled=false;
                function show(frame){
                    ctx.clearRect(0,0,s*4,s*4);
                    for(let d=0;d<8;d++)for(let f=0;f<2;f++)
                        ctx.drawImage(imgs[f],frame*s,d*s,s,s,(d%4)*s,(Math.floor(d/4)+2*f)*s,s,s);
                }
                const clear=()=>!ctx.getImageData(0,0,s*4,s*4).data.some((v,i)=>i%4===3&&v>0);
                show(0);if(!clear())throw Error('first frame not empty');
                let start,seen=new Set();
                await new Promise(resolve=>{
                    function tick(now){
                        if(start===undefined)start=now;
                        const frame=Math.min(n-1,Math.floor((now-start)/m.frameDurationMs));
                        seen.add(frame);show(frame);
                        if(frame===n-1)resolve();else requestAnimationFrame(tick);
                    }requestAnimationFrame(tick);
                });
                if(!clear())throw Error('last frame not empty');
                show(Math.floor(n/2));if(clear())throw Error('missing trail');
                document.querySelector('#title').textContent=kind+' — RGBA / RGB565 — eight directions';
                return seen.size;
            }""",{"kind":kind,"m":m,"urls":urls})
            assert result>=3
            page.screenshot(path=str(OUT/f"{device}-{kind}.png"))
        assert not errors
        context.close()
        browser.close()
