"""Real Canvas2D export and visual comparison in desktop and mobile Chromium."""
import base64
import copy
import json
from pathlib import Path
from time import perf_counter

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
        started=perf_counter()
        before=old.run(recipe,folder/"baseline")
        baseline_ms=(perf_counter()-started)*1000
        started=perf_counter()
        after=canvas_detail.run(recipe,folder/"canvas")
        canvas_ms=(perf_counter()-started)*1000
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
            histogram=full.getchannel("A").histogram()
            assert sum(v>0 for v in histogram)>2
            if name in ("projectile_shot", "projectile_orb"):
                assert full.crop((0,0,s,s)).tobytes()!=full.crop((s*(n//2),0,s*(n//2+1),s)).tobytes()
                # RGB565 quantization must preserve alpha and bound channel error.
                errors=ImageChops.difference(full.convert("RGB"),reduced.convert("RGB")).getextrema()
                assert all(high<=limit for (_,high),limit in zip(errors,(5,3,5)))
        assert all(v["bytes"]<=1_000_000 for v in after["formats"].values())
        if name in ("projectile_shot","projectile_orb"):
            report={
                "assetId":after["assetId"], "frameCountTotal":n*rows,
                "generationMs":{"baseline":baseline_ms,"canvas":canvas_ms},
                "fileBytes":{label:{fmt:v["bytes"] for fmt,v in manifest["formats"].items()}
                             for label,manifest in (("baseline",before),("canvas",after))},
                "decodedSheetRGBABytes":s*s*n*rows*4,
                "sourceAndTargetArrayBytesPerFrame":s*s*(16+1)*4,
                "transparentPixels":histogram[0],
                "partialAlphaPixels":sum(histogram[1:255]),
                "opaquePixels":histogram[255],
                "notes":"Byte estimates exclude browser surfaces, allocator and GPU overhead. "
                        "Generation includes browser startup for Canvas; timings are informational."
            }
            assert sum(report[k] for k in ("transparentPixels","partialAlphaPixels","opaquePixels"))==s*s*n*rows
            (folder/"performance.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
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
        # Compare every output byte against the iteration-4 algorithm.
        # Include sparse, dense and low-alpha samples at multiple sizes.
        assert page.evaluate("""()=>{
            const linear=Array.from({length:256},(_,v)=>{
                const c=v/255;
                return c<=.04045?c/12.92:((c+.055)/1.055)**2.4;
            });
            const srgb=v=>Math.round(255*(v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055));
            function reference(source,size){
                const stride=size*4, target=new Uint8ClampedArray(size*size*4);
                for(let y=0;y<size;y++)for(let x=0;x<size;x++){
                    let a=0,r=0,g=0,b=0;
                    for(let dy=0;dy<4;dy++)for(let dx=0;dx<4;dx++){
                        const i=((y*4+dy)*stride+x*4+dx)*4, weight=source[i+3];
                        a+=weight;r+=linear[source[i]]*weight;
                        g+=linear[source[i+1]]*weight;b+=linear[source[i+2]]*weight;
                    }
                    const j=(y*size+x)*4, alpha=Math.round(a/16);
                    if(alpha){target[j]=srgb(r/a);target[j+1]=srgb(g/a);
                        target[j+2]=srgb(b/a);target[j+3]=alpha;}
                }
                return target;
            }
            let seed=147;
            const next=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed>>>24;};
            for(const size of [1,7,64,128])for(const mode of [0,1,2,3]){
                const source=new Uint8ClampedArray(size*size*64);
                for(let i=0;i<source.length;i+=4){
                    source[i]=next();source[i+1]=next();source[i+2]=next();
                    const a=next();
                    source[i+3]=mode===0?0:mode===1?(a<220?0:a):
                        mode===2?a%8:255;
                }
                const expected=reference(source,size),actual=A7CanvasDetail.reduce4x(source,size);
                if(!expected.every((v,i)=>v===actual[i]))return false;
            }
            return true;
        }""")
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
                const imgs=[],decodeMs=[];
                for(const url of urls){
                    const start=performance.now(),im=new Image();
                    im.src=url;await im.decode();imgs.push(im);
                    decodeMs.push(performance.now()-start);
                }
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
                const drawSubmissionMs=[];
                function show(i){
                    const started=performance.now();
                    ctx.clearRect(0,0,canvas.width,canvas.height);
                    for(let d=0;d<rows;d++){
                        const y=d*(s+16);
                        ctx.fillStyle='white';ctx.font='10px sans-serif';
                        ctx.fillText('Original',2,y+12);ctx.fillText('Canvas 2D',s+2,y+12);
                        for(let j=0;j<2;j++)ctx.drawImage(imgs[j],i*s,d*s,s,s,j*s,y+16,s,s);
                    }
                    drawSubmissionMs.push(performance.now()-started);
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
                return {seen:seen.size,decodeMs,drawSubmissionMs};
            }""",{"name":name,"m":m,"urls":urls})
            assert result["seen"]>=3
            if name in ("projectile_shot","projectile_orb"):
                report={"device":device,"browser":browser.version,
                        "decodeOrder":["baselineRgb565","canvasRgb565","canvasRgba8888"],
                        "decodeMs":result["decodeMs"],
                        "drawSubmissionMs":result["drawSubmissionMs"],
                        "distinctFrames":result["seen"],
                        "notes":"Emulated mobile, not physical hardware. Decode includes data URL; "
                                "draw submission is not GPU completion or measured RAM."}
                assert len(report["decodeMs"])==3 and all(v>=0 for v in report["decodeMs"])
                assert report["drawSubmissionMs"] and all(v>=0 for v in report["drawSubmissionMs"])
                (OUT/name/f"performance-{device}.json").write_text(
                    json.dumps(report,indent=2)+"\n",encoding="utf-8")
            page.screenshot(path=str(OUT/name/f"{device}.png"),full_page=True)
        assert not errors
        context.close()
        browser.close()
