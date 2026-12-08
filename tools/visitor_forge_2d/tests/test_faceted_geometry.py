from collections import Counter
import math
import pytest
from visitor_forge_2d.volume_faceted import faceted


def rings():
    return [{'z':-1,'radial':[.7,.8,.6,.9,.7]},
            {'z':-.2,'radial':[1,.8,.9,.7,1]},
            {'z':1,'radial':[.3,.5,.4,.6,.4]}]


def test_closed_deterministic_oriented_surface():
    vertices,faces=faceted(rings())
    assert (vertices,faces)==faceted(rings())
    assert len(vertices)==17 and len(faces)==30
    directed=Counter((a,b) for f in faces for a,b in zip(f,f[1:]+f[:1]))
    assert all(n==1 and directed[b,a]==1 for (a,b),n in directed.items())
    volume=0
    for a,b,c in faces:
        p,q,r=(vertices[i] for i in (a,b,c))
        u=[q[i]-p[i] for i in range(3)];v=[r[i]-p[i] for i in range(3)]
        normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        assert math.hypot(*normal)>1e-8
        volume+=sum(x*y for x,y in zip(p,normal))/6
    assert volume>0
    assert min(v[2] for v in vertices)==-1 and max(v[2] for v in vertices)==1


@pytest.mark.parametrize('bad', [[],[{'z':0,'radial':[1,1,1]}]*2,
    [{'z':-1,'radial':[1,1,1]},{'z':1,'radial':[1,1,1,1]}],
    [{'z':-1,'radial':[1,0,1]},{'z':1,'radial':[1,1,1]}],
    [{'z':-1,'radial':[1,1,1]},{'z':float('nan'),'radial':[1,1,1]}],
    [{'z':-1,'radial':[True,1,1]},{'z':1,'radial':[1,1,1]}]])
def test_invalid_rings(bad):
    with pytest.raises(ValueError): faceted(bad)
