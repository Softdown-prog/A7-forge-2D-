"""Authored knight static pilot; independent of the concurrent IK changes."""
import copy
import json
from pathlib import Path
from time import perf_counter

from visitor_forge_2d.reference_fit import fit
from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_game_scale import plan_scale
from visitor_forge_2d.volume_masks import validate_spec, view_masks
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"
KNIGHT = ROOT / "knight"


def read(name):
    return json.loads((KNIGHT / name).read_text(encoding="utf-8"))


def test_knight_authored_recipe_and_four_view_masks():
    recipe = read("knight_v01.recipe.json")
    form = read("knight_v01.form.json")
    spec = read("knight_v01.masks.json")
    assert compile_recipe(form) == recipe
    validate_spec(recipe,spec)
    profile = json.loads((ROOT/"project.json").read_text())
    assert recipe["camera"]["elevation"] == profile["camera"]["elevation"]
    triangles = mesh(recipe)
    plan = plan_scale(recipe["camera"],triangles,[],96)
    posed = {**recipe,"camera":plan["camera"],"lighting":profile["lighting"]}
    seen = set()
    views = []
    for direction in profile["export"]["directions"]:
        beauty, ids, masks = view_masks(posed,triangles,spec,direction,plan["size"])
        bounds = beauty.getbbox()
        assert bounds and min(bounds[0],bounds[1],beauty.width-bounds[2],beauty.height-bounds[3])>=1
        if direction=="south":
            assert abs(bounds[3]-bounds[1]-96)<=2
        for family in masks.values():
            assert list(map(sum,zip(*(m.getdata() for m in family.values()))))==list(beauty.getchannel("A").getdata())
        seen.update(name for name,mask in masks["slots"].items() if mask.getbbox())
        views.append(beauty.tobytes())
    assert seen==set(spec["slots"])
    assert len(set(views))==4


def test_knight_multiframe_fit_pilot(capsys):
    recipe = read("knight_v01.recipe.json")
    original = copy.deepcopy(recipe)
    report = read("reference.summary.json")
    detail = read("reference.detail.json")
    groups = read("reference.fit-groups.json")
    start = perf_counter()
    result = fit(recipe,report,"idle",0,"south",groups,96,detail=detail,
                 rounds=3,additional_indices=[1,2,3,4,5])
    assert recipe==original
    assert result["renderAttempts"]<=25
    assert result["referenceIndices"]==list(range(6))
    assert result["bestIou"]>=result["baseline"]["iou"]
    assert not result["artApproved"] and not result["runtimePromotion"]
    with capsys.disabled():
        print("A7_KNIGHT_FIT_METRICS "+json.dumps({
            "baselineIou":result["baseline"]["iou"],"bestIou":result["bestIou"],
            "factors":result["finalGroupFactors"],"roundHistory":result["roundHistory"],
            "renderAttempts":result["renderAttempts"],
            "elapsedSeconds":round(perf_counter()-start,3)
        },sort_keys=True),flush=True)
