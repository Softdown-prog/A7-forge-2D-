import copy
import json
from pathlib import Path

import pytest
from PIL import Image
from visitor_forge_2d.effects.projectiles import DIRECTIONS, render, run, validate

ROOT=Path(__file__).resolve().parents[1]


def recipe(kind):
    return json.loads((ROOT/"examples"/("projectile_"+kind+".json")).read_text())


@pytest.mark.parametrize("kind",["arrow","shot","orb"])
def test_projectile_export(kind,tmp_path):
    spec=recipe(kind)
    original=copy.deepcopy(spec)
    result=run(spec,tmp_path/"first")
    assert spec==original
    assert result["rowOrder"]==list(DIRECTIONS)
    assert not result["runtimePromotion"]
    with Image.open(tmp_path/"first"/"rgba8888.png") as full, Image.open(tmp_path/"first"/"rgb565.png") as reduced:
        size=spec["size"]
        assert full.size==reduced.size==(size*spec["frameCount"],size*8)
        assert full.getchannel("A").tobytes()==reduced.getchannel("A").tobytes()
        for row,d in enumerate(DIRECTIONS):
            for frame in range(spec["frameCount"]):
                cell=full.crop((frame*size,row*size,(frame+1)*size,(row+1)*size))
                assert cell.tobytes()==render(spec,d,frame).tobytes()
                alpha=cell.getchannel("A")
                assert alpha.getbbox()
                assert all(alpha.getpixel(p)==0 for p in [(0,0),(size-1,0),(0,size-1),(size-1,size-1)])
        assert len(set(full.getchannel("A").getdata()))>2
    assert render(spec,"east",0).tobytes()!=render(spec,"east",2).tobytes()
    assert render(spec,"east",0).tobytes()!=render(spec,"west",0).tobytes()
    assert all(f["bytes"]<=result["budgetBytes"] for f in result["formats"].values())
    with pytest.raises(ValueError):
        run(spec,tmp_path/"first")


@pytest.mark.parametrize("field,value",[("size",True),("size",1024),("frameCount",0),
    ("kind","unknown"),("assetId","../bad"),("baseColor",[0,256,2]),("frameDurationMs",0)])
def test_invalid(field,value):
    spec=recipe("orb")
    spec[field]=value
    with pytest.raises(ValueError):
        validate(spec)
