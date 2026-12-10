from copy import deepcopy
import base64
import pytest

from visitor_forge_2d import dataset_directional_review as review
from visitor_forge_2d import dataset_character_views as views
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_bridge as bridge
from test_dataset_character_views import picture


def rejected():
    condition=review.request("balanced",729,64)
    geometry={"composition":"legacy_fixed_order","parts":{r:{"error":"fixture"} for r in character.PARENTS},
              "fully_occluded":[],"clipped":[],"disconnected":[],"contact_outside_tolerance":[]}
    statuses={d:{"status":"rejected","reason":"fully occluded anatomy part"} for d in views.DIRECTIONS}
    proposal={"schema":"A7_DIRECTIONAL_PROJECTION_V1",**condition,"status":"rejected",
              "views":statuses,"reason":"one_or_more_projections_rejected","job_sha256":None,
              "art_approved":False,"training_approved":False}
    data={"schema":"A7_DIRECTIONAL_REVIEW_V1","proposal":proposal,
          "views":{d:{"result":deepcopy(s),"geometry":deepcopy(geometry)} for d,s in statuses.items()},
          "job":None,"local_review_only":True,"art_approved":False,"training_approved":False,"asset_forge_validated":False}
    return condition,data


def test_rejection_retains_every_direction_without_fallback():
    c,u=rejected()
    report,assets=review.run(c,u,lambda _:pytest.fail("no complete job"))
    assert report["status"]=="blocked" and report["upstreamValidViews"]==0
    assert set(report["views"])==set(views.DIRECTIONS)
    assert "candidate-sheet.png" not in assets and not report["runtimePromotion"]


def test_partial_preview_hash_and_no_fake_sheet():
    c,u=rejected()
    im=picture(0)
    raw=outfit.encode(im)
    state={"status":"review_required","reason":None,"bounds":list(im.getchannel("A").getbbox()),
           "rgba_sha256":bridge.digest(im.tobytes())}
    u["proposal"]["views"]["south"]=state
    u["views"]["south"].update(result=state,image={"sha256":bridge.digest(raw),
                                    "png_base64":base64.b64encode(raw).decode()})
    report,assets=review.run(c,u,lambda _:pytest.fail("partial job"))
    assert report["upstreamValidViews"]==1 and assets["upstream-south.png"]==raw
    assert "candidate-sheet.png" not in assets
    u["views"]["south"]["image"]["sha256"]="0"*64
    with pytest.raises(ValueError,match="hash"):
        review.run(c,u,lambda _:None)


def test_test_family_excluded_and_counts_validated():
    with pytest.raises(ValueError,match="reserved"):
        review.request("long_limbed",729,96)
    c,u=rejected()
    u["views"]["west"]["geometry"]["parts"]["head"]={"support_pixels":3,"visible_pixels":4,
              "visibility_fraction":1.,"clipped":False,"contact_pixels":None,"anchor_error_px":None}
    with pytest.raises(ValueError,match="visibility"):
        review.run(c,u,lambda _:None)
