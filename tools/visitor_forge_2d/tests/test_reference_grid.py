from hashlib import sha256
from PIL import Image, ImageDraw
import pytest
from visitor_forge_2d.reference_grid import analyze


def fixture(tmp_path):
    image=Image.new('RGB',(96,64),(30,40,48)); d=ImageDraw.Draw(image)
    for x in range(0,96,8): d.line((x,0,x,63),fill=(70,80,88))
    for y in range(0,64,8): d.line((0,y,95,y),fill=(70,80,88))
    d.rectangle((36,36,45,45),fill=(100,95,80))
    d.rectangle((52,36,55,39),fill=(120,110,95))
    source=tmp_path/'sheet.png'; image.save(source)
    layout={'contract':'A7_STATIC_GRID_LAYOUT_V1','sourceSha256':sha256(source.read_bytes()).hexdigest(),
            'size':[96,64],'calibrationBoxes':[[0,0,32,32]],'validationBoxes':[[64,0,96,32]],
            'objects':[{'id':'cluster','category':'rock','box':[32,32,64,64],'anchor':[48,48]}]}
    return source,layout


def test_grid_brightness_ignored_and_cluster_preserved(tmp_path):
    source,layout=fixture(tmp_path); before=source.read_bytes(); r=analyze(source,layout,tmp_path/'review.png')
    assert r['validationAgreement']==1 and r['backgroundChroma']==[-10,8]
    c=r['objects'][0]; assert c['candidatePixels']==116 and c['candidateBounds']==[36,36,56,46]
    assert not c['touchesCellEdge'] and len(c['mask32Hex'])==256
    assert not r['alphaRestored'] and source.read_bytes()==before
    assert r==analyze(source,layout)


def test_bad_holdout_rejected(tmp_path):
    source,layout=fixture(tmp_path); layout['validationBoxes']=[[34,34,46,46]]; layout['objects'][0]['box']=[48,32,64,64]
    with pytest.raises(ValueError,match='validation failed'): analyze(source,layout)


def test_overlap_and_wrong_source(tmp_path):
    source,layout=fixture(tmp_path); layout['validationBoxes']=layout['calibrationBoxes']
    with pytest.raises(ValueError,match='overlapping'): analyze(source,layout)
    layout['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='mismatch'): analyze(source,layout)


def test_edge_candidate_is_flagged(tmp_path):
    source,layout=fixture(tmp_path); layout['objects'][0]['box']=[36,36,64,64]
    assert analyze(source,layout)['objects'][0]['touchesCellEdge']
