import hashlib
import json
import math
from pathlib import Path

import pytest

from visitor_forge_2d import reference_recognition as rec
from visitor_forge_2d.reference_shape import encode

PROJECT=Path(__file__).resolve().parents[1]/"projects"/"terrania"


def mask(w,h,x=0,y=0):
    return encode({(i+x,j+y) for i in range(w) for j in range(h)})


def report(signature,sha="a"*64):
    return {"contract":"A7_REFERENCE_SUMMARY_V1","sourceSha256":sha,
            "frames":[{"action":"idle","index":0,"mask24Hex":signature}]}


def test_descriptor_translation_scale_and_shape():
    horizontal=rec.descriptor(mask(12,3))
    assert horizontal["vector"]==rec.descriptor(mask(12,3,4,5))["vector"]
    assert rec.cosine(horizontal["vector"],rec.descriptor(mask(8,2))["vector"])==pytest.approx(1)
    assert rec.cosine(horizontal["vector"],rec.descriptor(mask(3,12))["vector"])<.90
    assert len(horizontal["vector"])==rec.DIM
    assert math.sqrt(sum(x*x for x in horizontal["vector"]))==pytest.approx(1)
    assert horizontal["features"]["connectedComponents"]==1
    assert horizontal["features"]["aspectRatio"]==4
    assert rec.descriptor(encode(set())) is None


def test_abstention_and_validation():
    train=[rec.Example("a"*64,"long_a","horizontal",mask(12,3),"train"),
           rec.Example("b"*64,"tall_a","vertical",mask(3,12),"train")]
    assert rec.predict(mask(8,2),train,{"horizontal","vertical"})["label"]=="horizontal"
    assert rec.predict(mask(8,2),train,set())["status"]=="unknown"
    assert rec.predict(mask(8,2),train[:1],{"horizontal"})["status"]=="unknown"
    assert rec.predict(mask(8,2),train,{"horizontal"},excluded_source="a"*64)["status"]=="unknown"
    hold=[rec.Example(str(i)*64,"hold_"+str(i),"horizontal",mask(w,w//4),"validation")
          for i,w in ((1,8),(2,16))]
    assert rec.validate(train+hold)["enabledLabels"]==["horizontal"]
    assert rec.validate(train+hold[:1])["enabledLabels"]==[]


def test_explicit_annotation_hash_and_leakage():
    a,b=report(mask(12,3)),report(mask(8,2),"b"*64)
    def row(r,family,split):
        return {"sourceSha256":r["sourceSha256"],"action":"idle","index":0,
                "label":"horizontal","family":family,"split":split,
                "maskSha256":hashlib.sha256(bytes.fromhex(r["frames"][0]["mask24Hex"])).hexdigest()}
    manifest={"contract":rec.EXEMPLARS,"reviewed":True,
              "examples":[row(a,"family_a","train"),row(b,"family_b","validation")]}
    assert len(rec.examples(manifest,[a,b]))==2
    manifest["examples"][1]["family"]="family_a"
    with pytest.raises(ValueError,match="leakage"):
        rec.examples(manifest,[a,b])
    manifest["examples"][1]["family"]="family_b"
    manifest["examples"][1]["maskSha256"]="0"*64
    with pytest.raises(ValueError,match="hash"):
        rec.examples(manifest,[a,b])


def test_actual_acervo_all_frames():
    reports=sorted(PROJECT.glob("*/reference.summary.json"))
    assert len(reports)>=8
    measured=0
    for path in reports:
        raw=json.loads(path.read_text(encoding="utf-8"))
        result=rec.analyze(raw)
        assert result["sourceSha256"]==raw["sourceSha256"]
        assert result["semanticPartsInferred"] is False
        assert result["artApproved"] is False
        assert len(result["frames"])==len(raw["frames"])
        for row in result["frames"]:
            if row["status"]=="measured":
                assert len(row["descriptor"]["vector"])==rec.DIM
                measured+=1
    assert measured>=200


def test_index_checks_geometry_before_store(monkeypatch):
    signature=mask(8,2)
    calls=[]
    class Cursor:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def execute(self,sql,params):
            assert params==("a"*64,"idle:0",1)
        def fetchone(self): return (signature,)
    class DB:
        def cursor(self): return Cursor()
    monkeypatch.setattr(rec.knowledge,"put_embedding",lambda *args:calls.append(args))
    assert rec.index_vectors(DB(),report(signature))==1
    assert calls[0][4]==rec.MODEL and len(calls[0][5])==rec.DIM
    monkeypatch.setattr(Cursor,"fetchone",lambda self:("bad",))
    with pytest.raises(ValueError,match="matching geometry"):
        rec.index_vectors(DB(),report(signature))
