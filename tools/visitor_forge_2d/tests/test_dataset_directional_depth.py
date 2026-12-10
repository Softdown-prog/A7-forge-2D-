import base64
from copy import deepcopy

from PIL import Image
import pytest

from visitor_forge_2d import dataset_directional_depth as depth
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_bridge as bridge
from visitor_forge_2d import dataset_character_views as views
from test_dataset_directional_source import recipe


def payload(im):
    raw=outfit.encode(im)
    return {"sha256":bridge.digest(raw),"png_base64":base64.b64encode(raw).decode()}


def row(i=0):
    a=Image.new("RGBA",(64,64))
    a.paste((70,80,90,255),(20,20,24,24))
    b=a.copy()
    b.putpixel((21,21),(120+i,100,80,255))
    rows={r:{"supportPixels":16,"visiblePixels":0,"legacyVisiblePixels":0,
             "occludedPixels":16,"fullyOccluded":True} for r in character.PARENTS}
    rows["torso"].update(visiblePixels=16,legacyVisiblePixels=16,occludedPixels=0,fullyOccluded=False)
    return {"status":"review_required","reason":None,"parts":rows,
            "joints":[{"parent":p,"child":r,"pixel":[21,21]} for r,p in character.PARENTS.items() if p],
            "changedPixels":1,"silhouettePreserved":True,"candidate":payload(b),"legacy":payload(a)}


def test_hidden_parts_are_counted_not_rejected_and_four_views_pack():
    body=recipe()
    h=outfit.sha(body)
    data={"sourceRecipeSha256":h,"views":{d:row(i) for i,d in enumerate(views.DIRECTIONS)}}
    report,assets=depth.run(body,h,lambda *_:data)
    assert report["status"]=="review_required" and report["validViews"]==4
    assert report["views"]["east"]["parts"]["left_hand"]["fullyOccluded"]
    assert "experimental-depth-sheet.png" in assets and not report["runtimePromotion"]


def test_bad_silhouette_and_partition_rejected():
    r=row()
    r["parts"]["left_hand"]["visiblePixels"]=1
    with pytest.raises(ValueError,match="visibility"):
        depth.inspect(r,64)
    r=row()
    im=Image.new("RGBA",(64,64))
    im.paste((1,2,3,255),(20,20,25,24))
    r["candidate"]=payload(im)
    with pytest.raises(ValueError,match="silhouette"):
        depth.inspect(r,64)


def test_duplicate_or_failed_view_blocks_sheet():
    body=recipe()
    h=outfit.sha(body)
    data={"sourceRecipeSha256":h,"views":{d:row() for d in views.DIRECTIONS}}
    report,assets=depth.run(body,h,lambda *_:data)
    assert report["status"]=="blocked" and report["collisions"]
    data["views"]["east"]={"status":"rejected","reason":"clipped anatomy part","parts":{},
                           "joints":[],"changedPixels":None,"silhouettePreserved":False}
    report,assets=depth.run(body,h,lambda *_:data)
    assert report["validViews"]==3 and "experimental-depth-sheet.png" not in assets
