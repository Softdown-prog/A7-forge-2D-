from copy import deepcopy
from hashlib import sha256

import pytest
from visitor_forge_2d import composition_benchmark as bench
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import semantic_attachments as att
from test_autonomous_composition import job_for
from test_semantic_composition import attachment_fixture,png


def test_pair_actual_renderer_and_no_target():
    manifest,corpus,load,spec=attachment_fixture()
    result,assets=att.attach(manifest,corpus,load,spec)
    target=png(assets["candidate.png"].getchannel("A").point(lambda v:255 if v>=128 else 0))
    job=job_for(manifest,spec)
    job["targetSha256"]=sha256(target).hexdigest()
    loaded=(job,manifest,corpus,load,spec,None,None,target,set())
    plain,plain_assets=bench.assess(bench.MODES[0],loaded)
    guided,guided_assets=bench.assess(bench.MODES[1],loaded)
    assert plain["geometryGate"] and guided["geometryGate"]
    assert plain["candidate"]["iou"]==guided["candidate"]["iou"]==1
    assert not plain_assets["composition-result.json"]["targetValidated"]
    assert guided_assets["composition-result.json"]["targetValidated"]
    assert job["targetSha256"]==sha256(target).hexdigest()


def test_aggregate_includes_blocked_errors_and_timeouts():
    rows=[]
    for i,status in enumerate(("candidate","blocked","error","timed_out")):
        for mode in bench.MODES:
            rows.append({"id":str(i),"family":"a" if i<3 else "b","mode":mode,
                         "status":status,"geometryGate":status=="candidate",
                         "candidate":{"iou":.95,"boundaryF1":.92} if status=="candidate" else None,
                         "wallSeconds":1})
    report=bench.summarize(rows)
    for mode in bench.MODES:
        metrics=report["modes"][mode]
        assert metrics["candidateCoverage"]==.25
        assert metrics["geometryPassRate"]==.25
        assert metrics["familyMacroPassRate"]==pytest.approx(1/6)
        assert metrics["meanIoUOfEmitted"]==.95
        assert metrics["statuses"]["timed_out"]==1
    assert report["pairedEmittedCases"]==1 and report["pairedMeanIoUGain"]==0


def test_preflight_rejects_training_targets(tmp_path):
    manifest,corpus,load,spec=attachment_fixture()
    job=job_for(manifest,spec)
    job["targetSha256"]="a"*64
    for name,data in (("job.json",job),("manifest.json",manifest),("corpus.json",corpus)):
        bench.parts.write_json(tmp_path/name,data)
    case={"id":"case-a","family":"new-family","job":"job.json","jobSha256":sem.digest(job),
          "manifest":"manifest.json","corpus":"corpus.json","constraints":"sockets.json",
          "materials":None,"corrections":None,"target":"mask.png"}
    frozen={"contract":bench.MANIFEST,"projectId":"terrania","split":"test",
            "semanticCorpusSha256":corpus["corpusSha256"],"timeoutSeconds":30,"cases":[case]}
    with pytest.raises(ValueError,match="held-out"):
        bench.preflight(frozen,tmp_path)
