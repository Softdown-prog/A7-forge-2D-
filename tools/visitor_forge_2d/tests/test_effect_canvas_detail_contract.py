"""Pure contract tests do not require Playwright or Chromium."""
import json
from pathlib import Path

import pytest
from visitor_forge_2d.effects.canvas_detail import validate, run, SCRIPTS
from visitor_forge_2d.effects.export import DIRECTIONS
from importlib.resources import files

ROOT=Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT/"examples"/(name+".json")).read_text())


def test_pilot_allowlist_and_packaged_scripts():
    for name in ("projectile_arrow", "projectile_shot", "projectile_orb"):
        assert validate(load(name)) == DIRECTIONS
    assert validate(load("area_spell_frost")) == ("center",)
    for name in ("area_spell_fire","area_spell_arcane","sword_trail_steel"):
        with pytest.raises(ValueError,match="projectiles and frost"):
            validate(load(name))
    for script in SCRIPTS:
        assert files("visitor_forge_2d.effects").joinpath(script).is_file()


def test_invalid_contract_before_browser(tmp_path):
    recipe=load("projectile_arrow")
    recipe["size"]=1024
    with pytest.raises(ValueError):
        run(recipe,tmp_path/"out")
    assert not (tmp_path/"out").exists()
    recipe=load("area_spell_frost")
    folder=tmp_path/"existing"
    folder.mkdir()
    (folder/"keep").write_text("do not replace")
    with pytest.raises(ValueError,match="empty"):
        run(recipe,folder)
    assert (folder/"keep").read_text()=="do not replace"
