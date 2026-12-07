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


def generic_creature():
    names = ["body", "head_left", "head_center", "head_right", "tail"]
    form = template(names)
    form["recipe"].update(assetId="region_form_creature_test",
                          camera={"elevation": 28, "span": 5, "target": [0, 0, 1.5]},
                          materials={"green": [55, 110, 65]})
    for index, name in enumerate(names):
        form["regions"][name] = {
            "state": "present", "description": name,
            "parts": [{"id": name, "kind": "ellipsoid", "material": "green",
                       "center": [(index - 2) * 0.3, 0, 1.2],
                       "radii": [0.2, 0.3, 0.4]}],
        }
    return form


def test_generic_regions_compile_without_humanoid_fields():
    form = generic_creature()
    before = copy.deepcopy(form)
    assert assess(form)["readyToCompile"]
    assert [p["id"] for p in compile_recipe(form)["parts"]] == form["regionSchema"]
    assert form == before
    assert assess(form)["artApproved"] is False


def test_generic_region_schema_rejects_omissions_and_duplicates():
    form = generic_creature()
    del form["regions"]["head_left"]
    with pytest.raises(ValueError, match="Every named region"):
        assess(form)
    with pytest.raises(ValueError, match="duplicate"):
        template(["body", "body"])
    with pytest.raises(ValueError, match="regionSchema"):
        template([])
    form = generic_creature()
    form["regions"]["head_left"]["state"] = "pending"
    assert not assess(form)["readyToCompile"]
    form = pilot()
    form["regionSchema"] = ["head"]
    with pytest.raises(ValueError, match="fixed regions"):
        assess(form)


def test_generic_schema_preserves_explicit_part_order():
    form = generic_creature()
    form["partOrder"] = list(reversed(form["regionSchema"]))
    assert [p["id"] for p in compile_recipe(form)["parts"]] == form["partOrder"]
