import json
from pathlib import Path

import pytest
from visitor_forge_2d.volumetric import mesh, render, run, DIRECTIONS

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "volumetric_skeleton_pirate_01.json"


def pilot():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_four_views_are_deterministic_and_distinct(tmp_path):
    recipe = pilot()
    triangles = mesh(recipe)
    views = [render(recipe, triangles, d, 96) for d in DIRECTIONS]
    assert len({v.tobytes() for v in views}) == 4
    assert all(v.mode == "RGBA" and v.getbbox() for v in views)
    assert all(v.getpixel((0,0))[3] == 0 for v in views)
    assert views[0].tobytes() == render(recipe, triangles, "south", 96).tobytes()
    manifest = run(recipe, tmp_path, 96)
    assert manifest["triangles"] == len(triangles)
    assert not manifest["runtimePromotion"]
    assert (tmp_path / "model.obj").read_text().count("\nf ") == len(triangles)
    assert (tmp_path / "model.mtl").is_file()


def test_depth_is_not_draw_order():
    recipe = {"contract":"A7_VOLUMETRIC_V1","materials":{"near":[255,0,0],"far":[0,0,255]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"near","kind":"box","material":"near","center":[0,-.5,1],"radii":[.3,.3,.3]},
                       {"id":"far","kind":"box","material":"far","center":[0,.5,1],"radii":[.3,.3,.3]}]}
    triangles = mesh(recipe)
    a = render(recipe, triangles, "south", 96)
    b = render(recipe, list(reversed(triangles)), "south", 96)
    assert a.tobytes() == b.tobytes()
    r,g,b,alpha = a.getpixel((48,48))
    assert r > b and alpha == 255


def test_invalid_recipe():
    recipe = pilot()
    recipe["parts"][0]["radii"][0] = 0
    with pytest.raises(ValueError):
        mesh(recipe)


def test_tube_is_closed_and_rotation_is_xyz():
    from collections import Counter
    from visitor_forge_2d.volume_geometry import tube, rotate_xyz
    vertices, faces = tube([(0,0,0),(0,0,1),(1,0,2)],[.2,.15,.1],12)
    edges = Counter(tuple(sorted((a,b))) for face in faces for a,b in zip(face,face[1:]+face[:1]))
    assert len(vertices)==36
    assert set(edges.values())=={2}
    assert rotate_xyz((0,1,0),(90,0,0)) == pytest.approx((0,0,1))
    assert rotate_xyz((1,0,0),(0,0,90)) == pytest.approx((0,1,0))


def test_antialias_and_welded_export(tmp_path):
    recipe = {"contract":"A7_VOLUMETRIC_V1","materials":{"bone":[200,150,100]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"tube","kind":"tube","material":"bone","points":[[0,0,0],[0,0,1],[1,0,2]],"radii":[.2,.15,.1]}]}
    manifest=run(recipe,tmp_path,64,supersample=3)
    from PIL import Image
    with Image.open(tmp_path/"south.png") as image:
        assert image.size==(64,64)
        assert any(0<a<255 for a in image.getchannel("A").getdata())
    obj=(tmp_path/"model.obj").read_text().splitlines()
    assert sum(line.startswith("v ") for line in obj)==36
    assert manifest["directions"]["south"]["opaqueHeight"]>0
    assert manifest["supersample"]==3


def test_material_profiles_and_shadows():
    from visitor_forge_2d.volume_materials import shade, ShadowMap, settings
    rgb=(100,150,200)
    n=(0,0,1)
    light=(0,0,1)
    args=(n,light,n,.3,.7,.3,1)
    profile={"texture":"grain","frequency":10,"contrast":.3}
    assert shade(rgb,profile,(0,0,0),*args) != shade(rgb,profile,(.1,0,0),*args)
    assert shade(rgb,{"emission":.8},(0,0,0),n,light,n,.1,.1,0,1)[2] > shade(rgb,{},(0,0,0),n,light,n,.1,.1,0,1)[2]
    tri=[("block","bone",((-1,-1,1),(1,-1,1),(0,1,1)))]
    shadow=ShadowMap(tri,light,64)
    assert shadow.visibility((0,0,0),n)<1
    assert shadow.visibility((0,0,2),n)==1
    recipe=pilot()
    recipe["materialProfiles"]["bone"]["roughness"]=2
    with pytest.raises(ValueError):
        settings(recipe)
