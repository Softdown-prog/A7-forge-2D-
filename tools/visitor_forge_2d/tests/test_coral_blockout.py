import json
from pathlib import Path
from visitor_forge_2d.volume_branching import compile_form
from visitor_forge_2d.volumetric import mesh, render


ROOT=Path(__file__).resolve().parents[1]/"projects/terrania/east-coastal"


def test_coral_pilot_native_render():
    form=json.loads((ROOT/"coral-reefs-01.branch-form.json").read_text())
    recipe=compile_form(form)
    assert recipe==json.loads((ROOT/"coral-reefs-01.blockout.json").read_text())
    triangles=mesh(recipe)
    assert len(recipe["parts"])==15 and len(triangles)==636
    assert len({p for p,_,_ in triangles})==15
    views=[render(recipe,triangles,d,96) for d in ("north","south","east","west")]
    assert all(im.mode=="RGBA" and im.getchannel("A").getbbox() for im in views)
    assert len({im.tobytes() for im in views})==4
    assert views[1].tobytes()==render(recipe,triangles,"south",96).tobytes()
