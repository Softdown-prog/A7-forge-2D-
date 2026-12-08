"""Static revision review and wizard V02 contracts."""
import copy
import json
from pathlib import Path

import pytest
from visitor_forge_2d.reference_review import compare
from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volume_masks import validate_spec

ROOT=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"wizard"


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def test_wizard_v02_preserves_parts_and_recolor_policy():
    old=read("wizard_v01.recipe.json")
    recipe=read("wizard_v02.recipe.json")
    assert compile_recipe(read("wizard_v02.form.json"))==recipe
    spec=read("wizard_v02.masks.json")
    validate_spec(recipe,spec)
    assert set(spec["slots"])=={"robe_and_cape","hat","fixed"}
    assert {p["id"] for p in old["parts"]}< {p["id"] for p in recipe["parts"]}
    by_id={p["id"]:p for p in recipe["parts"]}
    assert all(by_id[p]["material"]=="robe" for p in spec["slots"]["robe_and_cape"])
    assert all(by_id[p]["material"]=="hat" for p in spec["slots"]["hat"])
    assert {"hat_buckle","hat_band","staff_crystal","staff_fork_l","staff_fork_r","robe_edge_l","eye_l"}<=set(spec["slots"]["fixed"])
    assert recipe["camera"]==old["camera"]


def test_review_rejects_different_cameras_before_output(tmp_path):
    old=read("wizard_v01.recipe.json")
    new=copy.deepcopy(old)
    new["camera"]["span"]+=1
    spec=read("wizard_v01.masks.json")
    with pytest.raises(ValueError,match="identical authored cameras"):
        compare(old,new,spec,spec,{},None,tmp_path/"review",lighting={})
    assert not (tmp_path/"review").exists()
