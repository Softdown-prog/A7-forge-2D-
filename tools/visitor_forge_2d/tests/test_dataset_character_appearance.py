from copy import deepcopy
import base64
import math

from PIL import Image, ImageDraw
import pytest

from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_character_rig as character
from test_dataset_character_rig import fixture


def style():
    return {"schema":character.STYLE,"light":[0.,0.,1.],"parts":{
        role:{"formula":"ellipsoid","color":[120,90,70],"ambient":.3,"specular":.1}
        for role in character.PARENTS}}


def wardrobe():
    return {"schema":outfit.OUTFIT,"wardrobe":{"torso":{"color":[20,80,180]}},"equipment":[
        {"id":"staff","bone":"right_hand","layer":"front","contact":[0.,0.],"minVisible":.1,
         "pieces":[{"formula":"capsule","center":[.2,0.],"radii":[.3,.04],"depth":.08,
                    "angle":0.,"color":[100,70,30],"ambient":.3,"specular":.1}]}]}


def test_wardrobe_does_not_modify_geometry():
    rig,_=fixture()
    original=style()
    request=wardrobe()
    dressed=outfit.prepare(rig,{},original,request)
    assert dressed["parts"]["torso"]["color"]==[20,80,180]
    assert original["parts"]["torso"]["color"]==[120,90,70]
    request["wardrobe"]["torso"]["rx"]=.5
    with pytest.raises(ValueError,match="appearance only"):
        outfit.prepare(rig,{},original,request)


def test_bone_local_equipment_rotates_with_hand():
    rig,response=fixture()
    request=wardrobe()
    outfit.prepare(rig,{},style(),request)
    frames=response["pose"]
    frame=frames["right_hand"]
    frame.update(pivot=[0.,0.],angle=math.pi/2)
    item=outfit.project(request,frames,64,[0.,0.,1.])[0]
    assert item["primitives"][0]["center"]==pytest.approx([0.,.2])
    assert item["primitives"][0]["angle"]==pytest.approx(math.pi/2)
    assert item["contact"]==[0.,0.]


def image(box,mode="RGBA"):
    im=Image.new(mode,(64,64))
    ImageDraw.Draw(im).rectangle(box,fill=(100,70,30,255) if mode=="RGBA" else 255)
    return im


def b64(im):
    return base64.b64encode(outfit.encode(im)).decode()


def raster_case():
    item={"id":"staff","bone":"right_hand","layer":"front","contact":[0.,0.],
          "minVisible":.1,"primitives":[{},{}]}
    body=image((20,20,40,40))
    response={"masks":{"right_hand":b64(image((29,29,34,34),"L"))},
              "items":{"staff":{"pieces":[b64(image((30,30,45,33))),
                                          b64(image((44,30,47,34)))],"reason":None}}}
    return body,item,response


def test_composite_contact_and_visibility():
    body,item,response=raster_case()
    combined,checks=outfit.compose(body,[item],response)
    assert checks[0]["passed"] and checks[0]["contactPixel"]==[32,32]
    assert checks[0]["visibleFraction"]==1
    assert combined.getbbox()[2]==48
    item["layer"]="behind"
    item["minVisible"]=.99
    _,checks=outfit.compose(body,[item],response)
    assert checks[0]["reason"]=="equipment_visibility_below_minimum"


def test_disconnection_clipping_and_detached_grip():
    body,item,response=raster_case()
    for box,reason in [((50,30,54,34),"disconnected_equipment_pieces"),
                       ((44,30,63,34),"equipment_clipped")]:
        bad=deepcopy(response)
        bad["items"]["staff"]["pieces"][1]=b64(image(box))
        _,checks=outfit.compose(body,[item],bad)
        assert not checks[0]["passed"] and checks[0]["reason"]==reason
    item["contact"]=[.7,0.]
    _,checks=outfit.compose(body,[item],response)
    assert checks[0]["reason"]=="equipment_contact_outside_shared_mask"


def test_body_rejection_stops_equipment():
    rig,response=fixture()
    response["reason"]="disconnected anatomy joint"
    report,assets=outfit.run(rig,outfit.sha(rig),{},style(),wardrobe(),lambda *_:response,
                            lambda *_:pytest.fail("must not render equipment"))
    assert report["status"]=="rejected_pose"
    assert "candidate.png" not in assets
    assert not report["runtimePromotion"]
