from copy import deepcopy

from PIL import Image
import pytest

from visitor_forge_2d import dataset_character_visual_review as review
from visitor_forge_2d import dataset_character_pilot as pilot
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_models import IDS,prediction
from test_dataset_character_rig import fixture


def test_raster_metrics_native_pixels():
    im=Image.new("RGBA",(8,8))
    im.paste((100,100,100,255),(2,2,6,6))
    im.putpixel((0,0),(200,200,200,255))
    r=review.raster_metrics(im)
    assert r["foregroundPixels"]==17 and r["components8"]==2
    assert r["largestComponentFraction"]==16/17 and r["marginPx"]==0
    assert r["foregroundRgbCount"]==2 and r["silhouetteMirrorIoU"]==16/18


def test_style_expectations_diagnostic():
    rig,_=fixture()
    pred=prediction("appearance",{**rig["condition"],"style":"mage"},rig)
    r=review.semantic_metrics("mage",pred)
    assert r["materialMatches"]==3 and not r["equipmentMatches"]
    assert review.semantic_metrics("traveler",pred)["equipmentMatches"]


def failed():
    j=pilot.plan(IDS)
    def fail(*_):
        raise OSError("missing checkpoint")
    r,a=pilot.run(j,sem.digest(j),fail)
    def load(name):
        v=a[name]
        return v if isinstance(v,bytes) else bridge.canonical(v)
    return j,r,load


def test_all_failures_remain_in_denominator():
    j,r,load=failed()
    result=review.run(j,r,r["resultSha256"],load)
    assert result["caseCount"]==9 and result["rasterEvaluated"]==0
    assert result["flagCounts"]=={"source_operational_error":9}
    assert not result["artApproved"]


def test_integrity_and_denominator():
    j,r,load=failed()
    with pytest.raises(ValueError,match="identity"):
        review.run(j,r,r["resultSha256"],lambda _:b"fake board")
    bad=deepcopy(r)
    bad["candidateCount"]=1
    bad["resultSha256"]=sem.digest({k:v for k,v in bad.items() if k!="resultSha256"})
    with pytest.raises(ValueError,match="coverage"):
        review.run(j,bad,bad["resultSha256"],load)
