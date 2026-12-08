"""Native radial geometry tests, no rasterization."""
import math
from collections import Counter

import pytest

from visitor_forge_2d.volume_geometry import cross, subtract, frustum
from visitor_forge_2d.volumetric import mesh
from visitor_forge_2d.volume_worker import execute


@pytest.mark.parametrize("bottom,top,sides", [(1, 1, 4), (1, .25, 7),
    (1, 0, 4), (0, 1, 6), (1, 1, 36), (.1, .2, 128)])
def test_closed_non_degenerate_outward_mesh(bottom, top, sides):
    vertices, faces = frustum(bottom, top, 2, sides)
    edges = Counter(tuple(sorted((a, b))) for face in faces
                    for a, b in zip(face, face[1:] + face[:1]))
    assert set(edges.values()) == {2}
    assert len(vertices) - len(edges) + len(faces) == 2
    assert len(set(vertices)) == len(vertices)
    signed_volume = 0
    for a, b, c in faces:
        va, vb, vc = (vertices[i] for i in (a, b, c))
        assert math.hypot(*cross(subtract(vb, va), subtract(vc, va))) > 1e-10
        signed_volume += sum(x*y for x,y in zip(va, cross(vb, vc))) / 6
    area_factor = sides * math.sin(math.tau / sides) / 2
    assert signed_volume == pytest.approx(2 * area_factor *
                                          (bottom**2 + bottom*top + top**2) / 3)


def recipe(**overrides):
    part = {"id": "blade", "kind": "cylinder", "material": "steel",
            "center": [0, 0, 1], "radius": .2, "height": 1.5,
            "sides": 4, "scale": [1, .22, 1]}
    part.update(overrides)
    return {"contract": "A7_VOLUMETRIC_V1", "materials": {"steel": [80, 90, 100]},
            "camera": {"elevation": 28, "span": 3, "target": [0, 0, 1]},
            "parts": [part]}


def test_scaled_cylinder_and_native_worker():
    r = recipe(rotation=[0, 0, 90])
    triangles = mesh(r)
    assert len(triangles) == 12
    points = [v for _, _, face in triangles for v in face]
    extents = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    assert extents == pytest.approx([.088, .4, 1.5])
    result = execute({"contract": "A7_WORKER_REQUEST_V1", "operation": "inspect", "recipe": r})
    assert result["triangles"] == len(triangles)
    assert result["materials"] == ["steel"]


@pytest.mark.parametrize("invalid", [{"sides": 2}, {"sides": True}, {"radius": 0},
    {"height": 0}, {"scale": [0, 1, 1]}, {"scale": [1, 1, 20]},
    {"phase": 361}, {"radius": float("nan")}])
def test_invalid_geometry_rejected(invalid):
    with pytest.raises(ValueError):
        mesh(recipe(**invalid))


def test_zero_tip_native_frustum():
    r = recipe()
    part = r["parts"][0]
    del part["radius"]
    part.update(kind="frustum", bottomRadius=.2, topRadius=0)
    assert len(mesh(r)) == 6
    part["bottomRadius"] = 0
    with pytest.raises(ValueError):
        mesh(r)
