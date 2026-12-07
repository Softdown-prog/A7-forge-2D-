import hashlib
from PIL import Image, ImageDraw
import pytest
from visitor_forge_2d.reference_extract import extract, extract_frame


def test_alpha_and_color_background():
    for mode, background in [('RGBA',(0,0,0,0)), ('RGB',(20,30,40))]:
        im = Image.new(mode,(40,40),background)
        ImageDraw.Draw(im).rectangle((10,12,27,30), fill=(100,150,80))
        report, mask = extract_frame(im,[0,0,40,40],30,4,2)
        assert report['bounds']==[10,12,28,31]
        assert report['pixels']==18*19
        assert len(report['mask24Hex'])==144
        assert mask.getbbox()==(10,12,28,31)


def test_import_preserves_source_and_is_reproducible(tmp_path):
    im=Image.new('RGB',(40,40),(20,30,40)); ImageDraw.Draw(im).rectangle((10,12,27,30),fill=(100,150,80))
    src=tmp_path/'source.png'; im.save(src)
    layout={'contract':'A7_REFERENCE_LAYOUT_V1','frames':[{'action':'idle','index':0,'box':[0,0,40,40]}]}
    result=extract(src,layout,tmp_path/'a')
    assert result==extract(src,layout,tmp_path/'b')
    assert result['sourceSha256']==hashlib.sha256(src.read_bytes()).hexdigest()
    assert (tmp_path/'a'/'source.image').read_bytes()==src.read_bytes()
    assert not result['rigInferred']
    with pytest.raises(ValueError): extract(src,layout,tmp_path/'a')
    bad={**layout,'frames':[{'action':'../bad','index':0,'box':[0,0,40,40]}]}
    with pytest.raises(ValueError): extract(src,bad,tmp_path/'bad')
    assert not (tmp_path/'bad').exists()
