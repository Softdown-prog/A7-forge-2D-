from hashlib import sha256
from PIL import Image, ImageDraw
import pytest
from visitor_forge_2d.reference_materials import analyze, classify


def fixture(tmp_path):
    image=Image.new('RGB',(96,64)); pix=image.load()
    for y in range(64):
        for x in range(96):
            c=80 if (x//8+y//8)%2 else 4; pix[x,y]=(c,c,c)
    d=ImageDraw.Draw(image)
    d.rectangle((2,34,13,45),fill=(140,90,40));d.rectangle((18,34,29,45),fill=(30,90,150))
    source=tmp_path/'sheet.png';image.save(source); digest=sha256(source.read_bytes()).hexdigest()
    layout={'contract':'A7_STATIC_REFERENCE_LAYOUT_V1','sourceSha256':digest,'size':[96,64],'background':'opaque-chroma-review','parts':[{'id':'prop','polygon':[[0,32],[31,32],[31,63],[0,63]],'materials':['wood','metal']}]}
    checker={'contract':'A7_CHECKER_POLICY_V1','sourceSha256':digest,'period':[8,8],'origin':[0,0],'boundaryMargin':1,'calibrationBoxes':[[0,0,32,32]],'validationBoxes':[[64,0,96,32]]}
    policy={'contract':'A7_STATIC_MATERIAL_POLICY_V1','sourceSha256':digest,'labels':['wood','metal'],'samples':[]}
    for n,x in [('wood',2),('metal',18)]:
        for split,y in [('train',34),('validation',40)]: policy['samples'].append({'material':n,'part':'prop','box':[x,y,x+4,y+4],'split':split})
    return source,layout,checker,policy


def test_distance_and_ambiguity():
    p={'wood':[(100,80,50)],'metal':[(104,84,54)]}
    assert classify((100,80,50),p,tuple(p)) is None
    assert classify((0,0,0),p,tuple(p)) is None
    assert classify((100,80,50),p,('wood',))=='wood'


def test_end_to_end_and_mask(tmp_path):
    source,layout,checker,policy=fixture(tmp_path); before=source.read_bytes()
    result=analyze(source,layout,checker,policy,tmp_path/'mask.png')
    assert result['enabledLabels']==['metal','wood']
    assert result['parts'][0]['counts']=={'metal':144,'wood':144}
    with Image.open(tmp_path/'mask.png') as mask:
        assert mask.getpixel((3,35))==result['paletteIds']['wood'] and mask.getpixel((0,0))==0
    assert not result['materialConfirmed'] and source.read_bytes()==before


def test_bad_validation_disables_label(tmp_path):
    source,layout,checker,policy=fixture(tmp_path)
    policy['samples'][1]['box']=[22,40,26,44]
    result=analyze(source,layout,checker,policy)
    assert result['enabledLabels']==['metal'] and result['parts'][0]['counts']['unknown']==144


def test_overlap_and_source_hash(tmp_path):
    source,layout,checker,policy=fixture(tmp_path)
    policy['samples'][1]['box']=policy['samples'][0]['box']
    with pytest.raises(ValueError,match='overlap'): analyze(source,layout,checker,policy)
    policy['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='source mismatch'): analyze(source,layout,checker,policy)
