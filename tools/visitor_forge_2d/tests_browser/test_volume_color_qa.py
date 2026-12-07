"""Compare all animation sheets in Chromium desktop and Pixel 7 emulation."""
import functools
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright
from visitor_forge_2d.volume_color_qa import run

ROOT=Path(__file__).resolve().parents[1]
OUT=Path("out/browser-review/color-qa")


@pytest.fixture(scope="module")
def site():
    def load(suffix):
        return json.loads((ROOT/("examples/volumetric_skeleton_pirate_03"+suffix+".json")).read_text())
    manifest=run(load(""),load(".clips"),load(".masks"),OUT,112)
    (OUT/"index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A7 color QA</title><style>body{background:#526454;color:white;font:14px system-ui;margin:8px}canvas{max-width:100%;height:auto;image-rendering:pixelated}</style><h1>A7 — PNG 256 / RGB565 / RGBA</h1><p id="status"></p><canvas id="preview"></canvas>',encoding="utf-8")
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(SimpleHTTPRequestHandler,directory=str(OUT.resolve())))
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}",manifest
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.parametrize("device",["desktop","mobile"])
def test_color_formats(site,device):
    url,manifest=site
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":1000,"height":800}}))
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("requestfailed",lambda r:errors.append(r.url))
        page.goto(url)
        results={}
        for name,entry in manifest["actions"].items():
            result=page.evaluate("""async ({name,entry,size,formats}) => {
              const canvas=document.querySelector('#preview'), ctx=canvas.getContext('2d');
              const sheet=document.createElement('canvas');
              sheet.width=size*entry.frameCount; sheet.height=size*4;
              const read=sheet.getContext('2d',{willReadFrequently:true});
              const images={}, stats={}, alphas={};
              async function load(file) {
                const start=performance.now();
                const response=await fetch(file,{cache:'no-store'});
                if(!response.ok)throw Error(file);
                const blob=await response.blob(), fetched=performance.now();
                const bitmap=await createImageBitmap(blob);
                return {bitmap,bytes:blob.size,fetchMs:fetched-start,decodeMs:performance.now()-fetched};
              }
              for(const format of formats){
                const {bitmap, ...timing}=await load(entry.formats[format].file);
                if(bitmap.width!==sheet.width||bitmap.height!==sheet.height)throw Error('sheet size');
                images[format]=bitmap;
                read.clearRect(0,0,sheet.width,sheet.height);read.drawImage(bitmap,0,0);
                const data=read.getImageData(0,0,sheet.width,sheet.height).data;
                alphas[format]=Uint8Array.from({length:data.length/4},(_,i)=>data[i*4+3]);
                stats[format]={...timing,decodedRgbaBytesEstimate:data.length};
              }
              const ref=alphas.rgba8888;
              for(const format of formats)if(!alphas[format].every((a,i)=>a===ref[i]))throw Error('alpha mismatch');
              const coverage=new Uint16Array(ref.length);
              for(const file of Object.values(entry.masks)){
                const {bitmap}=await load(file);
                read.clearRect(0,0,sheet.width,sheet.height);read.drawImage(bitmap,0,0);
                const data=read.getImageData(0,0,sheet.width,sheet.height).data;
                for(let i=0;i<coverage.length;i++)coverage[i]+=data[i*4];
                bitmap.close();
              }
              if(!coverage.every((a,i)=>a===ref[i]))throw Error('mask mismatch');
              // Same four directions and frame sequence for each variant; measures draw submission, not GPU time.
              canvas.width=size*4;canvas.height=(size+20)*formats.length;
              ctx.imageSmoothingEnabled=false;
              const draw=(format,row,frame)=>{
                for(let d=0;d<4;d++)ctx.drawImage(images[format],frame*size,d*size,size,size,d*size,row*(size+20)+20,size,size);
              };
              for(const format of formats){
                const start=performance.now();
                for(let repeat=0;repeat<10;repeat++)for(let frame=0;frame<entry.frameCount;frame++)draw(format,formats.indexOf(format),frame);
                stats[format].drawSubmissionMs=performance.now()-start;
                stats[format].drawCalls=40*entry.frameCount;
              }
              function show(frame){
                ctx.clearRect(0,0,canvas.width,canvas.height);
                for(const [row,format] of formats.entries()){
                  ctx.fillStyle='white';ctx.font='14px sans-serif';ctx.fillText(format,4,row*(size+20)+15);
                  draw(format,row,frame);
                }
              }
              const intervals=[];
              let last=null, start=null, displayed=new Set();
              await new Promise(resolve=>{
                function tick(now){
                  if(start===null)start=now;
                  if(last!==null)intervals.push(now-last);last=now;
                  const frame=Math.min(entry.frameCount-1,Math.floor((now-start)/entry.frameDurationMs));
                  displayed.add(frame);show(frame);
                  if(now-start>=entry.frameCount*entry.frameDurationMs){resolve();return;}
                  requestAnimationFrame(tick);
                }
                requestAnimationFrame(tick);
              });
              show(Math.floor(entry.frameCount/2));
              document.querySelector('#status').textContent=name+' · quatro direções · quadro '+(Math.floor(entry.frameCount/2)+1);
              Object.values(images).forEach(b=>b.close());
              return {formats:stats,framesDisplayed:displayed.size,rafIntervalsMs:intervals,
                      alphaMatches:true,maskCoverageMatches:true,actualHeapBytes:null};
            }""",{"name":name,"entry":entry,"size":manifest["size"],"formats":manifest["formats"]})
            assert result["alphaMatches"] and result["maskCoverageMatches"]
            assert result["framesDisplayed"] >= 2
            for fmt,stat in result["formats"].items():
                assert stat["bytes"] == entry["formats"][fmt]["bytes"]
                assert stat["decodedRgbaBytesEstimate"] == manifest["size"]**2*entry["frameCount"]*4*4
                assert entry["formats"][fmt]["withinBudget"]
            page.screenshot(path=str(OUT/f"{device}-{name}.png"))
            results[name]=result
        (OUT/f"{device}-metrics.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
        assert not errors,errors
        context.close()
        browser.close()
