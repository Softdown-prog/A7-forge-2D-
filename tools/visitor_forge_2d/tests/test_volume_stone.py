import copy
import json
from pathlib import Path
import pytest
from visitor_forge_2d.volumetric import mesh, render

ROOT=Path(__file__).resolve().parents[1]/"projects/terrania/east-coastal"


def load(name="large-boulders-01.blockout.json"):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def test_appearance_changes_without_geometry_or_alpha_changes():
    stone=load()
    plain=copy.deepcopy(stone); plain.pop("materialProfiles")
    moss=load("large-boulders-01.moss-study.json")
    tris=mesh(plain)
    assert tris==mesh(stone)==mesh(moss)
    a,b,c=(render(r,tris,"south",64) for r in (plain,stone,moss))
    assert a.getchannel("A").tobytes()==b.getchannel("A").tobytes()==c.getchannel("A").tobytes()
    assert a.tobytes()!=b.tobytes() and b.tobytes()!=c.tobytes()
    assert c.tobytes()==render(moss,tris,"south",64).tobytes()


def test_moss_only_still_varies_spatially():
    moss=load("large-boulders-01.moss-study.json")
    for p in moss["materialProfiles"].values(): p["contrast"]=0
    plain=copy.deepcopy(moss)
    for p in plain["materialProfiles"].values(): p["mossCoverage"]=0
    tris=mesh(moss)
    a,b=render(moss,tris,"south",64),render(plain,tris,"south",64)
    assert a.tobytes()!=b.tobytes()
    assert a.getchannel("A").tobytes()==b.getchannel("A").tobytes()


@pytest.mark.parametrize("profile",[
    {"texture":"stone","mossCoverage":.5},
    {"texture":"plain","mossCoverage":.5,"mossColor":[40,80,30]},
    {"texture":"stone","mossCoverage":1.1,"mossColor":[40,80,30]},
    {"texture":"stone","mossCoverage":.5,"mossColor":[True,80,30]},
])
def test_invalid_moss_profile(profile):
    r=load(); r["materialProfiles"]["stone_light"]=profile
    with pytest.raises(ValueError): mesh(r)
