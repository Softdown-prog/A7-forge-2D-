"""Export native mask previews for the real pirate into the existing CI artifact."""
import json
from pathlib import Path

from visitor_forge_2d.volume_masks import run

ROOT = Path(__file__).resolve().parents[1] / "examples"


def test_review_masks(tmp_path):
    from shutil import copytree
    recipe = json.loads((ROOT/"volumetric_skeleton_pirate_03.json").read_text())
    spec = json.loads((ROOT/"volumetric_skeleton_pirate_03.masks.json").read_text())
    result = run(recipe, spec, tmp_path/"masks", 80)
    assert result["directions"]["south"]["slots"]["torso"] == "south/slots/torso.png"
    copytree(tmp_path/"masks", Path("out/browser-review/masks-v3"), dirs_exist_ok=True)
