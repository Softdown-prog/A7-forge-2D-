"""Chromium review of each area spell in RGBA and RGB565 on desktop/mobile."""
import base64
import json
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from visitor_forge_2d.effects.area_spells import run

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("out/browser-review/area-spells")


@pytest.fixture(scope="module")
def sheets():
    results = []
    for kind in ("fire", "frost", "arcane"):
        recipe = json.loads((ROOT/"examples"/("area_spell_"+kind+".json")).read_text())
        folder = OUT/kind
        manifest = run(recipe, folder)
        urls = {k:"data:image/png;base64,"+base64.b64encode((folder/v["file"]).read_bytes()).decode()
                for k,v in manifest["formats"].items()}
        results.append((kind, manifest, urls))
    return results


@pytest.mark.parametrize("device", ["desktop", "mobile"])
def test_area_spell_browser(sheets, device):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(**(pw.devices["Pixel 7"] if device == "mobile"
                                       else {"viewport":{"width":1000,"height":800}}))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1">'
                         '<style>body{background:#35463c;color:white;font:16px sans-serif}'
                         'canvas{width:100%;max-width:768px;image-rendering:pixelated}</style>'
                         '<h2 id="title"></h2><canvas id="preview"></canvas>')
        for kind, manifest, urls in sheets:
            result = page.evaluate("""async ({kind,m,urls})=>{
                const imgs=[];
                for(const url of [urls.rgba8888,urls.rgb565]){
                    const im=new Image();im.src=url;await im.decode();imgs.push(im);
                }
                const s=m.size,n=m.frameCount;
                const sheet=document.createElement('canvas');sheet.width=s*n;sheet.height=s;
                const read=sheet.getContext('2d',{willReadFrequently:true});
                const alphas=[];
                for(const im of imgs){
                    if(im.width!==s*n||im.height!==s)throw Error('sheet size');
                    read.clearRect(0,0,s*n,s);read.drawImage(im,0,0);
                    alphas.push(read.getImageData(0,0,s*n,s).data.filter((v,i)=>i%4===3));
                }
                if(!alphas[0].every((v,i)=>v===alphas[1][i]))throw Error('alpha mismatch');
                const canvas=document.querySelector('#preview');canvas.width=s*2;canvas.height=s;
                const ctx=canvas.getContext('2d',{willReadFrequently:true});
                ctx.imageSmoothingEnabled=false;
                function show(frame){
                    ctx.clearRect(0,0,s*2,s);
                    imgs.forEach((im,i)=>ctx.drawImage(im,frame*s,0,s,s,i*s,0,s,s));
                }
                const clear=()=>!ctx.getImageData(0,0,s*2,s).data.some((v,i)=>i%4===3&&v>0);
                show(0);if(!clear())throw Error('nonempty first frame');
                let start,seen=new Set();
                await new Promise(resolve=>{
                    function tick(now){
                        if(start===undefined)start=now;
                        const frame=Math.min(n-1,Math.floor((now-start)/m.frameDurationMs));
                        seen.add(frame);show(frame);
                        if(frame===n-1)resolve();else requestAnimationFrame(tick);
                    }requestAnimationFrame(tick);
                });
                if(!clear())throw Error('effect did not clear');
                show(Math.floor(n/2));if(clear())throw Error('empty effect');
                document.querySelector('#title').textContent=kind+' — RGBA / RGB565';
                return seen.size;
            }""", {"kind":kind,"m":manifest,"urls":urls})
            assert result >= 3
            page.screenshot(path=str(OUT/f"{device}-{kind}.png"))
        assert not errors
        context.close()
        browser.close()
