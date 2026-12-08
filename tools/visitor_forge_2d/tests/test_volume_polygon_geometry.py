from collections import Counter
import math
import pytest
from visitor_forge_2d.volume_polygon_geometry import polygon_solid
from visitor_forge_2d.volume_geometry import cross, subtract
from visitor_forge_2d.volume_worker import execute
from visitor_forge_2d.volume_source_inspection import probe_polygon

L = [[0,0,0],[2,0,0],[2,1,0],[1,1,0],[1,2,0],[0,2,0]]


@pytest.mark.parametrize("points", [L,list(reversed(L)),[[x,0,y] for x,y,z in L]])
def test_concave_closed_mesh(points):
    vertices,faces = polygon_solid(points,.4)
    assert len(vertices)==2*len(points)
    assert len(faces)==4*len(points)-4
    edge_counts=Counter(tuple(sorted((a,b))) for f in faces
                        for a,b in zip(f,f[1:]+f[:1]))
    assert set(edge_counts.values())=={2}
    volume=0
    for i,j,k in faces:
        a,b,c=(vertices[x] for x in (i,j,k))
        assert math.hypot(*cross(subtract(b,a),subtract(c,a)))>0
        volume+=sum(x*y for x,y in zip(a,cross(b,c)))/6
    assert volume==pytest.approx(1.2)


def test_native_worker_and_source_probe(tmp_path):
    args={"pts":L,"thick":.4,"solidifyOffset":0,"loc":[0,0,1],"rot":[0,0,0]}
    assert probe_polygon(args)==20
    recipe={"contract":"A7_VOLUMETRIC_V1","materials":{"m":[10,20,30]},
            "camera":{"elevation":28,"span":4,"target":[0,0,1]},
            "parts":[{"id":"p","kind":"polygonSolid","material":"m","points":L,
                      "thickness":.4,"offset":1,"center":[0,0,1]}]}
    result=execute({"contract":"A7_WORKER_REQUEST_V1","operation":"inspect","recipe":recipe},tmp_path)
    assert result["triangles"]==20
    assert not list(tmp_path.iterdir())
    vertices,_=polygon_solid(L,.4,offset=1)
    assert min(p[2] for p in vertices)==0
    assert max(p[2] for p in vertices)==pytest.approx(.4)


@pytest.mark.parametrize("points", [
    [[0,0,0],[1,1,0],[0,1,0],[1,0,0]],
    [[0,0,0],[2,0,0],[2,1,.1],[0,1,0]],
    [[0,0,0],[1,0,0],[0,0,0]],
])
def test_invalid_geometry_not_repaired(points):
    with pytest.raises(ValueError):
        polygon_solid(points,.1)
