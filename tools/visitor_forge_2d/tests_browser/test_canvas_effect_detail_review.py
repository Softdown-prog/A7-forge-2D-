"""Real Canvas2D export and visual comparison in desktop and mobile Chromium."""
import base64
import copy
import json
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from visitor_forge_2d.effects import canvas_detail, projectiles, area_spells

ROOT=Path(__file__).resolve().parents[1]
OUT=Path("out/browser-review/canvas-detail")


@pytest.fixture(scope="module")
def pilots():
    results=[]
    for name, old in (("projectile_arrow",projectiles),("projectile_shot",projectiles),
                      ("projectile_orb",projectiles),("area_spell_frost",area_spells)):
        recipe=json.loads((ROOT/"examples"/(name+".json")).read_text())
        original=copy.deepcopy(recipe)
        folder=OUT/name
        before=old.run(recipe,folder/"baseline")
        after=canvas_detail.run(recipe,folder/"canvas")
        assert recipe==original
        for key in ("size","frameCount","frameDurationMs","rowOrder","pivot"):
            assert before[key]==after[key]
        assert not after["artApproved"] and not after["runtimePromotion"]
        assert after["supersample"]==4
        assert after["loop"] == name.startswith("projectile_")
        assert after["anchor"] == ("projectileCenter" if after["loop"] else "groundCenter")
        s,n,rows=after["size"],after["frameCount"],len(after["rowOrder"])
        with Image.open(folder/"canvas"/"rgba8888.png") as full, Image.open(folder/"canvas"/"rgb565.png") as reduced, Image.open(folder/"baseline"/"rgba8888.png") as previous:
            assert full.size==reduced.size==previous.size==(s*n,s*rows)
            assert full.tobytes()!=previous.tobytes()
            assert full.getchannel("A").tobytes()==reduced.getchannel("A").tobytes()
            for row in range(rows):
                for i in range(n):
                    cell=full.crop((s*i,s*row,s*(i+1),s*(row+1)))
                    bbox=cell.getchannel("A").getbbox()
                    if name.endswith("frost") and i in (0,n-1):
                        assert bbox is None
                    else:
                        assert bbox is not None
                        assert 0<bbox[0]<bbox[2]<s and 0<bbox[1]<bbox[3]<s
            assert len(set(full.getchannel("A").getdata()))>2
            if name in ("projectile_shot", "projectile_orb"):
                assert full.crop((0,0,s,s)).tobytes()!=full.crop((s*(n//2),0,s*(n//2+1),s)).tobytes()
                # RGB565 quantization must preserve alpha and bound channel error.
                errors=ImageChops.difference(full.convert("RGB"),reduced.convert("RGB")).getextrema()
                assert all(high<=limit for (_,high),limit in zip(errors,(5,3,5)))
        assert all(v["bytes"]<=1_000_000 for v in after["formats"].values())
        paths=[folder/"baseline"/"rgb565.png",folder/"canvas"/"rgb565.png",folder/"canvas"/"rgba8888.png"]
        urls=["data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode() for p in paths]
        # Portable animated side-by-side RGB565 review at 2x display size.
        frames=[]
        with Image.open(paths[0]) as a, Image.open(paths[1]) as b:
            for i in range(n):
                pair=Image.new("RGBA",(s*2,s),(43,56,63,255))
                for j,sheet in enumerate((a,b)):
                    cell=sheet.crop((i*s,0,(i+1)*s,s))
                    pair.alpha_composite(cell,(j*s,0))
                frames.append(pair.convert("RGB").resize((s*4,s*2),Image.Resampling.NEAREST))
        frames[0].save(folder/"comparison.webp",save_all=True,append_images=frames[1:],
                       duration=after["frameDurationMs"],loop=0,lossless=True)
        results.append((name,after,urls,recipe))
    return results


@pytest.mark.parametrize("device",["desktop","mobile"])
def test_comparison(pilots,device):
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":1000,"height":800}}))
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#2b383f;color:white;font:16px sans-serif}canvas{width:100%;max-width:720px;image-rendering:pixelated}</style><h2 id="title"></h2><canvas id="preview"></canvas>')
        canvas_detail.install_renderer(page)
        # Synthetic 4x4 samples distinguish coverage, linear light and transparent color.
        samples=page.evaluate("""()=>{
            const source=new Uint8ClampedArray(64);
            const reduce=fn=>{
                for(let i=0;i<16;i++)source.set(fn(i),i*4);
                return Array.from(A7CanvasDetail.reduce4x(source,1));
            };
            return [
                reduce(i=>i<8?[255,0,0,255]:[0,255,0,0]),
                reduce(i=>i<8?[255,0,0,255]:[0,0,255,255]),
                reduce(i=>[255,100,42,0]),
                reduce(i=>[33,128,220,127])
            ];
        }""")
        assert samples==[[255,0,0,128],[188,0,188,255],[0,0,0,0],[33,128,220,127]]
        for name,m,urls,recipe in pilots:
            # Same recipe/direction/frame must yield the same pixels in one browser.
            d=m["rowOrder"][0]; i=m["frameCount"]//2
            first=canvas_detail.frame(page,recipe,d,i)
            assert first.tobytes()==canvas_detail.frame(page,recipe,d,i).tobytes()
            if name in ("projectile_shot", "projectile_orb"):
                # Palette changes should retain the same animated geometry and opacity.
                variant=copy.deepcopy(recipe)
                variant["baseColor"]=[88,190,92]
                variant["accentColor"]=[242,255,169]
                recolored=canvas_detail.frame(page,variant,d,i)
                assert recolored.getchannel("A").tobytes()==first.getchannel("A").tobytes()
                assert recolored.tobytes()!=first.tobytes()
                # The final-to-first transition must not be an outsized jump.
                # Compare opacity changes, independent of the chosen palette.
                frames=[canvas_detail.frame(page,recipe,d,j).getchannel("A").tobytes()
                        for j in range(m["frameCount"])]
                changes=[sum(abs(a-b) for a,b in zip(frames[j-1],frames[j]))
                         for j in range(1,len(frames))]
                seam=sum(abs(a-b) for a,b in zip(frames[-1],frames[0]))
                assert max(changes)>0
                assert seam <= 2*max(changes)
                # Confirm readable opaque material and translucent energy coexist.
                alpha=first.getchannel("A")
                assert alpha.getextrema()==(0,255)
                visible=[max(pixel[:3])-min(pixel[:3]) for pixel in first.getdata() if pixel[3]>=240]
                assert len(visible)>12 and max(visible)>24
            result=page.evaluate("""async ({name,m,urls})=>{
                const imgs=[];
                for(const url of urls){const im=new Image();im.src=url;await im.decode();imgs.push(im);}
                const s=m.size,n=m.frameCount,rows=m.rowOrder.length;
                const sheet=document.createElement('canvas');sheet.width=s*n;sheet.height=s*rows;
                const read=sheet.getContext('2d',{willReadFrequently:true}),alphas=[];
                for(const im of imgs){
                    if(im.width!==sheet.width||im.height!==sheet.height)throw Error('wrong dimensions');
                    read.clearRect(0,0,sheet.width,sheet.height);read.drawImage(im,0,0);
                    alphas.push(read.getImageData(0,0,sheet.width,sheet.height).data.filter((v,i)=>i%4===3));
                }
                if(!alphas[1].every((v,i)=>v===alphas[2][i]))throw Error('alpha mismatch');
                const canvas=document.querySelector('#preview');
                canvas.width=s*2;canvas.height=(s+16)*rows;
                const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;
                function show(i){
                    ctx.clearRect(0,0,canvas.width,canvas.height);
                    for(let d=0;d<rows;d++){
                        const y=d*(s+16);
                        ctx.fillStyle='white';ctx.font='10px sans-serif';
                        ctx.fillText('Original',2,y+12);ctx.fillText('Canvas 2D',s+2,y+12);
                        for(let j=0;j<2;j++)ctx.drawImage(imgs[j],i*s,d*s,s,s,j*s,y+16,s,s);
                    }
                }
                let start,seen=new Set();
                await new Promise(resolve=>{
                    function tick(now){
                        if(start===undefined)start=now;
                        const i=Math.min(n-1,Math.floor((now-start)/m.frameDurationMs));
                        seen.add(i);show(i);
                        if(i===n-1)resolve();else requestAnimationFrame(tick);
                    }requestAnimationFrame(tick);
                });
                show(Math.floor(n/2));
                document.querySelector('#title').textContent=name+' — RGB565';
                return seen.size;
            }""",{"name":name,"m":m,"urls":urls})
            assert result>=3
            page.screenshot(path=str(OUT/name/f"{device}.png"),full_page=True)
        assert not errors
        context.close()
        browser.close()
