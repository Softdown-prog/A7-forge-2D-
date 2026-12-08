import pytest
from visitor_forge_2d.volume_stone import surface, tint


def test_bounded_deterministic_and_spatially_variable():
    points=[(i/17,j/13,.4) for i in range(-12,13) for j in range(-5,6)]
    values=[surface(p,(0,0,1),12,.8) for p in points]
    assert values==[surface(p,(0,0,1),12,.8) for p in points]
    assert all(-1<=n<=1 and 0<=m<=.8 for n,m in values)
    assert max(n for n,m in values)-min(n for n,m in values)>.5
    assert max(m for n,m in values)>0


def test_moss_opt_in_and_slope_bias():
    p=(0,0,0)
    n,m=surface(p,(0,0,1),10,1)
    assert m>0
    assert surface(p,(0,0,-1),10,1)[1]<m
    assert surface(p,(0,0,1),10,0)==(n,0)
    assert surface(p,(0,0,1),10,.5)[1]==pytest.approx(m*.5)


def test_tint_preserves_endpoints():
    a,b=(100,90,80),(40,90,30)
    assert tint(a,b,0)==a and tint(a,b,1)==b
    assert tint(a,b,.5)==(70,90,55)
