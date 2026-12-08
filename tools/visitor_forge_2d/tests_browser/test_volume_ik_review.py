"""Render and exercise the real before/after pirate gait atlases in Playwright."""
import base64
from io import BytesIO
import json
from pathlib import Path
from shutil import copytree
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

from visitor_forge_2d.volume_animation_review import compare_animations


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))
from volume_ik_pilot import pirate_pilot  # noqa: E402


UI = """<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{background:#262f32;color:#fff;font:16px system-ui;margin:12px}
canvas{display:block;width:100%;max-width:768px;image-rendering:pixelated}
button{margin:8px 8px 8px 0}
</style>
<h1>Revisão do Pirata V4</h1>
<button data-clip="walk">Caminhada</button><button data-clip="run">Corrida</button>
<button id="next">Próximo quadro</button>
<p id="caption"></p><canvas width="384" height="192"></canvas>"""


def test_ik_walk_and_run_review(tmp_path):
    baseline, baseline_clips, candidate, candidate_clips = pirate_pilot()
    output = tmp_path / "review"
    size = 96
    report = compare_animations(baseline, baseline_clips, candidate, candidate_clips, output, size)
    verify_ik_review(output, report)
    copytree(output, Path("out/browser-review/abyssal-v4-ik"), dirs_exist_ok=True)


def verify_ik_review(output, report):
    """Verify Chromium playback from an already rendered comparison."""
    size = report["frameSize"]
    assert not report["artApproved"]
    schedules = report["clips"]
    assert len(schedules["walk"]["after"]["supportPartsByFrame"][0]) == 2
    assert schedules["run"]["after"]["groundClearanceByFrame"][3] > .15
    assert schedules["run"]["after"]["groundClearanceByFrame"][7] > .15
    atlases = {}
    expected_frames = {}
    for clip, variants in schedules.items():
        atlases[clip] = []
        boards = [Image.new("RGBA", (size * 4, size * 2)) for _ in range(8)]
        for variant, (name, metrics) in enumerate(variants.items()):
            assert metrics["withinDefaultBudget"]
            assert not any(finding["kind"] == "meshIdentity" for finding in metrics["findings"])
            assert metrics["metrics"]["loopEndpointError"] < 1e-7
            path = output / clip / name
            manifest = json.loads((path / "animation.json").read_text(encoding="utf-8"))
            assert manifest["rowOrder"] == ["south", "east", "north", "west"]
            assert manifest["frameCount"] == len(boards)
            assert (output / clip / "comparison.png").is_file()
            with (Image.open(path / "spritesheet.png") as drawing,
                  Image.open(path / "rgb565.png") as optimized):
                assert drawing.mode == "RGBA"
                assert drawing.getchannel("A").tobytes() == optimized.getchannel("A").tobytes()
                for col, board in enumerate(boards):
                    for row in range(4):
                        tile = optimized.crop((col * size, row * size,
                                               (col + 1) * size, (row + 1) * size))
                        assert tile.getchannel("A").getbbox()
                        board.paste(tile, (row * size, variant * size))
            encoded = base64.b64encode((path / "rgb565.png").read_bytes()).decode("ascii")
            atlases[clip].append("data:image/png;base64," + encoded)
        assert atlases[clip][0] != atlases[clip][1]
        expected_frames[clip] = [board.tobytes() for board in boards]
        assert len(set(expected_frames[clip])) > 1

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for device in ("desktop", "mobile"):
            options = (playwright.devices["Pixel 7"] if device == "mobile"
                       else {"viewport": {"width": 900, "height": 540}})
            context = browser.new_context(**options)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_content(UI)
            page.evaluate("""async ({atlases, size}) => {
                const canvas = document.querySelector('canvas');
                const ctx = canvas.getContext('2d');
                const sets = {};
                for (const [clip, urls] of Object.entries(atlases)) {
                    sets[clip] = await Promise.all(urls.map(async (url) => {
                        const image = new Image();
                        image.src = url;
                        await image.decode();
                        return image;
                    }));
                }
                const state = {clip: 'walk', frame: 0};
                function draw() {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    for (const [variant, image] of sets[state.clip].entries()) {
                        for (let dir = 0; dir < 4; dir++) {
                            ctx.drawImage(image, state.frame * size, dir * size, size, size,
                                          dir * size, variant * size, size, size);
                        }
                    }
                    document.querySelector('#caption').textContent =
                          state.clip + ' ' + state.frame + ' | Antes / Depois';
                }
                for (const button of document.querySelectorAll('[data-clip]')) {
                    button.onclick = () => {state.clip = button.dataset.clip; state.frame = 0; draw();};
                }
                document.querySelector('#next').onclick = () => {
                    state.frame = (state.frame + 1) % (sets[state.clip][0].naturalWidth / size);
                    draw();
                };
                draw();
                }""", {"atlases": atlases, "size": size})
            canvas = page.locator("canvas").bounding_box()
            assert canvas["width"] <= page.evaluate("window.innerWidth")
            for clip in ("walk", "run"):
                page.locator(f"[data-clip='{clip}']").click()
                for frame, expected in enumerate(expected_frames[clip]):
                    assert page.locator("#caption").inner_text().startswith(f"{clip} {frame}")
                    data_url = page.locator("canvas").evaluate("(canvas) => canvas.toDataURL()")
                    with Image.open(BytesIO(base64.b64decode(data_url.partition(",")[2]))) as actual:
                        assert actual.convert("RGBA").tobytes() == expected
                    if frame == 3:
                        page.screenshot(path=output / f"{clip}-{device}.png")
                    page.locator("#next").click()
                assert page.locator("#caption").inner_text().startswith(f"{clip} 0")
            assert not errors
            context.close()
        browser.close()
