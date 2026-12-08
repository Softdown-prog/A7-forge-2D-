"""Actual character atlas plus independent projectile, synchronized in browser."""
import base64
import json
from pathlib import Path
from shutil import copytree

from PIL import Image
from playwright.sync_api import sync_playwright
from visitor_forge_2d.effects.projectiles import run as export_projectile
from visitor_forge_2d.project_animation import execute
from visitor_forge_2d.project_delivery import package
from visitor_forge_2d.project_store import create
from visitor_forge_2d.volume_cast_event import launch_event

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def uri(path):
    return "data:image/png;base64,"+base64.b64encode(path.read_bytes()).decode("ascii")


def test_wizard_cast_delivery_and_browser(tmp_path):
    w=lambda n:read("wizard/"+n)
    profile=read("project.json")
    recipe=w("wizard_v03.rigged.recipe.json")
    attack=w("wizard_v03.attack.json")
    event=w("wizard_v03.cast-event.json")
    projectile=w("wizard_arcane_orb.json")
    ctx=create(tmp_path/"projects",profile)
    req={"contract":"A7_PROJECT_ANIMATION_V1","projectId":"terrania",
         "profileSha256":ctx["profileSha256"],"jobId":"wizard_cast",
         "recipe":recipe,"clips":[*w("wizard_v03.clips.json"),attack],
         "maskSpec":w("wizard_v03.masks.json"),"format":"rgba8888",
         "scaleClass":"humanoid","referenceClip":"idle"}
    result=execute(tmp_path/"projects","terrania",req)
    assert result["budgetAccepted"] and not result["artApproved"]
    output=tmp_path/"delivery"
    delivered=package(tmp_path/"projects/terrania/renders/wizard_cast",output,req,
                      profile,w("wizard_v03.rigged.form.json"))
    effect_dir=output/"projectile"
    effect=export_projectile(projectile,effect_dir)
    launch=launch_event(recipe,attack,event,projectile,result["scale"],delivered["directionOrder"])
    launch["characterAtlas"]=delivered["actions"]["attack"]["atlas"]
    launch["projectileAtlas"]="projectile/"+effect["formats"]["rgba8888"]["file"]
    launch["characterBeautyBytes"]=result["totalBytes"]
    launch["projectileBeautyBytes"]=effect["formats"]["rgba8888"]["bytes"]
    launch["combinedBeautyBytes"]=launch["characterBeautyBytes"]+launch["projectileBeautyBytes"]
    (output/"cast-event.json").write_text(json.dumps(launch,indent=2)+"\n",encoding="utf-8")
    assert launch["combinedBeautyBytes"]<=1_000_000
    assert effect["rowOrder"]==["east","southeast","south","southwest","west","northwest","north","northeast"]
    size=result["scale"]["size"]
    with Image.open(output/launch["characterAtlas"]) as im:
        assert im.mode=="RGBA" and im.size==(8*size,4*size)
    with Image.open(output/launch["projectileAtlas"]) as im:
        assert im.mode=="RGBA" and im.size==(8*32,8*32)
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for device in ("desktop","mobile"):
            ctx=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else
                                      {"viewport":{"width":900,"height":600}}))
            page=ctx.new_page()
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#26313b;color:white}canvas{width:100%;max-width:760px;image-rendering:pixelated}</style><h3>Wizard cast — four directions</h3><canvas></canvas>')
            data=page.evaluate("""async ({actorUrl,orbUrl,launch,effect,attack,dirs})=>{
                async function load(src){const im=new Image();im.src=src;await im.decode();return im}
                const actor=await load(actorUrl),orb=await load(orbUrl);
                const size=launch.characterFrameSize, cell=size+96;
                const canvas=document.querySelector('canvas');
                canvas.width=cell*2;canvas.height=cell*2;
                const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;
                const vector={south:[0,1],east:[1,0],north:[0,-1],west:[-1,0]};
                function draw(t){
                    ctx.clearRect(0,0,canvas.width,canvas.height);
                    const frame=Math.min(attack.frameCount-1,Math.floor(t/attack.frameDurationMs));
                    const emitted=t>=launch.releaseTimeMs;
                    const positions=[];
                    for(let row=0;row<dirs.length;row++){
                        const d=dirs[row], x=(row%2)*cell+48,y=Math.floor(row/2)*cell+48;
                        ctx.drawImage(actor,frame*size,row*size,size,size,x,y,size,size);
                        if(emitted){
                            const elapsed=t-launch.releaseTimeMs;
                            const f=Math.floor(elapsed/effect.frameDurationMs)%effect.frameCount;
                            const view=launch.views[d], speed=.12; // review only, px/ms
                            const px=x+view.anchorPx[0]+vector[d][0]*elapsed*speed;
                            const py=y+view.anchorPx[1]+vector[d][1]*elapsed*speed;
                            ctx.drawImage(orb,f*effect.size,view.projectileRow*effect.size,
                              effect.size,effect.size,px-effect.pivot[0],py-effect.pivot[1],effect.size,effect.size);
                            positions.push([px-x,py-y]);
                        }
                    }
                    return {frame,positions};
                }
                const before=draw(launch.releaseTimeMs-1);
                const release=draw(launch.releaseTimeMs);
                const flight=draw(launch.releaseTimeMs+160);
                return {before,release,flight};
            }""",{"actorUrl":uri(output/launch["characterAtlas"]),"orbUrl":uri(output/launch["projectileAtlas"]),
                  "launch":launch,"effect":effect,"attack":attack,"dirs":delivered["directionOrder"]})
            assert data["before"]["positions"]==[]
            assert data["release"]["frame"]==4
            assert len(data["flight"]["positions"])==4
            for i,d in enumerate(delivered["directionOrder"]):
                assert all(abs(a-b)<1e-8 for a,b in zip(
                    data["release"]["positions"][i],launch["views"][d]["anchorPx"],strict=True))
                assert data["flight"]["positions"][i]!=data["release"]["positions"][i]
            page.screenshot(path=str(output/(device+"-cast.png")))
            ctx.close()
        browser.close()
    copytree(output,Path("out/browser-review/terrania-wizard-cast"),dirs_exist_ok=True)
    print("A7_WIZARD_CAST_EXPORT "+json.dumps({"characterBytes":launch["characterBeautyBytes"],
          "projectileBytes":launch["projectileBeautyBytes"],"combinedBytes":launch["combinedBeautyBytes"],
          "frameSize":size}),flush=True)
