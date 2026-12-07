import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.project_store import create, resume, revise, checkpoint, list_projects
from visitor_forge_2d.project_contract import validate_profile
from visitor_forge_2d.project_workspace import main

ROOT=Path(__file__).resolve().parents[1]/"projects"


def profile(pid="alpha"):
    return {"contract":"A7_PROJECT_V1","id":pid,"repository":"owner/"+pid,
            "revision":1,"camera":{"elevation":35},
            "lighting":{"direction":[0,0,1],"ambient":.3,"diffuse":.6,
                        "specular":.2,"shadows":False},
            "contracts":{"recipe":"A7_VOLUMETRIC_V1"},
            "export":{"directions":["south"],"referenceHeightsPx":{"hero":48},
                      "formats":["rgba8888"],"defaultBudgetBytes":500000,
                      "allowBudgetExceptions":False,"requireVisualApproval":True},
            "rules":["Own project policy"]}


def state(pid,sha):
    return {"contract":"A7_PROJECT_HANDOFF_V1","projectId":pid,"profileSha256":sha,
            "agent":"agent-a","completed":["recipe"],"next":"review","references":["issue:1"]}


def test_project_isolation_and_resume(tmp_path):
    a=create(tmp_path,profile())
    other=profile("beta")
    other["camera"]["elevation"]=20
    other["export"]["referenceHeightsPx"]["hero"]=160
    b=create(tmp_path,other)
    saved=checkpoint(tmp_path,"alpha",state("alpha",a["profileSha256"]),None)
    assert saved["handoffCurrent"] and resume(tmp_path,"alpha")==saved
    assert resume(tmp_path,"beta")==b
    assert [p["id"] for p in list_projects(tmp_path)]==["alpha","beta"]
    with pytest.raises(ValueError,match="project mismatch"):
        checkpoint(tmp_path,"beta",saved["handoff"],None)
    with pytest.raises(FileExistsError):
        create(tmp_path,profile())


def test_revision_and_stale_handoff(tmp_path):
    a=create(tmp_path,profile())
    saved=checkpoint(tmp_path,"alpha",state("alpha",a["profileSha256"]),None)
    candidate=copy.deepcopy(a["profile"])
    candidate["revision"]=2
    candidate["camera"]["elevation"]=40
    with pytest.raises(ValueError,match="Stale profile"):
        revise(tmp_path,"alpha",candidate,"bad")
    updated=revise(tmp_path,"alpha",candidate,a["profileSha256"])
    assert not updated["handoffCurrent"] and updated["handoff"]==saved["handoff"]
    with pytest.raises(ValueError,match="stale profile"):
        checkpoint(tmp_path,"alpha",saved["handoff"],saved["handoffSha256"])
    new=state("alpha",updated["profileSha256"])
    with pytest.raises(ValueError,match="Stale handoff"):
        checkpoint(tmp_path,"alpha",new,None)
    assert checkpoint(tmp_path,"alpha",new,saved["handoffSha256"])["handoffCurrent"]


@pytest.mark.parametrize("change",[
    {"id":"../beta"},{"repository":"https://example.com/secret"},
    {"camera":{"elevation":90}},{"revision":True},{"extra":1},
])
def test_reject_invalid_profile(change):
    with pytest.raises(ValueError):
        validate_profile({**profile(),**change})


def test_path_and_writer_protection(tmp_path):
    a=create(tmp_path,profile())
    with pytest.raises(ValueError,match="Invalid project ID"):
        resume(tmp_path,"../alpha")
    (tmp_path/"alpha"/".write-lock").mkdir()
    with pytest.raises(ValueError,match="active writer"):
        checkpoint(tmp_path,"alpha",state("alpha",a["profileSha256"]),None)


def test_cli_and_terrania_profile(tmp_path,capsys):
    source=tmp_path/"profile.json"
    source.write_text(json.dumps(profile()))
    args=["--root",str(tmp_path/"workspaces")]
    assert main(args+["create","--profile",str(source)])==0
    created=json.loads(capsys.readouterr().out)
    assert main(args+["resume","alpha"])==0
    assert json.loads(capsys.readouterr().out)==created
    assert main(args+["resume","missing"])==2
    terrania=resume(ROOT,"terrania")
    assert terrania["profile"]["export"]["referenceHeightsPx"]["humanoid"]==96
    assert terrania["profile"]["export"]["allowBudgetExceptions"]
    assert terrania["handoffCurrent"]
    assert terrania["handoff"]["projectId"]=="terrania"
