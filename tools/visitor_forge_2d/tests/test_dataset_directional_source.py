from copy import deepcopy
import pytest

from visitor_forge_2d import dataset_directional_source as source
from visitor_forge_2d import dataset_character_rig as character
from visitor_forge_2d import dataset_character_appearance as outfit
from test_dataset_directional_review import rejected


def recipe():
    # Contract fixture; native assemble is exercised by the trained smoke.
    return {"schema":"A7_ANATOMY_RECIPE_V1","family":"balanced","size":64,"view":"front",
            "light":[0.,0.,1.],"parts":[{"id":r,"parent":p,"anchor":None,
                "primitive":{"formula":"ellipsoid","color":[100,90,80],"ambient":.3,"specular":.1}}
                for r,p in character.PARENTS.items()],
            "joints":[{} for _ in range(15)]}


def test_source_identity_and_no_substitution():
    body=recipe()
    sha=outfit.sha(body)
    _,u=rejected()
    del u["proposal"]["seed"]
    u["proposal"]["source_recipe_sha256"]=sha
    seen=[]
    def project(b,h):
        seen.append((b,h))
        return u
    report,assets=source.run(body,sha,project,lambda _:pytest.fail("no complete job"))
    assert seen==[(body,sha)]
    assert report["status"]=="blocked" and report["sourceRecipeSha256"]==sha
    assert assets["source-recipe.json"]==body and "candidate-sheet.png" not in assets
    assert not report["externalEquipmentProjected"] and not report["neuralMultiView"]
    u["proposal"]["source_recipe_sha256"]="0"*64
    with pytest.raises(ValueError,match="identity"):
        source.run(body,sha,project,lambda _:None)


def test_invalid_hash_and_reserved_family():
    body=recipe()
    with pytest.raises(ValueError,match="frozen"):
        source.prepare(body,"0"*64)
    body["family"]="long_limbed"
    with pytest.raises(ValueError,match="reserved"):
        source.prepare(body,outfit.sha(body))


def test_appearance_change_is_rejected_before_render():
    body=recipe()
    _,u=rejected()
    u["job"]={"views":{"east":{"appearance":{},"outfit":{"wardrobe":{},"equipment":[]}}}}
    with pytest.raises(ValueError,match="appearance"):
        source.run(body,outfit.sha(body),lambda *_:u,lambda _:pytest.fail("changed appearance"))
