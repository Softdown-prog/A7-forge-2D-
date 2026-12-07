"""Generate actual review GIFs and four-row sprite sheets in the CI artifact."""
import json
from pathlib import Path

from PIL import Image, ImageChops

from visitor_forge_2d.volume_animation_preview import run

ROOT = Path(__file__).resolve().parents[1]


def test_animation_exports(tmp_path):
    recipe = json.loads((ROOT/"examples/volumetric_skeleton_pirate_03.json").read_text())
    clips = json.loads((ROOT/"examples/volumetric_skeleton_pirate_03.clips.json").read_text())
    output = tmp_path/"actions"
    manifests = run(recipe, clips, output, size=72)
    for manifest in manifests:
        folder = output/manifest["id"]
        with Image.open(folder/"spritesheet.png") as sheet:
            assert sheet.size == (72*manifest["frameCount"], 72*4)
            assert sheet.mode == "RGBA"
            for row, direction in enumerate(manifest["rowOrder"]):
                for col, name in enumerate(manifest["directions"][direction]):
                    with Image.open(folder/name) as frame:
                        assert frame.getbbox()
                        cell = sheet.crop((col*72,row*72,(col+1)*72,(row+1)*72))
                        assert cell.tobytes() == frame.tobytes()
        with Image.open(folder/"overview.gif") as gif:
            assert gif.n_frames >= 2
            assert (gif.info.get("loop") == 0) == manifest["loop"]
            duration = 0
            first = gif.convert("RGB")
            changed = False
            for index in range(gif.n_frames):
                gif.seek(index)
                duration += gif.info["duration"]
                changed |= bool(ImageChops.difference(first, gif.convert("RGB")).getbbox())
            assert changed
            assert duration == manifest["frameCount"]*manifest["frameDurationMs"]
        assert not manifest["artApproved"]
    from shutil import copytree
    copytree(output, Path("out/browser-review/actions-v3"), dirs_exist_ok=True)
