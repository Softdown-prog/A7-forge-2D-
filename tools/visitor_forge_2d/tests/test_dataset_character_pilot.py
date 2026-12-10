from copy import deepcopy
from io import BytesIO

from PIL import Image
import pytest

from visitor_forge_2d import dataset_character_pilot as pilot
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_character_rig import fixture
from test_dataset_character_models import IDS
from test_dataset_character_benchmark import runner as benchmark_runner


def test_suite_is_fixed_and_no_reserved_test_family():
    j=pilot.plan(IDS)
    assert len(j["cases"])==9
    assert len(pilot.plan(IDS,True)["cases"])==12
    assert all(c["attributes"]["category"]!="long_limbed" for c in pilot.cases(True))
    assert all(c["allowExtrapolation"]==(c["attributes"]["category"]=="compact") for c in pilot.cases(True))
    rig,_=fixture()
    character.validate(rig,{},pilot.base_appearance())
    assert pilot.plan(IDS)==j
    j["cases"][0]["style"]="mage"
    with pytest.raises(ValueError,match="frozen"):
        pilot.validate(j,sem.digest(j))


def test_real_receipt_validation_and_no_fake_image():
    j=pilot.plan(IDS)
    # Synthetic receipt fixture with an actual PNG; not a neural result.
    def runner(case,ids):
        if case["id"]!="balanced-traveler":
            raise OSError("no checkpoint")
        r,a=benchmark_runner("candidate",case,ids)
        rig=a["rig.json"]
        rig["condition"]=deepcopy(case["attributes"])
        pred=a["anatomy-inference.json"]
        pred["rig"]=rig
        app=a["appearance-inference.json"]
        app["rig_sha256"]=outfit.sha(rig)
        img=Image.new("RGBA",(96,96))
        img.paste((120,90,60,255),(30,20,60,76))
        raw=outfit.encode(img)
        a["candidate.png"]=raw
        o=a["outfit-handoff.json"]
        o.update(rigSha256=outfit.sha(rig),candidatePngSha256=bridge.digest(raw))
        o["resultSha256"]=sem.digest({k:v for k,v in o.items() if k!="resultSha256"})
        r.update(rigSha256=outfit.sha(rig),candidatePngSha256=bridge.digest(raw),
                 anatomyPredictionSha256=outfit.sha(pred),appearancePredictionSha256=outfit.sha(app),
                 outfitHandoffSha256=o["resultSha256"])
        r["resultSha256"]=sem.digest({k:v for k,v in r.items() if k!="resultSha256"})
        return r,a
    report,assets=pilot.run(j,sem.digest(j),runner)
    assert report["candidateCount"]==1 and report["counts"]["error"]==8
    assert report["coverage"]==1/9
    assert "balanced-traveler/candidate.png" in assets
    assert "balanced-mage/candidate.png" not in assets
    assert not report["runtimePromotion"]
    assert bridge.digest(assets["review-board.png"])==report["reviewBoardSha256"]
    with Image.open(BytesIO(assets["review-board.png"])) as board:
        assert board.size==(396,456)


def test_all_failed_board_is_diagnostic():
    j=pilot.plan(IDS)
    def fail(*_):
        raise OSError("missing model")
    report,assets=pilot.run(j,sem.digest(j),fail)
    assert report["status"]=="no_valid_candidates" and report["coverage"]==0
    assert set(assets)=={"pilot-job.json","review-board.png"}
