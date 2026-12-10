from copy import deepcopy
from io import BytesIO
import os

from PIL import Image,ImageDraw
import pytest

from visitor_forge_2d import dataset_bridge as bridge


def program():
    return {"schema":bridge.SCHEMA,"commands":[{"op":"surface","params":{
        "formula":"ellipsoid","size":64,"rx":.5,"ry":.4,"depth":.3,"angle":0.,
        "color":[120,90,70],"light":[0.,0.,1.],"ambient":.3,"specular":.1}}]}


def png(color=(120,90,70,255)):
    image=Image.new("RGBA",(64,64))
    ImageDraw.Draw(image).ellipse((16,19,47,44),fill=color)
    stream=BytesIO()
    image.save(stream,format="PNG")
    return stream.getvalue()


def test_lossless_envelope_and_independent_reference():
    data=program()
    recipe=deepcopy(data["commands"][0]["params"])
    raw=png()
    before=bridge.canonical(data)
    report,assets=bridge.verify(data,recipe,deepcopy(data),raw,raw,bridge.digest(raw))
    assert report["referenceParityVerified"]
    assert report["referenceComparison"]["silhouette"]["iou"]==1
    assert report["status"]=="review_required"
    assert assets["candidate.png"]==raw
    assert assets["bridge-recipe.json"]["recipe"]==recipe
    assert bridge.canonical(data)==before
    assert not report["nativeShapeRecipe"] and not report["trainingEligible"]
    assert not report["artApproved"] and not report["runtimePromotion"]


def test_color_mismatch_not_accepted_despite_perfect_silhouette():
    data=program()
    raw,reference=png(),png((1,2,3,255))
    report,assets=bridge.verify(data,data["commands"][0]["params"],data,raw,reference,
                                bridge.digest(reference))
    assert report["status"]=="reference_mismatch"
    assert report["referenceComparison"]["silhouette"]["iou"]==1
    assert "candidate.png" not in assets and "diagnostic.png" in assets


def test_no_reference_is_not_verified_and_hash_required():
    data=program()
    recipe=data["commands"][0]["params"]
    raw=png()
    report,_=bridge.verify(data,recipe,data,raw)
    assert not report["referenceParityVerified"]
    with pytest.raises(ValueError,match="hash mismatch"):
        bridge.verify(data,recipe,data,raw,raw,"0"*64)
    with pytest.raises(ValueError,match="exact SHA"):
        bridge.verify(data,recipe,data,raw,raw)


def test_rejects_unsupported_or_lossy_commands():
    data=program()
    recipe=data["commands"][0]["params"]
    changed=deepcopy(data)
    changed["commands"][0]["params"]["rx"]=.6
    with pytest.raises(ValueError,match="roundtrip"):
        bridge.verify(data,recipe,changed,png())
    changed["commands"][0]["op"]="exec"
    with pytest.raises(ValueError,match="Unsupported data command"):
        bridge.validate_program(changed)
    with pytest.raises(ValueError,match="Duplicate"):
        bridge.strict_json(b'{"a":1,"a":2}')
    with pytest.raises(ValueError,match="Nonfinite"):
        bridge.strict_json(b'{"a":NaN}')


def test_actual_upstream_optional():
    checkout=os.environ.get("A7_DATASET_CHECKOUT")
    if not checkout:
        pytest.skip("Set A7_DATASET_CHECKOUT to the pinned trusted checkout")
    data=program()
    report,assets=bridge.run(data,checkout)
    assert report["status"]=="review_required"
    assert assets["decoded-recipe.json"]==data["commands"][0]["params"]
    assert not report["referenceParityVerified"]
    raw=assets["candidate.png"]
    repeated,_=bridge.run(data,checkout,raw,bridge.digest(raw))
    assert repeated["referenceParityVerified"]
