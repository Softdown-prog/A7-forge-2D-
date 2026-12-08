import pytest
from test_reference_checker import fixture
from visitor_forge_2d.reference_static_structure import measure


def annotations(layout):
    return {'contract':'A7_STATIC_STRUCTURE_LAYOUT_V1','sourceSha256':layout['sourceSha256'],
            'features':[{'id':'edge','part':'prop','kind':'path','role':'beam','points':[[3,35],[4,35]],'width':1},
                        {'id':'plate','part':'prop','kind':'surface','role':'panel','points':[[2,34],[5,34],[5,37],[2,37]]}]}


def test_projected_geometry_and_counts(tmp_path):
    source,layout,policy=fixture(tmp_path); ann=annotations(layout); before=source.read_bytes()
    r=measure(source,layout,policy,ann,tmp_path/'preview.png'); a,b=r['features']
    assert a['projectedLength']==1 and a['authoredWidth']==1 and a['pixels']==2
    assert a['chromaticPixels']==1 and a['neutralCandidates']==1
    assert b['pixels']==16 and b['candidateFraction']==.125
    assert r['rolesAuthored'] and not r['depthInferred'] and source.read_bytes()==before
    assert r==measure(source,layout,policy,ann)


def test_region_and_source_validation(tmp_path):
    source,layout,policy=fixture(tmp_path); ann=annotations(layout)
    ann['features'][0]['points']=[[3,35],[33,35]]
    with pytest.raises(ValueError,match='outside declared part'): measure(source,layout,policy,ann)
    ann['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='mismatch'): measure(source,layout,policy,ann)


def test_invalid_width_and_duplicates(tmp_path):
    source,layout,policy=fixture(tmp_path); ann=annotations(layout)
    ann['features'][0]['width']=0
    with pytest.raises(ValueError,match='width'): measure(source,layout,policy,ann)
    ann=annotations(layout); ann['features'][1]['id']='edge'
    with pytest.raises(ValueError,match='Invalid structural'): measure(source,layout,policy,ann)
