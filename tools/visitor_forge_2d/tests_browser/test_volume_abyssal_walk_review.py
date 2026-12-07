"""Compare the same walking keyframes with and without horizontal contact locking."""
import base64
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_animation import clip_frames
from visitor_forge_2d.volume_animation_preview import export_clip
from visitor_forge_2d.volume_color_depth import rgb565
from visitor_forge_2d.volume_foot_contact import center_xy
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"examples"
OUT=Path("out/browser-review/abyssal-v4-walk-contact")
STEM="volumetric_abyssal_pirate_04"


def test_walk_contact_review():
    recipe=json.loads((ROOT/(STEM+".json")).read_text())
    clips=json.loads((ROOT/(STEM+".clips.json")).read_text())
    walk=next(c for c in clips if c["id"]=="walk")
    raw={k:v for k,v in walk.items() if k!="footContacts"}
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    size,count=96,walk["frameCount"]
    OUT.mkdir(parents=True,exist_ok=True)
    metrics={}
    sheets=[]
    for label,clip in (("before",raw),("after",walk)):
        frames=list(clip_frames(triangles,rig,clip))
        drift={}
        for contact in walk["footContacts"]:
            part=contact["part"]
            anchor=round(contact["anchor"]*count)
            indices=[i for i in range(count) if contact["start"]+contact["blend"]
                     <=i/count<=contact["end"]-contact["blend"]]
            xy=center_xy(frames[anchor],part)
            drift[part]=max(math.dist(center_xy(frames[i],part),xy) for i in indices)
        folder=OUT/label
        report=export_clip(recipe,triangles,rig,clip,folder,size)
        assert report["rowOrder"]==["south","east","north","west"]
        with Image.open(folder/"spritesheet.png") as sheet:
            reduced=rgb565(sheet)
            assert sheet.size==(size*count,size*4)
            assert sheet.getchannel("A").tobytes()==reduced.getchannel("A").tobytes()
        path=folder/"rgb565.png"
        reduced.save(path,optimize=True)
        assert path.stat().st_size<=1_000_000
        for row in range(4):
            for col in range(count):
                tile=reduced.crop((col*size,row*size,(col+1)*size,(row+1)*size))
                bbox=tile.getchannel("A").getbbox()
                assert bbox and 0<bbox[0]<bbox[2]<size and 0<bbox[1]<bbox[3]<size
        sheets.append(reduced)
        metrics[label]={"maxSupportDriftWorldUnits":drift,"rgb565Bytes":path.stat().st_size,
                        "rgbaBytes":(folder/"spritesheet.png").stat().st_size}
    for part in ("sole_r","sole_l"):
        assert metrics["before"]["maxSupportDriftWorldUnits"][part]>0
        assert metrics["after"]["maxSupportDriftWorldUnits"][part]<1e-9
    assert sheets[0].tobytes()!=sheets[1].tobytes()
    (OUT/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    boards=[]
    for col in range(count):
        board=Image.new("RGB",(size*4,size*2+22),(58,67,70))
        draw=ImageDraw.Draw(board)
        for variant,sheet in enumerate(sheets):
            draw.text((variant*size*2+4,4),("Before","After")[variant],fill="white")
            for row in range(4):
                tile=sheet.crop((col*size,row*size,(col+1)*size,(row+1)*size))
                board.paste(tile,(variant*size*2+(row%2)*size,22+(row//2)*size),tile)
        boards.append(board.resize((board.width*2,board.height*2),Image.Resampling.NEAREST))
    boards[1].save(OUT/"comparison.png")
    boards[0].save(OUT/"comparison.gif",save_all=True,append_images=boards[1:],
                   duration=walk["frameDurationMs"],loop=0,disposal=2,optimize=False)
    urls=["data:image/png;base64,"+base64.b64encode((OUT/label/"rgb565.png").read_bytes()).decode()
          for label in ("before","after")]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in ("desktop","mobile"):
            options=pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":900,"height":650}}
            context=browser.new_context(**options)
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#3a4346;color:white}canvas{width:100%;max-width:768px;image-rendering:pixelated}</style><h2>Walk: before / after</h2><canvas id="view" width="384" height="192"></canvas>')
            result=page.evaluate("""async ({urls,size,count})=>{
                const images=await Promise.all(urls.map(async url=>{
                    const im=new Image();im.src=url;await im.decode();return im;
                }));
                const ctx=document.querySelector('#view').getContext('2d');
                function draw(index){
                    ctx.clearRect(0,0,size*4,size*2);
                    images.forEach((im,v)=>{
                        for(let d=0;d<4;d++) ctx.drawImage(im,index*size,d*size,size,size,
                            v*size*2+(d%2)*size,Math.floor(d/2)*size,size,size);
                    });
                }
                const seen=new Set();
                for(let i=0;i<count;i++){
                    draw(i);
                    seen.add(document.querySelector('#view').toDataURL());
                }
                draw(1);
                return {dimensions:images.map(im=>[im.naturalWidth,im.naturalHeight]),distinct:seen.size};
            }""",{"urls":urls,"size":size,"count":count})
            assert result["dimensions"]==[[size*count,size*4]]*2
            assert result["distinct"]>=3 and not errors
            page.screenshot(path=str(OUT/(device+".png")))
            context.close()
        browser.close()
