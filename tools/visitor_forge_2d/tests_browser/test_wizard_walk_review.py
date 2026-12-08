"""Render wizard idle/walk in the actual project delivery pipeline."""
import base64
from io import BytesIO
import json
from pathlib import Path
from shutil import copytree

from PIL import Image
from playwright.sync_api import sync_playwright

from visitor_forge_2d.project_animation import execute
from visitor_forge_2d.project_delivery import package
from visitor_forge_2d.project_store import create

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"
WIZARD = ROOT / "wizard"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_wizard_walk_atlas_and_delivery(tmp_path):
    profile=read(ROOT/"project.json")
    ctx=create(tmp_path/"projects",profile)
    req={"contract":"A7_PROJECT_ANIMATION_V1","projectId":"terrania",
         "profileSha256":ctx["profileSha256"],"jobId":"wizard_walk",
         "recipe":read(WIZARD/"wizard_v03.rigged.recipe.json"),
         "clips":[*read(WIZARD/"wizard_v03.clips.json"),read(WIZARD/"wizard_v03.walk.json")],
         "maskSpec":read(WIZARD/"wizard_v03.masks.json"),
         "format":"rgba8888","scaleClass":"humanoid","referenceClip":"idle"}
    result=execute(tmp_path/"projects","terrania",req)
    run=tmp_path/"projects/terrania/renders/wizard_walk"
    assert result["budgetAccepted"] and not result["artApproved"]
    output=tmp_path/"delivery"
    delivered=package(run,output,req,profile,read(WIZARD/"wizard_v03.rigged.form.json"))
    assert delivered["directionOrder"]==["south","east","north","west"]
    assert not delivered["runtimePromotion"] and delivered["authoringFormIncluded"]
    size=result["scale"]["size"]
    with sync_playwright() as pw:
        chromium=pw.chromium.launch()
        for device in ("desktop","mobile"):
            context=chromium.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else
                                          {"viewport":{"width":900,"height":540}}))
            page=context.new_page()
            page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><canvas></canvas>')
            for action,count in (("idle",6),("walk",8)):
                path=output/delivered["actions"][action]["atlas"]
                uri="data:image/png;base64,"+base64.b64encode(path.read_bytes()).decode("ascii")
                captured=page.evaluate("""async uri => {
                    const im=new Image(); im.src=uri; await im.decode();
                    const c=document.querySelector('canvas');
                    c.width=im.width; c.height=im.height;
                    c.getContext('2d').drawImage(im,0,0);
                    return c.toDataURL('image/png').split(',')[1];
                }""",uri)
                with Image.open(path) as original, Image.open(BytesIO(base64.b64decode(captured))) as actual:
                    assert original.size==actual.size==(count*size,4*size)
                    assert original.convert("RGBA").tobytes()==actual.convert("RGBA").tobytes()
                    for row in range(4):
                        for col in range(count):
                            assert original.crop((col*size,row*size,(col+1)*size,(row+1)*size)).getbbox()
                assert delivered["actions"][action]["frameCount"]==count
            context.close()
        chromium.close()
    copytree(output,Path("out/browser-review/terrania-wizard-v03-walk"),dirs_exist_ok=True)
    print("A7_WIZARD_WALK_ATLAS_METRICS "+json.dumps({"frameSize":size,
          "beautyBytes":result["totalBytes"],"maskBytes":result["maskBytes"],
          "totalBytes":result["totalWithMasksBytes"]}),flush=True)
