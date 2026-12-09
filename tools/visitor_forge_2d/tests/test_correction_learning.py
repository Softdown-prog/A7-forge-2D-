from copy import deepcopy
from hashlib import sha256
import pytest

from visitor_forge_2d import correction_learning as learn
from visitor_forge_2d import semantic_knowledge as sem
from visitor_forge_2d import semantic_critique as critique
from visitor_forge_2d import semantic_composition as compose
from test_semantic_composition import fixture,png


def digest(value):
    return sha256(value.encode()).hexdigest()


def synthetic_rows():
    rows=[]
    for i,split,decision,dx in ((0,"train","accept",.03),(1,"train","accept",.032),
                                (2,"validation","accept",.031),(3,"test","accept",.033),
                                (4,"train","reject",-.09),(5,"test","reject",-.03)):
        rows.append({"family":f"family-{i}","split":split,"decision":decision,
                     "targetSha256":digest(f"target-{i}"),"targetSources":[digest(f"source-{i}")],
                     "critiqueSha256":digest(f"critique-{i}"),"manifestSha256":digest(f"manifest-{i}"),
                     "samples":[{"slot":"body","role":"objects/body","context":[.5,.65,.6,.5],
                                 "delta":[dx,0]}]})
    return rows


def corpus(rows):
    return learn.hashed({"contract":learn.CORPUS,"projectId":"terrania","examples":rows,
                         "artApproved":False,"runtimePromotion":False},"corpusSha256")


def test_family_balanced_learning_and_holdout():
    data=corpus(synthetic_rows())
    model=learn.fit(data,data["corpusSha256"])
    assert len(model["examples"])==2
    prediction=learn.suggest(model,"objects/body",[.5,.65,.6,.5])
    assert prediction["delta"]==pytest.approx([.031,0])
    assert prediction["families"]==["family-0","family-1"]
    report=learn.evaluate(data,data["corpusSha256"],"test")
    assert report["samples"]==1
    assert report["learnedShiftMAE"]<report["zeroShiftMAE"]
    assert report["rejectedSamples"]==1
    assert learn.suggest(model,"objects/lid",[.5,.65,.6,.5]) is None
    assert learn.suggest(model,"objects/body",[.1,.1,.1,.1]) is None


def test_abstention_and_family_leakage():
    rows=synthetic_rows()
    rows[1]["samples"][0]["delta"]=[-.04,0]
    data=corpus(rows)
    assert learn.suggest(learn.fit(data,data["corpusSha256"]),"objects/body",[.5,.65,.6,.5]) is None
    rows=synthetic_rows()
    rows[2]["targetSources"]=rows[0]["targetSources"]
    data=corpus(rows)
    with pytest.raises(ValueError,match="crosses"):
        learn.fit(data,data["corpusSha256"])
    data=corpus(synthetic_rows())
    data["examples"][0]["samples"][0]["delta"][0]=.08
    with pytest.raises(ValueError,match="identity"):
        learn.fit(data,data["corpusSha256"])


def real_fixture():
    manifest,parts,forms=fixture()
    load=lambda row:forms[row["form"]]
    shifted=deepcopy(manifest)
    shifted["request"]["slots"][0]["box"]=[19,40,83,88]
    image,_=compose.render(compose.build(shifted,parts,load))
    target=png(image.getchannel("A").point(lambda v:255 if v>=128 else 0))
    return manifest,parts,load,target


def test_build_recomputes_review_and_excludes_rejection():
    manifest,parts,load,target=real_fixture()
    sha=sha256(target).hexdigest()
    result,_=critique.critique(manifest,parts,load,target,sha,7)
    entry={"family":"fixture","split":"train","manifest":"m.json","corpus":"p.json",
           "target":"t.png","targetSha256":sha,"budget":7,"decision":"reject",
           "reviewedCritiqueSha256":result["critiqueSha256"]}
    spec={"contract":learn.MANIFEST,"projectId":"terrania","examples":[entry]}
    loader=lambda row:(manifest,parts,load,target)
    data=learn.build(spec,loader)
    assert data["examples"][0]["samples"][0]["delta"]==pytest.approx([3/96,0])
    assert not learn.fit(data,data["corpusSha256"])["examples"]
    entry["reviewedCritiqueSha256"]="0"*64
    with pytest.raises(ValueError,match="reviewed"):
        learn.build(spec,loader)


def test_apply_checks_real_render_and_retains_original():
    manifest,parts,load,target=real_fixture()
    rows=synthetic_rows()
    # Same correction across two training families, neither is the target.
    for row in rows[:2]:
        row["samples"][0]["delta"]=[3/96,0]
    data=corpus(rows)
    sha=data["corpusSha256"]
    result,assets=learn.apply(data,sha,manifest,parts,load,target,sha256(target).hexdigest(),"new-family")
    assert result["status"]=="improved_candidate"
    assert result["candidate"]["iou"]==1
    assert assets["baseline-recipe.json"]!=assets["candidate-recipe.json"]
    original,_=compose.render(compose.build(manifest,parts,load))
    exact=png(original.getchannel("A").point(lambda v:255 if v>=128 else 0))
    result,assets=learn.apply(data,sha,manifest,parts,load,exact,sha256(exact).hexdigest(),"new-family")
    assert result["status"]=="unchanged"
    assert assets["baseline.png"].tobytes()==assets["candidate.png"].tobytes()
    with pytest.raises(ValueError,match="outside training"):
        learn.apply(data,sha,manifest,parts,load,target,sha256(target).hexdigest(),"family-0")
