"""Actual A7 CPU four-view wizard review with Chromium desktop/mobile."""
import base64
from io import BytesIO
import json
from pathlib import Path
from shutil import copytree

from PIL import Image
from playwright.sync_api import sync_playwright

from visitor_forge_2d.reference_review import compare

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def test_wizard_revision_review(tmp_path):
    w=lambda name:read("wizard/"+name)
    out=tmp_path/"review"
    report=compare(w("wizard_v01.recipe.json"),w("wizard_v02.recipe.json"),
                   w("wizard_v01.masks.json"),w("wizard_v02.masks.json"),
                   w("reference.summary.json"),w("reference.detail.idle.json"),out,
                   lighting=read("project.json")["lighting"],indices=tuple(range(6)))
    assert not report["artApproved"] and not report["runtimePromotion"]
    assert report["indices"]==list(range(6))
    assert report["scale"]["targetHeightPx"]==96
    size=report["scale"]["size"]
    paths=[]
    for name in ("baseline","candidate"):
        revision=report["revisions"][name]
        assert set(revision["visibleSlots"])=={"robe_and_cape","hat","fixed"}
        assert len(revision["score"]["referenceScores"])==6
        assert 0<=revision["score"]["iou"]<=1
        for direction in report["directions"]:
            path=out/revision["views"][direction]["file"]
            paths.append(path)
            with Image.open(path) as im:
                assert im.mode=="RGBA" and im.size==(size,size)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for device in ("desktop","mobile"):
            ctx=browser.new_context(**(p.devices["Pixel 7"] if device=="mobile" else
                                        {"viewport":{"width":900,"height":540}}))
            page=ctx.new_page()
            page.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><canvas></canvas>')
            for path in paths:
                uri="data:image/png;base64,"+base64.b64encode(path.read_bytes()).decode("ascii")
                result=page.evaluate("""async uri=>{
                    const im=new Image(); im.src=uri; await im.decode();
                    const c=document.querySelector('canvas'); c.width=im.width; c.height=im.height;
                    c.getContext('2d').drawImage(im,0,0);
                    return c.toDataURL('image/png').split(',')[1];
                }""",uri)
                with Image.open(path) as expected, Image.open(BytesIO(base64.b64decode(result))) as actual:
                    assert actual.convert("RGBA").tobytes()==expected.tobytes()
            ctx.close()
        browser.close()
    copytree(out,Path("out/browser-review/terrania-wizard-v02"),dirs_exist_ok=True)
    print("A7_WIZARD_REVISION_METRICS "+json.dumps({
        "before":report["revisions"]["baseline"]["score"],
        "after":report["revisions"]["candidate"]["score"],
        "deltaIou":report["deltaIou"],"regressedReferenceIndices":report["regressedReferenceIndices"],
        "scale":report["scale"]}),flush=True)
