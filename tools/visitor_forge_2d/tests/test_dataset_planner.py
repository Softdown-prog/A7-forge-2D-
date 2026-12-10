from copy import deepcopy

import pytest

from visitor_forge_2d import dataset_planner as planner
from visitor_forge_2d import dataset_inference as inference
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_inference import fixture, render, REPORT, WEIGHTS

TEXT="Desenhe um elipsoide em 64 px, formato equilibrado, relevo médio, cor #785a46."


def test_exact_dataset_template_and_compact_request():
    canonical=("Crie um asset 2D de domo elipsoidal com relevo e fundo transparente, em 64 px. "
               "Formato equilibrado, relevo médio, cor RGB 120, 90, 70.")
    a,b=planner.plan(canonical),planner.plan(TEXT)
    attrs,_=fixture()
    assert a["status"]==b["status"]=="ready_for_inference"
    assert a["attributes"]==b["attributes"]==attrs
    assert a["planSha256"]!=b["planSha256"]
    assert not a["modelSupportVerified"]
    assert a==planner.plan(canonical)
    c=planner.plan(canonical+" Aparência de madeira.")
    assert c["attributes"]["material"]=="wood"


@pytest.mark.parametrize("text",[
    "Desenhe uma cápsula em 96 px",
    TEXT+" Não use relevo.",
    TEXT.replace("64 px","512 px"),
    TEXT.replace("#785a46","RGB 300, 90, 70"),
    TEXT.replace("equilibrado","largo e alto"),
    TEXT.replace("elipsoide","dragão"),
    TEXT.replace("64 px","64 x 96 px"),
    TEXT.replace("relevo médio","sem relevo"),
])
def test_incomplete_unknown_or_conflicting_requests_abstain(text):
    result=planner.plan(text)
    assert result["status"]=="blocked" and result["attributes"] is None


def test_objects_record_intent_but_do_not_invent_geometry():
    a=planner.plan("Desenhe um baú de madeira.")
    assert a["reason"]=="composition_inference_unavailable"
    assert a["compositionIntent"]=={"category":"chest","requestedMaterial":"wood"}
    b=planner.plan("Crie um asset 2D de baú com relevo e fundo transparente, em 96 px. "
                   "Use a estrutura alternativa. Materiais: metal, madeira.")
    assert b["compositionIntent"]["materials"]==["metal","wood"]
    assert b["attributes"] is None


def test_execute_requires_exact_plan_and_preserves_abstention():
    prepared=planner.plan(TEXT)
    attrs,pred=fixture()
    def run(condition):
        assert condition==attrs
        return inference.handoff(pred,condition,REPORT,WEIGHTS,render)
    result,assets=planner.execute(prepared,prepared["planSha256"],run)
    assert result["status"]=="review_required"
    assert "candidate.png" in assets and not result["runtimePromotion"]
    assert assets["plan.json"]==prepared
    modified=deepcopy(prepared)
    modified["attributes"]["canvas"]=96
    modified["planSha256"]=sem.digest({k:v for k,v in modified.items() if k!="planSha256"})
    with pytest.raises(ValueError,match="recomputed"):
        planner.execute(modified,modified["planSha256"],run)
    blocked=planner.plan("Desenhe um baú de madeira.")
    result,assets=planner.execute(blocked,blocked["planSha256"],
                                  lambda _:pytest.fail("blocked plan must not infer"))
    assert result["status"]=="blocked"
    assert set(assets)=={"plan.json"}


def test_model_rejection_is_not_replaced():
    prepared=planner.plan(TEXT)
    attrs,pred=fixture()
    for key in ("commands","recipe","prediction"):
        del pred[key]
    pred.update(status="rejected",reason="unsupported_training_category_or_material")
    result,assets=planner.execute(prepared,prepared["planSha256"],
        lambda a:inference.handoff(pred,a,REPORT,WEIGHTS,render))
    assert result["status"]=="rejected" and result["reason"]==pred["reason"]
    assert "candidate.png" not in assets
