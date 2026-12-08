"""Integration of the static faceted primitive through the existing native worker."""
import json
from pathlib import Path

import pytest
from visitor_forge_2d.volumetric import mesh, render
from visitor_forge_2d.volume_worker import execute

PILOT = Path(__file__).resolve().parents[1] / "projects/terrania/east-coastal/large-boulders-01.blockout.json"


def test_pilot_native_mesh_and_worker(tmp_path):
    recipe = json.loads(PILOT.read_text(encoding="utf-8"))
    triangles = mesh(recipe)
    assert len(triangles) == 180
    assert len({name for name, material, points in triangles}) == 5
    assert min(p[2] for _, _, points in triangles for p in points) == pytest.approx(0)
    image = render(recipe, triangles, "south", 96)
    assert image.mode == "RGBA" and image.getchannel("A").getbbox()
    result = execute({"contract": "A7_WORKER_REQUEST_V1", "operation": "render",
                      "recipe": recipe, "size": 64}, tmp_path)
    assert result["triangles"] == 180
    assert set(result["views"]) == {"north", "south", "east", "west"}
    assert all(result["views"].values())
    assert (tmp_path / "model.obj").is_file()


def test_validation_rejects_invalid_profile():
    recipe = json.loads(PILOT.read_text(encoding="utf-8"))
    recipe["parts"][0]["rings"][1]["radial"] = [1, 1, 1]
    with pytest.raises(ValueError, match="rings"):
        mesh(recipe)
