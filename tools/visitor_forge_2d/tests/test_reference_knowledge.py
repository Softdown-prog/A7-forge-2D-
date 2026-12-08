import pytest
from visitor_forge_2d.reference_shape import encode
from visitor_forge_2d.reference_knowledge import evidence_from_report, mask_geometry, vector_literal, search

def report():
    return {"contract":"A7_REFERENCE_REPORT_V1","sourceSha256":"a"*64,
            "frames":[{"action":"idle","index":0,"mask24Hex":encode({(0,0),(1,0),(3,0),(1,1)})}]}

def test_exact_mask_runs():
    geometry = mask_geometry(report()["frames"][0]["mask24Hex"])
    assert geometry["path"] == "M0 0h2v1h-2z M3 0h1v1h-1z M1 1h1v1h-1z"
    assert geometry["occupiedCells"] == 4
    assert geometry["semanticPartsInferred"] is False
    assert geometry["artApproved"] is False

def test_evidence_provenance_and_tags():
    record, = evidence_from_report(report(),"hat",["cloth","cloth","gold"],2)
    assert record[:5] == ("a"*64,"idle:0",2,"hat",["cloth","gold"])

def test_duplicates_and_bad_mask_rejected():
    data = report()
    data["frames"].append(data["frames"][0])
    with pytest.raises(ValueError):
        evidence_from_report(data,"hat")
    with pytest.raises(ValueError):
        mask_geometry("bad")

@pytest.mark.parametrize("value", [[],[0,0],[float("nan")],[float("inf")],[True],["1"]])
def test_invalid_embeddings(value):
    with pytest.raises(ValueError):
        vector_literal(value)

def test_embedding_format():
    assert vector_literal([1,0.25]) == "[1.0,0.25]"

def test_search_contract():
    class Cursor:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def execute(self,sql,params):
            assert "review_state='approved'" in sql
            assert "MATERIALIZED" in sql
            assert "vector_dims" in sql
            assert params == ("local-v1",2,"[1.0,0.0]",3)
        def fetchall(self): return []
    class Conn:
        def cursor(self): return Cursor()
    assert search(Conn(),"local-v1",[1,0],3) == []
