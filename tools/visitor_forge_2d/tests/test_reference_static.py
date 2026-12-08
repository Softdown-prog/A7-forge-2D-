import hashlib
import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_static import analyze


def fixture(tmp_path, mode='RGBA'):
    source=tmp_path/'sheet.png'
    im=Image.new(mode,(64,32)); d=ImageDraw.Draw(im)
    d.rectangle((2,2,13,6),fill=(120,90,60,255) if mode=='RGBA' else (120,90,60))
    d.rectangle((42,20,48,25),fill=(130,130,130,255) if mode=='RGBA' else (130,130,130))
    if mode=='RGB':
        d.point((44,21),fill=(80,100,120))
    im.save(source)
    def part(n,x,y,r,b):
        return {'id':n,'polygon':[[x,y],[r,y],[r,b],[x,b]],'anchor':[x,y]}
    layout={'contract':'A7_STATIC_REFERENCE_LAYOUT_V1','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'size':[64,32],'background':'alpha','parts':[part('left',0,0,20,10),part('right',40,18,52,28)],
            'objects':[{'id':'whole','parts':['left','right'],'anchor':[24,25]}]}
    return source,layout


def test_group_disjoint_parts_preserve_size_and_alpha(tmp_path):
    source,layout=fixture(tmp_path); result=analyze(source,layout)
    assert [p['evidencePixels'] for p in result['parts']]==[60,42]
    assert result['objects'][0]['nativeSize']==[53,29]
    assert result['objects'][0]['parts']==['left','right']
    assert result['maskMeaning']=='source-alpha-support' and not result['rigInferred']
    assert result==analyze(source,layout)


def test_flattened_image_is_not_transparency(tmp_path):
    source,layout=fixture(tmp_path,'RGB')
    with pytest.raises(ValueError,match='transparency'):
        analyze(source,layout)
    layout['background']='opaque-chroma-review'; r=analyze(source,layout)
    assert r['parts'][1]['evidencePixels']==1
    assert r['maskMeaning']=='chromatic-evidence-only' and not r['artApproved']


def test_reject_overlap_and_unassigned(tmp_path):
    source,layout=fixture(tmp_path)
    layout['parts'][1]['polygon']=layout['parts'][0]['polygon'];layout['parts'][1]['anchor']=[1,1]
    with pytest.raises(ValueError,match='overlap'):
        analyze(source,layout)
    source,layout=fixture(tmp_path);layout['objects'][0]['parts']=['left']
    layout['objects'][0]['anchor']=[5,5]
    with pytest.raises(ValueError,match='Unassigned'):
        analyze(source,layout)


def test_source_hash_and_anchor(tmp_path):
    source,layout=fixture(tmp_path);layout['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='source mismatch'):
        analyze(source,layout)
    source,layout=fixture(tmp_path);layout['parts'][0]['anchor']=[63,31]
    with pytest.raises(ValueError,match='Anchor outside'):
        analyze(source,layout)
