"""Offline lexical baseline and optional real pgvector integration."""
import copy
import math
import os
from pathlib import Path

import pytest

from visitor_forge_2d.semantic_knowledge import (
    CONTRACT, DIM, connect, initialize, legacy_records, record, search_db,
    search_local, store, tokens, vector,
)

CATALOG=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"references"/"legacy"


def example(name="hat",label="Chapéu de mago",tags=None):
    return {"contract":CONTRACT,"projectId":"test_a7","knowledgeId":name,
            "category":"objects","label":label,"tags":tags or ["tecido","dourado"],
            "sourceSha256":"a"*64,"evidence":{"source":"synthetic test"},
            "geometry":None,"reviewStatus":"observed"}


def test_bilingual_normalized_vectors():
    assert tokens("CHAPÉU, tecido") == ["cloth","hat"]
    assert vector("chapéu de mago")==vector("hat de wizard")
    assert len(vector("hat"))==DIM
    assert math.isclose(sum(x*x for x in vector("hat gold feather")),1.)
    with pytest.raises(ValueError):
        vector("!!!")


def test_immutable_version_and_search_filters():
    hat=example()
    staff=example("staff","cajado madeira",["madeira"])
    other={**hat,"projectId":"other"}
    original=copy.deepcopy(hat)
    assert record(hat)==record({**hat,"tags":["dourado","tecido","tecido"]})
    assert record(hat)["revision"]!=record({**hat,"geometry":{"kind":"draft contour"}})["revision"]
    assert hat==original
    hits=search_local([staff,hat,other],"test_a7","hat gold")
    assert [r["knowledgeId"] for r in hits]==["hat"]
    assert "embedding" not in hits[0]
    assert search_local([hat],"test_a7","hat",reviewed_only=True)==[]
    assert search_local([hat],"test_a7","hat",category="terrain")==[]
    with pytest.raises(ValueError):
        record({**hat,"knowledgeId":"../escape"})


def test_real_legacy_catalog_index():
    records=legacy_records(CATALOG)
    assert len(records)==16
    assert len({r["sourceSha256"] for r in records})==16
    assert sum(r["evidence"]["regionCount"] for r in records)==481
    assert all(r["geometry"] is None and r["reviewStatus"]=="observed" for r in records)
    result=search_local(records,"terrania","cavalo montaria")
    assert result and any("horse" in r["knowledgeId"] for r in result)
    assert all(r["evidence"]["archiveVerificationRequired"] for r in result)


@pytest.mark.skipif(not os.environ.get("A7_KNOWLEDGE_TEST_DSN"),
                    reason="Disposable pgvector database not configured")
def test_pgvector_roundtrip(monkeypatch):
    # Run in a dedicated test DB. Roll back every mutation, including DDL.
    import uuid
    monkeypatch.setenv("A7_KNOWLEDGE_DSN",os.environ["A7_KNOWLEDGE_TEST_DSN"])
    conn=connect()
    try:
        initialize(conn)
        project="test_"+uuid.uuid4().hex
        hat={**example(),"projectId":project}
        staff={**example("staff","cajado madeira",["madeira"]),"projectId":project}
        assert store(conn,hat)==store(conn,hat)
        store(conn,staff)
        hits=search_db(conn,project,"hat gold")
        expected=search_local([hat,staff],project,"hat gold")
        assert [r["revision"] for r in hits]==[r["revision"] for r in expected]
        assert hits[0]["score"]==pytest.approx(expected[0]["score"],abs=1e-6)
        assert search_db(conn,project,"hat",reviewed_only=True)==[]
    finally:
        conn.rollback()
        conn.close()
