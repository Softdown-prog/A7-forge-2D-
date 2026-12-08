"""Mathematical and native worker regression; no PNG or raster generation."""
from collections import Counter
import math

import pytest

from visitor_forge_2d.volume_curved_geometry import icosphere, sample_bezier, bezier_tube
from visitor_forge_2d.volume_geometry import cross, subtract
from visitor_forge_2d.volumetric import mesh
from visitor_forge_2d.volume_worker import execute


def edges(faces):
    return Counter(tuple(sorted((a, b))) for f in faces
                   for a, b in zip(f, f[1:] + f[:1]))


@pytest.mark.parametrize("level", [1, 2, 3, 4, 5])
def test_icosphere_topology_and_radius(level):
    vertices, faces = icosphere(level)
    assert len(faces) == 20 * 4 ** (level - 1)
    assert len(vertices) == len(faces) // 2 + 2
    assert set(edges(faces).values()) == {2}
    for v in vertices:
        assert math.hypot(*v) == pytest.approx(1)
    for i, j, k in faces:
        a,b,c = (vertices[n] for n in (i,j,k))
        assert sum(x*y for x,y in zip(a,cross(subtract(b,a),subtract(c,a)))) > 0


def test_explicit_cubic_curve_knots_and_radius():
    points = [(0,0,0),(2,0,0)]
    left = [(0,0,0),(2,2,0)]
    right = [(0,2,0),(2,0,0)]
    path, radii = sample_bezier(points, [.2,.6], 4, left, right)
    assert path[2] == pytest.approx((1,1.5,0))
    assert path[-1] == points[-1]
    assert radii == pytest.approx([.2,.3,.4,.5,.6])


def test_auto_handles_and_caps():
    points = [(0,0,0),(1,0,1),(1,1,2)]
    path,radii = sample_bezier(points,[.3,.2,.1],10)
    assert len(path) == 21 and path[10] == points[1]
    assert radii[10] == .2
    vertices,faces = bezier_tube(points,[.3,.2,.1],10,4)
    assert len(vertices) == 21*20
    assert len(faces) == 20*20*2 + 36
    assert set(edges(faces).values()) == {2}
    _, uncapped = bezier_tube(points,[.3,.2,.1],10,4,fill_caps=False)
    assert sum(v == 1 for v in edges(uncapped).values()) == 40


def recipe(part):
    return {"contract":"A7_VOLUMETRIC_V1","materials":{"m":[90,100,110]},
            "camera":{"elevation":28,"span":4,"target":[0,0,1]},
            "parts":[{"id":"part","material":"m",**part}]}


def test_native_icosphere_and_bezier_inspect(tmp_path):
    for part, expected in [
        ({"kind":"icosphere","center":[0,0,1],"radii":[1,.5,.25],
          "subdivisions":3,"rotation":[0,0,90]},320),
        ({"kind":"bezierTube","points":[[0,0,0],[1,0,1],[1,1,2]],
          "radii":[.3,.2,.1],"resolution":10,"bevelResolution":4},836)]:
        result = execute({"contract":"A7_WORKER_REQUEST_V1","operation":"inspect",
                          "recipe":recipe(part)},tmp_path)
        assert result["triangles"] == expected
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("change", [{"resolution":0},{"resolution":33},
    {"bevelResolution":8},{"fillCaps":1},{"leftHandles":[[0,0,0],[1,1,1]]}])
def test_reject_invalid_curve(change):
    part = {"kind":"bezierTube","points":[[0,0,0],[1,1,1]],"radii":[.3,.1],
            "resolution":10,"bevelResolution":4,**change}
    with pytest.raises(ValueError):
        mesh(recipe(part))


def test_reject_over_budget_without_reducing_resolution():
    r = recipe({"kind":"bezierTube","points":[[0,0,i/4] for i in range(64)],
        "radii":[.1]*64,"resolution":32,"bevelResolution":7})
    r["parts"] = [{**r["parts"][0],"id":f"part{i}"} for i in range(3)]
    with pytest.raises(ValueError,match="300000 triangles"):
        mesh(r)


def test_reject_invalid_icosphere_subdivision():
    for level in (0,6,True):
        with pytest.raises(ValueError):
            mesh(recipe({"kind":"icosphere","center":[0,0,0],"radii":[1,1,1],
                         "subdivisions":level}))
