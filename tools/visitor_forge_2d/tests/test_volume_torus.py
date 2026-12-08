"""Regression for the Terrania inventory ring's native band geometry (issue #177)."""
from collections import Counter
import math

import pytest
from visitor_forge_2d.volume_geometry import torus
from visitor_forge_2d.volumetric import mesh, render, run
from visitor_forge_2d.volume_worker import execute


def recipe(**overrides):
    part = {"id": "band", "kind": "torus", "material": "gold",
            "center": [0, 0, .6], "majorRadius": .55, "minorRadius": .12,
            "majorSegments": 32, "minorSegments": 12}
    part.update(overrides)
    return {"contract": "A7_VOLUMETRIC_V1", "assetId": "terrania-ring-band",
            "materials": {"gold": [227, 182, 71]},
            "camera": {"elevation": 89, "span": 2, "target": [0, 0, .6]},
            "parts": [part]}


def test_native_torus_closed_mesh():
    vertices, faces = torus(.55, .12, 32, 12)
    assert len(vertices) == 384
    assert len(faces) == 768
    edges = Counter(tuple(sorted((a, b))) for f in faces
                    for a, b in zip(f, f[1:] + f[:1]))
    assert set(edges.values()) == {2}
    assert min(math.hypot(x, y) for x, y, z in vertices) == pytest.approx(.43)
    assert max(math.hypot(x, y) for x, y, z in vertices) == pytest.approx(.67)
    assert len(mesh(recipe())) == 768


def test_native_torus_preserves_hole_and_worker_export(tmp_path):
    r = recipe()
    image = render(r, mesh(r), "south", 96)
    assert image.mode == "RGBA"
    assert image.getpixel((48, 48))[3] == 0
    assert image.getchannel("A").getbbox() is not None
    original_orientation = recipe(rotation=[75, 0, 0])
    request = {"contract": "A7_WORKER_REQUEST_V1", "operation": "render",
               "recipe": original_orientation, "size": 64}
    result = execute(request, tmp_path)
    assert result["triangles"] == 768
    assert set(result["views"]) == {"north", "south", "east", "west"}
    assert all(height > 0 for height in result["views"].values())
    assert (tmp_path / "model.obj").is_file()
    assert (tmp_path / "model.mtl").is_file()


@pytest.mark.parametrize("overrides", [
    {"minorRadius": .55}, {"minorRadius": 0}, {"majorRadius": -1},
    {"majorSegments": 2}, {"minorSegments": 33}, {"majorSegments": True},
    {"rotation": [0, 0]}, {"majorRadius": 9, "minorRadius": 2},
])
def test_invalid_torus_is_rejected(overrides):
    with pytest.raises(ValueError):
        mesh(recipe(**overrides))
