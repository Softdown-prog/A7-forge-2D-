"""Browser checks for real volumetric render output, isolated from unit tests."""
import functools
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright, expect
from visitor_forge_2d.volumetric import run

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    root=tmp_path_factory.mktemp("volumetric")
    recipe=json.loads((ROOT/"examples/volumetric_skeleton_pirate_01.json").read_text(encoding="utf-8"))
    run(recipe,root,144,supersample=2)
    shutil.copyfile(ROOT/"review/volumetric.html",root/"index.html")
    handler=functools.partial(SimpleHTTPRequestHandler,directory=str(root))
    server=ThreadingHTTPServer(("127.0.0.1",0),handler)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}",root
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.parametrize("device",["desktop","mobile"])
def test_volumetric_preview(site,device):
    url,root=site
    output=Path("out/browser-review")
    output.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((root/"manifest.json").read_text())
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        context=browser.new_context(**(pw.devices["Pixel 7"] if device=="mobile" else {"viewport":{"width":1000,"height":800}}))
        page=context.new_page()
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("requestfailed",lambda r:errors.append(r.url))
        page.goto(url,wait_until="domcontentloaded")
        image=page.locator("#sprite")
        for direction in ("south","east","north","west"):
            page.locator(f'[data-direction="{direction}"]').click()
            expect(page.get_by_role("status")).to_contain_text(direction+" ·")
            expect(image).to_have_attribute("alt","Vista "+direction)
            expect(image).to_be_visible()
            assert image.evaluate("(img) => img.complete && img.naturalWidth === 144")
            # Inspect decoded pixels in Chromium, not just HTTP success.
            pixels=image.evaluate("""img => {
              const c=document.createElement('canvas'); c.width=img.naturalWidth; c.height=img.naturalHeight;
              const ctx=c.getContext('2d'); ctx.drawImage(img,0,0);
              const d=ctx.getImageData(0,0,c.width,c.height).data;
              let opaque=0, transparent=0;
              for(let i=3;i<d.length;i+=4){if(d[i]>=128)opaque++; if(d[i]===0)transparent++;}
              return {opaque,transparent};
            }""")
            assert pixels["opaque"]>0 and pixels["transparent"]>0
        page.locator("#scale").select_option("70")
        expected=144*70/manifest["directions"]["west"]["opaqueHeight"]
        assert abs(image.evaluate("(img) => parseFloat(img.style.width)")-expected)<.01
        assert abs(image.bounding_box()["width"]-expected)<1
        page.locator("#background").select_option("light")
        expect(page.locator("#stage")).to_have_attribute("data-bg","light")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=str(output/f"{device}.png"),full_page=True)
        assert not errors,errors
        context.close()
        browser.close()
