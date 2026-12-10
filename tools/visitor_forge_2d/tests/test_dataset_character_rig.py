from copy import deepcopy
import base64
import math

import pytest

from visitor_forge_2d import dataset_character_rig as rig
from visitor_forge_2d import dataset_bridge as bridge
from test_dataset_bridge import png


def fixture():
    bones=[]
    frames={}
    for role,parent in rig.PARENTS.items():
        offset=[.04,.06] if parent else [0.,-.2]
        pivot=[a+b for a,b in zip(frames[parent]["pivot"],offset)] if parent else offset[:]
        center_offset=[0.,.02] if parent else [0.,0.]
        center=[a+b for a,b in zip(pivot,center_offset)]
        bone={"id":role,"parent":parent,"joint_offset":offset,"center_offset":center_offset,
              "rotation":0.,"radii":[.05,.08],"depth":.1}
        bones.append(bone)
        frames[role]={"pivot":pivot,"center":center,"angle":0.,"radii":[.05,.08],"depth":.1}
    data={"schema":rig.RIG,"condition":{"kind":"anatomy","category":"balanced","canvas":64,"view":"front"},
          "bones":bones}
    response={"rest":frames,"pose":deepcopy(frames),"recipe":None,"png":None,"reason":None}
    return data,response


def sha(data):
    return bridge.digest(bridge.canonical(data))


def test_rig_preview_and_length_invariants():
    data,response=fixture()
    report,assets=rig.run(data,sha(data),{},None,lambda *_:response)
    assert report["status"]=="rig_only" and report["boneCount"]==16
    assert report["maxLengthErrorNormalized"]<1e-9
    assert "rig-preview.png" in assets and "candidate.png" not in assets
    assert not report["neuralInference"] and not report["runtimePromotion"]
    broken=deepcopy(response)
    broken["pose"]["left_hand"]["pivot"][0]+=.1
    with pytest.raises(ValueError,match="length"):
        rig.run(data,sha(data),{},None,lambda *_:broken)


def test_hash_pose_and_view_validation():
    data,response=fixture()
    with pytest.raises(ValueError,match="identity"):
        rig.run(data,"0"*64,{},None,lambda *_:response)
    with pytest.raises(ValueError,match="rotations"):
        rig.run(data,sha(data),{"left_upper_arm":math.pi+1},None,lambda *_:response)
    data["condition"]["view"]="back"
    with pytest.raises(ValueError,match="frontal"):
        rig.run(data,sha(data),{},None,lambda *_:response)


def test_explicit_style_and_rejected_pose():
    data,response=fixture()
    style={"schema":rig.STYLE,"light":[0.,0.,1.],"parts":{
        role:{"formula":"ellipsoid","color":[120,90,70],"ambient":.3,"specular":.1}
        for role in rig.PARENTS}}
    response["reason"]="anatomy joint outside contact"
    report,assets=rig.run(data,sha(data),{},style,lambda *_:response)
    assert report["status"]=="rejected_pose" and "candidate.png" not in assets
    assert assets["appearance.json"]==style
    del style["parts"]["head"]
    with pytest.raises(ValueError,match="every bone"):
        rig.run(data,sha(data),{},style,lambda *_:response)


def test_validated_render_handoff_preserves_full_recipe():
    data,response=fixture()
    style={"schema":rig.STYLE,"light":[0.,0.,1.],"parts":{
        role:{"formula":"ellipsoid","color":[120,90,70],"ambient":.3,"specular":.1}
        for role in rig.PARENTS}}
    recipe={"schema":"A7_ANATOMY_RECIPE_V1","family":"balanced","size":64,"view":"front",
            "light":style["light"],"parts":[],"joints":[]}
    for role,parent in rig.PARENTS.items():
        f=response["pose"][role]
        recipe["parts"].append({"id":role,"parent":parent,"anchor":f["pivot"] if parent else None,
            "primitive":{**style["parts"][role],"size":64,"light":style["light"],
                         "center":f["center"],"rx":f["radii"][0],"ry":f["radii"][1],
                         "depth":f["depth"],"angle":f["angle"]}})
        if parent:
            recipe["joints"].append({"parent":parent,"child":role,"pixel":[32,32]})
    response.update(recipe=recipe,png=base64.b64encode(png()).decode())
    report,assets=rig.run(data,sha(data),{},style,lambda *_:response)
    assert report["status"]=="review_required" and report["validatedContacts"]==15
    assert assets["anatomy-recipe.json"]==recipe
    recipe["parts"][0]["primitive"]["rx"]+=.01
    with pytest.raises(ValueError,match="changed"):
        rig.run(data,sha(data),{},style,lambda *_:response)
