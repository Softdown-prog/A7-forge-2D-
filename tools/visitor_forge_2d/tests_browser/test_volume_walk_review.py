import functools
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copyfile
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright, expect
from visitor_forge_2d.volume_walk_preview import run

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def walk_site(tmp_path_factory):
    output = tmp_path_factory.mktemp("walk")
    recipe = json.loads((ROOT / "examples/volumetric_skeleton_pirate_01.json").read_text(encoding="utf-8"))
    run(recipe, output, size=80, count=4)
    copyfile(ROOT / "review/volume_walk.html", output / "index.html")
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SimpleHTTPRequestHandler, directory=str(output)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.parametrize("device", ["desktop", "mobile"])
def test_walk_review(walk_site, device):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(**(pw.devices["Pixel 7"] if device == "mobile" else {"viewport": {"width": 1000, "height": 800}}))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("requestfailed", lambda r: errors.append(r.url))
        page.goto(walk_site)
        status = page.get_by_role("status")
        sprite = page.locator("#sprite")
        expect(status).to_have_text("south · quadro 1/4")
        for direction in ("south", "east", "north", "west"):
            page.locator("#direction").select_option(direction)
            expect(status).to_have_text(f"{direction} · quadro 1/4")
            for index in (1, 2, 3, 0):
                page.locator("#step").click()
                expect(status).to_have_text(f"{direction} · quadro {index+1}/4")
                expect(sprite).to_have_attribute("src", f"{walk_site}/{direction}_{index:02}.png")
                assert sprite.evaluate("img => img.complete && img.naturalWidth === 80")
        page.locator("#play").click()
        expect(page.locator("#play")).to_have_text("Pausar")
        expect(status).not_to_have_text("west · quadro 1/4")
        page.locator("#play").click()
        expect(page.locator("#play")).to_have_text("Reproduzir")
        output = Path("out/browser-review")
        output.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(output / f"walk-{device}.png"))
        assert not errors, errors
        context.close()
        browser.close()
