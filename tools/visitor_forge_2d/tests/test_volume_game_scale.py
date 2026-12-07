"""Scale is independent of frame extent, creature class and animation pose."""
import copy

import pytest

from visitor_forge_2d.volume_game_scale import plan_scale, projected_bounds
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render


def fixture():
    recipe = {"contract":"A7_VOLUMETRIC_V1","materials":{"green":[30,150,60]},
              "camera":{"elevation":28,"span":5,"target":[0,0,1]},
              "parts":[{"id":"body","kind":"box","material":"green",
                        "center":[0,0,1],"radii":[.5,.25,1]}]}
    return recipe, mesh(recipe)


def moved(triangles, dx, dz):
    return [(p,m,tuple((x+dx,y,z+dz) for x,y,z in vs)) for p,m,vs in triangles]


@pytest.mark.parametrize("height", [48,96,160])
def test_requested_silhouette_and_fixed_scale(height):
    recipe, triangles = fixture()
    camera = copy.deepcopy(recipe["camera"])
    other = moved(triangles,.7,.3)
    plan = plan_scale(camera, triangles, [other], height)
    assert camera == recipe["camera"]
    assert plan["referenceHeightsPx"]["south"] == pytest.approx(height)
    assert plan["size"]/plan["camera"]["span"] == pytest.approx(plan["pixelsPerUnit"])
    assert plan["size"] % 8 == 0
    for pose in (triangles, other):
        bounds = projected_bounds(camera, pose)
        for d in DIRECTIONS:
            b = bounds[d]
            assert all(abs(v)*plan["pixelsPerUnit"] <= plan["size"]/2-4+1e-9 for v in b)
            image = render({**recipe,"camera":plan["camera"]},pose,d,plan["size"])
            box = image.getbbox()
            assert box and min(box[0],box[1],plan["size"]-box[2],plan["size"]-box[3]) >= 3
            if pose is triangles and d == "south":
                assert abs(box[3]-box[1]-height) <= 2


def test_extra_motion_changes_frame_not_scale_or_relative_origin():
    recipe, triangles = fixture()
    a = plan_scale(recipe["camera"],triangles,[],96)
    b = plan_scale(recipe["camera"],triangles,[moved(triangles,2,0)],96)
    assert b["size"] > a["size"]
    assert a["pixelsPerUnit"] == b["pixelsPerUnit"]
    for d in DIRECTIONS:
        assert [x-a["size"]/2 for x in a["groundOriginPx"][d]] == pytest.approx(
            [x-b["size"]/2 for x in b["groundOriginPx"][d]])


def test_reject_unsupported_size_instead_of_shrinking():
    recipe, triangles = fixture()
    with pytest.raises(ValueError,match="preserve requested scale"):
        plan_scale(recipe["camera"],triangles,[],192,max_size=64)
    with pytest.raises(ValueError,match="empty pose"):
        plan_scale(recipe["camera"],[],[],96)
    with pytest.raises(ValueError,match="positive integer"):
        plan_scale(recipe["camera"],triangles,[],True)


def test_native_frame_ceiling_and_supersampling_guard():
    from visitor_forge_2d.volumetric import MAX_FRAME_SIZE
    recipe, triangles = fixture()
    assert MAX_FRAME_SIZE == 1024
    with pytest.raises(ValueError,match="Size outside"):
        render(recipe,triangles,"south",1025)
    with pytest.raises(ValueError,match="Supersampled raster"):
        render(recipe,triangles,"south",1024,supersample=2)
    with pytest.raises(ValueError,match="frame size limit"):
        plan_scale(recipe["camera"],triangles,[],96,max_size=1025)
