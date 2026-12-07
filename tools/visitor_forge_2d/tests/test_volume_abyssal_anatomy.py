"""V4 anatomy is independent of the material study and existing V3."""
import json
from pathlib import Path

from visitor_forge_2d.volume_design_form import compile_recipe
from visitor_forge_2d.volumetric import DIRECTIONS, mesh, render

ROOT = Path(__file__).resolve().parents[1] / "examples"


def load(name):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


def test_anatomy_and_form():
    study=load("volumetric_abyssal_pirate_04_material_study")
    recipe=load("volumetric_abyssal_pirate_04")
    form=load("volumetric_abyssal_pirate_04.form")
    assert compile_recipe(form)==recipe
    assert recipe["camera"]==study["camera"]
    assert recipe["assetId"]!=study["assetId"]
    parts={p["id"]:p for p in recipe["parts"]}
    assert len(parts)==len(recipe["parts"])
    assert not any(name.startswith(("rib_", "tooth")) for name in parts)
    assert all(parts[f"tentacle_{i}"]["kind"]=="tube" for i in range(6))
    assert all(parts[f"tentacle_{i}"]["points"][-1][2]<2.3 for i in range(6))
    assert parts["arm_r"]["material"]!=parts["arm_l"]["material"]
    assert "hat_back_fold" in parts and "vest_front" in parts
    assert all(parts[f"sole_{s}"]==next(p for p in study["parts"] if p["id"]==f"sole_{s}") for s in ("r","l"))
    triangles=mesh(recipe)
    assert triangles
    images=[render(recipe,triangles,d,80) for d in DIRECTIONS]
    assert len({im.tobytes() for im in images})==4
    for im in images:
        a=im.getchannel("A").getbbox()
        assert a and 0<a[0]<a[2]<80 and 0<a[1]<a[3]<80
