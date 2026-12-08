"""Real catalog dry run and isolated transaction orchestration."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from visitor_forge_2d import knowledge_import as imp

PROJECT=Path(__file__).resolve().parents[1]/"projects"/"terrania"


def test_real_versioned_acervo():
    sources=imp.plan(PROJECT)
    summary=imp.describe(sources)
    assert summary["sources"]==24
    assert summary["sourceVectors"]==24
    assert summary["legacyRegions"]==481
    assert summary["geometryCandidates"]==264
    assert summary["detailFrames"]==238
    assert summary["originalsAvailable"]==6
    assert len(summary["missingOriginals"])==18
    assert summary["artApproved"] is False and summary["runtimePromotion"] is False
    assert all(s.payload["reviewStatus"]=="observed" for s in sources)
    assert all(not s.candidates for s in sources if s.legacy_regions)
    assert all(s.payload["geometry"] is None for s in sources)
    assert all(not row[5]["artApproved"] for s in sources for row in s.candidates)
    assert summary["uniqueR2Objects"] < summary["objectReferences"]
    assert "sprites/wizard_griffin" in [s.identity for s in sources]


def test_original_integrity():
    with pytest.raises(ValueError):
        imp.verified_image(b"not original","a"*64,[1,1])


def test_dry_run_never_connects(monkeypatch,capsys):
    monkeypatch.setattr(imp.svc,"database",lambda **kw: pytest.fail("dry run contacted DB"))
    monkeypatch.setattr(imp.svc,"r2_client",lambda: pytest.fail("dry run contacted R2"))
    monkeypatch.setattr("sys.argv",["knowledge_import","--project-dir",str(PROJECT)])
    assert imp.main()==0
    assert '"mode": "plan"' in capsys.readouterr().out


def test_missing_originals_requires_explicit_permission(monkeypatch):
    monkeypatch.setattr(imp.svc,"database",lambda **kw: pytest.fail("missing originals contacted DB"))
    monkeypatch.setattr("sys.argv",["knowledge_import","--project-dir",str(PROJECT),"--apply"])
    with pytest.raises(SystemExit) as error:
        imp.main()
    assert error.value.code==2


def test_resume_safe_and_stop_on_failure(monkeypatch):
    sources=imp.plan(PROJECT)[:3]
    trace=[]
    uploaded=set()
    conn=SimpleNamespace(commit=lambda:trace.append("commit"),rollback=lambda:trace.append("rollback"))
    monkeypatch.setattr(imp.svc,"smoke",lambda *args: trace.append("smoke"))
    monkeypatch.setattr(imp,"check_geometry_permissions",lambda conn: trace.append("permissions"))
    def upload(client,bucket,key,data):
        new=key not in uploaded
        uploaded.add(key)
        return new
    monkeypatch.setattr(imp.svc,"upload",upload)
    monkeypatch.setattr(imp.svc,"register",lambda *args: None)
    def store(conn,payload):
        if payload["knowledgeId"]==sources[1].identity:
            raise ValueError("test failure")
        return "revision"
    monkeypatch.setattr(imp.semantic,"store",store)
    receipts=[]
    with pytest.raises(RuntimeError,match="Import stopped at"):
        imp.apply(conn,None,"bucket",sources,receipts.append)
    assert len(receipts)==1
    assert trace==["smoke","permissions","commit","commit","rollback"]
    monkeypatch.setattr(imp.semantic,"store",lambda *args:"revision")
    results=imp.apply(conn,None,"bucket",sources)
    assert len(results)==3
    assert results[0]["newR2Objects"]==0
    assert results[1]["newR2Objects"]==0
    assert results[2]["newR2Objects"]>=1
