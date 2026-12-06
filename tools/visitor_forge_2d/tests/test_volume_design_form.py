import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.volume_design_form import assess, compile_recipe, template
from visitor_forge_2d.volume_worker import digest

ROOT = Path(__file__).resolve().parents[1] / "examples"


def pilot():
    return json.loads((ROOT / "volumetric_skeleton_pirate_01.form.json").read_text(encoding="utf-8"))


def test_real_pirate_roundtrip():
    original = json.loads((ROOT / "volumetric_skeleton_pirate_01.json").read_text(encoding="utf-8"))
    form = pilot()
    assert assess(form)["readyToCompile"]
    assert compile_recipe(form) == original
    assert digest(compile_recipe(form)) == digest(original)
    assert assess(form)["artApproved"] is False


def test_blank_and_omission():
    form = template()
    assert len(assess(form)["pending"]) == 12
    with pytest.raises(ValueError, match="Incomplete"):
        compile_recipe(form)
    form = pilot()
    del form["regions"]["face"]
    with pytest.raises(ValueError, match="Every named region"):
        assess(form)


def test_pending_and_absence_require_explicit_decisions():
    form = pilot()
    form["regions"]["neck"]["state"] = "pending"
    assert not assess(form)["readyToCompile"]
    form = pilot()
    form["regions"]["neck"]["description"] = ""
    assert not assess(form)["readyToCompile"]
    form = pilot()
    form["regions"]["head"]["state"] = "absent"
    assert not assess(form)["readyToCompile"]


def test_duplicate_and_native_validation():
    form = pilot()
    form["regions"]["face"]["parts"].append(copy.deepcopy(form["regions"]["head"]["parts"][0]))
    with pytest.raises(ValueError, match="Duplicate"):
        assess(form)
    form = pilot()
    form["regions"]["head"]["parts"][0]["material"] = "missing"
    with pytest.raises(ValueError, match="Unknown material"):
        compile_recipe(form)


def test_edit_is_explicit_and_non_mutating():
    form = pilot()
    before = copy.deepcopy(form)
    compiled = compile_recipe(form)
    compiled["parts"][0]["radii"][0] = 0.5
    assert form == before
    form["regions"]["head"]["parts"][0]["radii"][0] = 0.5
    assert digest(compile_recipe(form)) != digest(compile_recipe(before))
