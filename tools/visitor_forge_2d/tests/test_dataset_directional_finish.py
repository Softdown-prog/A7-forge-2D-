from PIL import Image
import pytest

from visitor_forge_2d import dataset_directional_finish as finish
from visitor_forge_2d import dataset_directional_detail as detail
from visitor_forge_2d import dataset_character_appearance as outfit
from visitor_forge_2d import dataset_character_views as views
from test_dataset_directional_source import recipe


def surface():
    im=Image.new("RGBA",(32,32))
    labels=Image.new("L",im.size)
    bounds={r:[8,4,24,28] for r in detail.ROLES}
    for y in range(4,28):
        for x in range(8,24):
            rgb=(80+x*5,60+x*5,40+x*5)
            im.putpixel((x,y),rgb+(255,))
            labels.putpixel((x,y),detail.ROLES.index("head" if y<16 else "torso")+1)
    bounds["head"]=[8,4,24,16]
    bounds["torso"]=[8,16,24,28]
    return im,labels,bounds


def test_bounded_deterministic_finish_preserves_alpha_hue_and_eyes():
    im,labels,bounds=surface()
    out,m=finish.enhance(im,labels,bounds,"south",{"torso":"fabric"})
    assert m["changedPixels"]>0 and 0<m["maxChannelDelta"]<=12
    assert out.tobytes()==finish.enhance(im,labels,bounds,"south",{"torso":"fabric"})[0].tobytes()
    assert out.getchannel("A").tobytes()==im.getchannel("A").tobytes()
    for y in range(32):
        for x in range(32):
            a,b=im.getpixel((x,y)),out.getpixel((x,y))
            assert b[0]-a[0]==b[1]-a[1]==b[2]-a[2]
            assert abs(b[0]-a[0])<=12
            if 8<=x<24 and 4<=y<16 and detail.detail_at("head",(x+.5-8)/16,(y+.5-4)/12,"south",16,12)=="eyes":
                assert a==b


def test_material_texture_and_invalid_label():
    assert finish.texture("metal",0,0)==0
    assert finish.texture("fabric",0,0)==1
    im,labels,bounds=surface()
    labels.putpixel((0,0),1)
    with pytest.raises(ValueError,match="label/alpha"):
        finish.enhance(im,labels,bounds,"south",{})


def test_rejected_views_never_promote():
    body=recipe()
    sha=outfit.sha(body)
    row={"status":"rejected","reason":"clipped anatomy part"}
    data={"sourceRecipeSha256":sha,"views":{d:dict(row) for d in views.DIRECTIONS}}
    report,assets=finish.run(body,sha,detail.style(),lambda *_:data)
    assert report["status"]=="blocked" and report["validViews"]==0
    assert not report["artApproved"] and "experimental-finish-sheet.png" not in assets
