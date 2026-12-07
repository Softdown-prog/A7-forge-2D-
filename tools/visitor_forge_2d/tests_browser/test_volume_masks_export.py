"""Publish real procedural mask previews with the existing CI artifact."""
import json
from pathlib import Path

from visitor_forge_2d.volume_masks import run

ROOT = Path(__file__).resolve().parents[1]


def test_publish_pirate_masks():
    recipe, definition = (json.loads((ROOT/f"examples/volumetric_skeleton_pirate_03{suffix}.json").read_text())
                          for suffix in ("", ".masks"))
    manifest = run(recipe, definition, Path("out/browser-review/masks-v3"), size=72)
    assert len(manifest["views"]) == 4
    assert manifest["artApproved"] is False
