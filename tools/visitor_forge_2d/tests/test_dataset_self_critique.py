from copy import deepcopy
from io import BytesIO

import pytest

from visitor_forge_2d import dataset_self_critique as selfcheck
from visitor_forge_2d import dataset_object_inference as obj
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import semantic_knowledge as sem
from test_dataset_object_inference import fixture
from test_dataset_bridge import png
from test_dataset_inference import REPORT, WEIGHTS


def prediction():
    attrs,pred=fixture()
    pred["prediction"]["parts"]=[
        {"role":16,"parent":0,"material":0,"shape":0,"values":[0.]*14,"contact":[0.,0.]},
        {"role":18,"parent":1,"material":1,"shape":0,"values":[0.]*14,"contact":[0.,0.]}]
    return attrs,pred


def rejected(pred,reason):
    pred=deepcopy(pred)
    del pred["recipe"],pred["commands"]
    pred.update(status="rejected",reason=reason)
    return pred


def handoff(pred):
    return obj.handoff(pred,pred["input"],REPORT,WEIGHTS,pred["policy"],
        lambda program:bridge.verify(program,pred["recipe"],program,png(),
                                     revision=obj.REVISION,version=obj.VERSION))


def job(attrs):
    return {"contract":selfcheck.JOB,"reportSha256":REPORT,"weightsSha256":WEIGHTS,
            "cases":[{"id":"case1","attributes":attrs}]}


def test_valid_raw_is_never_replaced():
    attrs,pred=prediction()
    j=job(attrs)
    def runner(a,policy):
        assert a==attrs and policy=="raw"
        return handoff(pred)
    report,assets=selfcheck.run(j,sem.digest(j),runner)
    assert report["rawCoverage"]==report["selectedCoverage"]==1
    assert report["correctedValid"]==0
    assert "case1/raw/candidate.png" in assets
    assert not report["targetUsed"]


def test_recover_topology_only_and_preserve_raw_failure():
    attrs,corrected=prediction()
    raw=deepcopy(corrected)
    raw["prediction"]["parts"][1]["parent"]=0
    raw=rejected(raw,"invalid parent index")
    corrected.update(policy="topology",categorical_choices_changed=1)
    j=job(attrs)
    report,assets=selfcheck.run(j,sem.digest(j),lambda a,p:handoff(raw if p=="raw" else corrected))
    assert report["rawCoverage"]==0 and report["selectedCoverage"]==1
    assert report["rawRejected"]==report["correctedValid"]==1
    assert report["cases"][0]["changes"]==[{"slot":1,"field":"parent","before":0,"after":1}]
    assert assets["case1/raw/inference.json"]["status"]=="rejected"
    assert "case1/topology/candidate.png" in assets
    assert not report["runtimePromotion"]
    altered=deepcopy(corrected)
    altered["prediction"]["parts"][1]["values"][0]=.1
    bad,_=selfcheck.run(j,sem.digest(j),lambda a,p:handoff(raw if p=="raw" else altered))
    assert bad["correctionErrors"]==1 and bad["selectedCoverage"]==0


def test_unsupported_no_retry_and_error_denominator():
    attrs,pred=prediction()
    raw=rejected(pred,"unsupported_training_condition")
    del raw["prediction"],raw["categorical_choices_changed"]
    j=job(attrs)
    def runner(a,policy):
        assert policy=="raw"
        return handoff(raw)
    report,_=selfcheck.run(j,sem.digest(j),runner)
    assert report["unresolved"]==1 and report["rawRejected"]==1
    assert report["cases"][0]["correctionStatus"]=="not_attempted"
    with pytest.raises(ValueError,match="frozen"):
        selfcheck.run(j,"0"*64,runner)
    def broken(a,p):
        raise OSError("backend unavailable")
    error,_=selfcheck.run(j,sem.digest(j),broken)
    assert error["rawErrors"]==error["unresolved"]==1


def test_evaluation_after_freezing_keeps_failures():
    attrs,pred=prediction()
    j=job(attrs)
    report,assets=selfcheck.run(j,sem.digest(j),lambda a,p:handoff(pred))
    image=bridge.rgba(png(),64).getchannel("A")
    out=BytesIO()
    image.save(out,format="PNG")
    target=out.getvalue()
    targets={"case1":(target,bridge.digest(target))}
    result=selfcheck.evaluate(report,report["resultSha256"],targets,
                             lambda i,p:assets[i+"/"+p+"/candidate.png"])
    assert result["geometryPassRate"]==result["meanIouAllCases"]==1
    assert not result["selectionChanged"]
    fail=rejected(pred,"invalid parent index")
    report,_=selfcheck.run(j,sem.digest(j),lambda a,p:handoff(
        fail if p=="raw" else dict(fail,policy="topology")))
    result=selfcheck.evaluate(report,report["resultSha256"],targets,
                             lambda *_:pytest.fail("no image for failure"))
    assert result["geometryPassRate"]==result["meanIouAllCases"]==0
