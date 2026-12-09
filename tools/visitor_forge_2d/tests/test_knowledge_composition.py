"""Synthetic reviewed fixtures are test data only, not production approval."""
from copy import deepcopy
from pathlib import Path

import pytest

from visitor_forge_2d import knowledge_composition as comp
from visitor_forge_2d import semantic_knowledge as sem


def component(ident,role,shapes,review="reviewed",project="terrania",tag="wood"):
    return {"contract":sem.CONTRACT,"projectId":project,"knowledgeId":ident,
            "category":"objects","label":role+" "+tag,"tags":[role,tag],
            "sourceSha256":"a"*64,"evidence":{"reviewScope":comp.SCOPE,"fixtureOnly":True},
            "geometry":{"contract":comp.COMPONENT,"role":role,"canvas":[20,10],
                        "layers":[{"name":"surface","paletteSlot":"wood","shapes":shapes}]},
            "reviewStatus":review}


def fixtures():
    body=component("test/body","body",[{"type":"rounded_rect","box":[1,1,19,9],"radius":2}])
    top=component("test/lid","lid",[{"type":"polygon","points":[[1,9],[10,1],[19,9]]}])
    req={"contract":comp.REQUEST,"id":"test_chest","projectId":"terrania","canvas":[96,96],
         "anchor":[48,90],"palette":{"wood":{"top":"#cba174","bottom":"#795334"}},
         "slots":[{"id":"body","role":"body","query":"wood body","category":"objects","box":[16,44,80,80]},
                  {"id":"lid","role":"lid","query":"wood lid","category":"objects","box":[16,18,80,50]}]}
    return req,[body,top]


def test_retrieval_render_and_determinism():
    request,records=fixtures()
    result=comp.plan(request,comp.local_retriever(records,"terrania"))
    assert result["status"]=="ready"
    assert result==comp.plan(request,comp.local_retriever(list(reversed(records)),"terrania"))
    assert [x["knowledgeId"] for x in result["selections"]]==["test/body","test/lid"]
    assert result["recipe"]["layers"][0]["name"]=="body/surface"
    assert result["recipe"]["layers"][0]["shapes"][0]["radius"]==pytest.approx(6.4)
    image,meta=comp.render(result)
    assert image.mode=="RGBA" and image.size==(96,96)
    assert image.getchannel("A").getbbox()
    assert image.getpixel((0,0))==(0,0,0,0)
    assert meta["artApproved"] is False and meta["runtimePromotion"] is False
    assert meta["selections"][0]["revision"]==sem.record(records[0])["revision"]
    assert comp.render(result)[0].tobytes()==image.tobytes()


def test_fail_closed_observed_wrong_project_and_missing_palette():
    req,records=fixtures()
    for changed in ("observed","other_project"):
        copy=deepcopy(records)
        if changed=="observed":
            copy[1]["reviewStatus"]="observed"
        else:
            copy[1]["projectId"]="different"
        result=comp.plan(req,comp.local_retriever(copy,"terrania"))
        assert result["status"]=="blocked" and result["recipe"] is None
        with pytest.raises(ValueError):
            comp.render(result)
    req["palette"]={"metal":{"top":"#ffffff"}}
    result=comp.plan(req,comp.local_retriever(records,"terrania"))
    assert result["status"]=="blocked"
    assert result["selections"][0]["reason"]=="missing_palette_slots"


def test_ambiguity_requires_explicit_pin():
    req,records=fixtures()
    alt=deepcopy(records[0])
    alt["knowledgeId"]="test/alternate_body"
    records.append(alt)
    result=comp.plan(req,comp.local_retriever(records,"terrania"))
    assert result["selections"][0]["reason"]=="ambiguous_reviewed_components"
    req["slots"][0].update(knowledgeId=records[0]["knowledgeId"],revision=sem.record(records[0])["revision"])
    assert comp.plan(req,comp.local_retriever(records,"terrania"))["status"]=="ready"


def test_invalid_geometry_and_revision():
    req,records=fixtures()
    records[0]["geometry"]["layers"][0]["shapes"][0]["box"]=[-1,0,10,5]
    with pytest.raises(ValueError):
        comp.plan(req,comp.local_retriever(records,"terrania"))
    req,records=fixtures()
    retrieve=comp.local_retriever(records,"terrania")
    def corrupt(slot):
        return [{**r,"revision":"b"*64} for r in retrieve(slot)]
    with pytest.raises(ValueError,match="revision"):
        comp.plan(req,corrupt)


def test_real_legacy_not_approved_components():
    req,_=fixtures()
    catalog=Path(__file__).resolve().parents[1]/"projects"/"terrania"/"references"/"legacy"
    records=sem.legacy_records(catalog)
    result=comp.plan(req,comp.local_retriever(records,"terrania"))
    assert result["status"]=="blocked" and result["recipe"] is None


def test_db_reuses_reviewed_search(monkeypatch):
    req,records=fixtures()
    calls=[]
    def search(conn,project,query,category,limit,reviewed_only):
        assert conn=="read-only fixture" and project=="terrania" and reviewed_only is True
        calls.append(query)
        return sem.search_local(records,project,query,category,limit,reviewed_only)
    monkeypatch.setattr(comp.semantic,"search_db",search)
    assert comp.plan(req,comp.db_retriever("read-only fixture","terrania"))["status"]=="ready"
    assert len(calls)==2
