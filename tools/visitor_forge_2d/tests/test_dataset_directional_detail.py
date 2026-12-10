from PIL import Image
import pytest

from visitor_forge_2d import dataset_directional_detail as detail


def surface():
    im=Image.new("RGBA",(32,32))
    im.paste((170,120,90,255),(8,4,24,20))
    labels=Image.new("L",im.size)
    labels.paste(detail.ROLES.index("head")+1,(8,4,24,20))
    # An occluding arm must keep its own pixels, even over the head motif.
    labels.paste(detail.ROLES.index("left_hand")+1,(8,4,12,10))
    bounds={"head":[8,4,24,20],"left_hand":[8,4,12,10]}
    return im,labels,bounds


def test_details_preserve_alpha_and_occluding_hand():
    im,labels,bounds=surface()
    out,counts=detail.decorate(im,labels,bounds,"south",detail.style())
    assert counts["hair"]>0 and counts["eyes"]>0
    assert out.getchannel("A").tobytes()==im.getchannel("A").tobytes()
    assert out.crop((8,4,12,10)).tobytes()==im.crop((8,4,12,10)).tobytes()
    assert sum(counts.values())==sum(a!=b for a,b in zip(im.getdata(),out.getdata()))


def test_rear_never_has_eyes_and_profile_eyes_follow_camera():
    im,labels,bounds=surface()
    _,counts=detail.decorate(im,labels,bounds,"north",detail.style())
    assert "eyes" not in counts
    assert detail.detail_at("head",.23,.5,"east",16,16)=="eyes"
    assert detail.detail_at("head",.77,.5,"west",16,16)=="eyes"


def test_tiny_head_and_invalid_style():
    assert detail.detail_at("head",.32,.5,"south",5,5) is None
    bad=detail.style()
    bad["eyes"]=[256,0,0]
    with pytest.raises(ValueError,match="RGB"):
        detail.validate_style(bad)


def test_labels_counts_and_background_are_validated():
    im=Image.new("RGBA",(64,64))
    im.paste((170,120,90,255),(10,10,14,14))
    labels=Image.new("L",im.size)
    labels.paste(1,(10,10,14,14))
    row={"supportBounds":{r:[10,10,14,14] for r in detail.ROLES},
         "parts":{r:{"supportPixels":16,"visiblePixels":16 if i==0 else 0}
                  for i,r in enumerate(detail.ROLES)}}
    detail.validate_labels(row,im,labels)
    labels.putpixel((0,0),1)
    with pytest.raises(ValueError,match="silhouette"):
        detail.validate_labels(row,im,labels)
