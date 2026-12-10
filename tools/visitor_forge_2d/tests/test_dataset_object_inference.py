from copy import deepcopy

import pytest

from visitor_forge_2d import dataset_object_inference as obj
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_bridge import png
from test_dataset_inference import REPORT, WEIGHTS

TEXT=("Crie um asset 2D de baú com relevo e fundo transparente, em 64 px. "
      "Use a estrutura padrão. Materiais: madeira, metal.")


def fixture():
    attrs=obj.plan(TEXT)["attributes"]
    recipe={"formula":"chest","version":2,"size":64,"variant":"standard",
            "parts":[{"id":"body","primitive":{"material":{"name":"wood"}}},
                     {"id":"lock","primitive":{"material":{"name":"metal"}}}],
            "sockets":[{"parent":"body","child":"lock","pixel":[32,32]}]}
    program={"schema":bridge.SCHEMA,"commands":[
        {"op":"begin_object","params":{"size":64}},
        *({"op":"add_part","params":p} for p in recipe["parts"]),
        {"op":"contact","params":recipe["sockets"][0]},{"op":"end_object","params":{}}]}
    prediction={"schema":obj.UPSTREAM_RESULT,"input":attrs,"policy":"raw","model":{
        "schema":obj.MODEL,"weights_sha256":WEIGHTS,"report_sha256":REPORT,
        "legacy_support_from_corpus":False},"art_approved":False,"promotion_approved":False,
        "status":"candidate","prediction":{"schema":"A7_OBJECT_GRAPH_V1","light":[0.,0.],
        "parts":[{},{}]},"categorical_choices_changed":0,"recipe":recipe,"commands":program}
    return attrs,prediction


def test_object_plan_requires_complete_condition():
    prepared=obj.plan(TEXT)
    assert prepared["status"]=="ready_for_inference"
    assert prepared["attributes"]=={"kind":"composition","category":"chest","canvas":64,
                                    "variant":"standard","materials":["metal","wood"]}
    for text in ("Desenhe um baú de madeira.",TEXT.replace("Use a estrutura padrão. ",""),
                 TEXT+" Sem fechadura.",TEXT.replace("64 px","32 px")):
        assert obj.plan(text)["status"]=="blocked"
    assert obj.plan(TEXT)==prepared


def test_candidate_preserves_graph_model_and_recipe():
    attrs,pred=fixture()
    def render(program):
        return bridge.verify(program,pred["recipe"],program,png(),
                             revision=obj.REVISION,version=obj.VERSION)
    report,assets=obj.handoff(pred,attrs,REPORT,WEIGHTS,"raw",render)
    assert report["status"]=="review_required"
    assert report["partCount"]==2 and report["contactCount"]==1
    assert assets["inference.json"]==pred
    assert assets["bridge-recipe.json"]["upstream"]["commit"]==obj.REVISION
    assert not report["templateFallback"] and not report["runtimePromotion"]


def test_rejection_and_tampering_no_fallback():
    attrs,pred=fixture()
    for key in ("recipe","commands"):
        del pred[key]
    pred.update(status="rejected",reason="socket outside shared contact")
    fail=lambda _:pytest.fail("must not render rejected graph")
    report,assets=obj.handoff(pred,attrs,REPORT,WEIGHTS,"raw",fail)
    assert report["status"]=="rejected" and set(assets)=={"inference.json"}
    pred["categorical_choices_changed"]=1
    with pytest.raises(ValueError,match="diagnostics"):
        obj.handoff(pred,attrs,REPORT,WEIGHTS,"raw",fail)
    pred["categorical_choices_changed"]=0
    with pytest.raises(ValueError,match="model identity"):
        obj.handoff(pred,attrs,REPORT,"c"*64,"raw",fail)


def test_exact_plan_and_backend_profile():
    plan=obj.plan(TEXT)
    bad=deepcopy(plan)
    bad["attributes"]["canvas"]=96
    bad["planSha256"]=sem.digest({k:v for k,v in bad.items() if k!="planSha256"})
    with pytest.raises(ValueError,match="recomputed"):
        obj.execute(bad,bad["planSha256"],lambda _:pytest.fail("edited plan"))
    with pytest.raises(ValueError,match="backend version"):
        bridge.verify({}, {}, {}, b"",revision=obj.REVISION,version=bridge.UPSTREAM_VERSION)
