"""Opt-in abysmal material study; old recipe and shape remain independent."""
import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_materials import shade, settings
from visitor_forge_2d.volumetric import mesh, render, DIRECTIONS

ROOT = Path(__file__).resolve().parents[1] / "examples"


def load(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def test_opt_in_shading():
    rgb=(90,140,180)
    n=(0,0,1)
    light=n
    edge=(1,0,0)
    args=(.25,.5,0,1)
    front=shade(rgb,{},(0,0,0),n,light,n,*args)
    assert shade(rgb,{"rimStrength":.5},(0,0,0),n,light,n,*args)==front
    assert shade(rgb,{"rimStrength":.5},(0,0,0),n,light,edge,*args)[2]>front[2]
    shaded=shade(rgb,{},(0,0,0),n,light,n,.3,.5,0,.25)
    assert shade(rgb,{"shadowAmbient":.8},(0,0,0),n,light,n,.3,.5,0,.25)[2]<shaded[2]
    assert shade(rgb,{"shadowAmbient":.8},(0,0,0),n,light,n,*args)==front
    assert shade(rgb,{"toneSteps":3},(0,0,0),n,light,n,.25,.4,0,1)==(45,70,90,255)
    assert shade(rgb,{"rimStrength":0,"shadowAmbient":0},(0,0,0),n,light,n,*args)==front


@pytest.mark.parametrize("field,value",[
    ("rimStrength",1.1),("rimPower",0),("shadowAmbient",True),
    ("toneSteps",1),("toneSteps",3.0),("toneSteps",17),
])
def test_invalid_stylization(field,value):
    recipe=load("volumetric_skeleton_pirate_03")
    recipe["materialProfiles"]["bone"][field]=value
    with pytest.raises(ValueError,match=field):
        mesh(recipe)
    with pytest.raises(ValueError,match=field):
        settings(recipe)


def test_study_retains_shape_and_alpha():
    old=load("volumetric_skeleton_pirate_03")
    new=load("volumetric_abyssal_pirate_04_material_study")
    assert new["parts"]==old["parts"] and new["camera"]==old["camera"]
    assert new["assetId"]!=old["assetId"]
    assert new["materials"]!=old["materials"]
    baseline=copy.deepcopy(old)
    triangles=mesh(old)
    assert mesh(new)==triangles
    for direction in DIRECTIONS:
        a=render(old,triangles,direction,64)
        b=render(new,triangles,direction,64)
        assert a.getchannel("A").tobytes()==b.getchannel("A").tobytes()
        assert a.tobytes()!=b.tobytes()
    assert old==baseline
