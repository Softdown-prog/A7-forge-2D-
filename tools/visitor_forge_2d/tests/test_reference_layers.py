import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_layers import compare


def test_paired_overlay_preserves_body_and_input():
    body=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(body)
    d.rectangle((16,18,36,38),fill=(30,150,50,255))
    full=body.copy(); d=ImageDraw.Draw(full)
    d.rectangle((42,15,46,22),fill=(30,150,50,255))
    before=full.tobytes(),body.tobytes()
    result=compare(full,body,(0,0,64,64))
    assert result['removedForegroundPixels']==40
    assert result['addedForegroundPixels']==0
    assert result['changedRgbaPixels']==40
    assert result['variantGeometry']['skeletonCells']>0
    assert before==(full.tobytes(),body.tobytes())


def test_overlap_changes_color_without_foreground_loss():
    body=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(body)
    d.rectangle((16,18,36,38),fill=(30,150,50,255))
    full=body.copy(); full.putpixel((20,20),(255,0,0,255))
    result=compare(full,body,(0,0,64,64))
    assert result['removedForegroundPixels']==result['addedForegroundPixels']==0
    assert result['changedRgbaPixels']==1


def test_empty_variant_and_size_mismatch():
    body=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(body)
    d.rectangle((16,18,36,38),fill=(30,150,50,255))
    result=compare(body,Image.new('RGBA',body.size),(0,0,64,64))
    assert result['variantGeometry']['skeletonCells']==0
    with pytest.raises(ValueError,match='dimensions'):
        compare(body,Image.new('RGBA',(32,32)),(0,0,32,32))
