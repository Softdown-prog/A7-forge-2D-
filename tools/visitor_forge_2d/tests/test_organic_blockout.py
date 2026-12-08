import json
from pathlib import Path
import pytest
from visitor_forge_2d.volume_organic import compile_form
from visitor_forge_2d.volumetric import mesh, render


ROOT=Path(__file__).resolve().parents[1]/"projects/terrania/east-coastal"


@pytest.mark.parametrize("name,parts,count",[("03",12,480),("06",31,836)])
def test_organic_pilot_native_render(name,parts,count):
    form=json.loads((ROOT/f"coral-reefs-{name}.organic-form.json").read_text(encoding="utf-8"))
    recipe=compile_form(form)
    triangles=mesh(recipe)
    assert len(recipe["parts"])==parts and len(triangles)==count
    views=[render(recipe,triangles,d,96) for d in ("north","south","east","west")]
    assert all(im.mode=="RGBA" and im.getchannel("A").getbbox() for im in views)
    assert len({im.tobytes() for im in views})==4
    assert views[1].tobytes()==render(recipe,triangles,"south",96).tobytes()
