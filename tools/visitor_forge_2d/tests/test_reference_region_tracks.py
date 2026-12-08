import pytest
from visitor_forge_2d.reference_region_tracks import analyze, pair


def frame(index, x=0, action='idle', offset=0):
    return {'action':action,'index':index,'bounds':[x,0,x+40,40],'grid':[20,20],
            'components':[{'terminalCandidates':[{'tip':[2+offset,3],'base':[8+offset,3],
                'path':[[i+offset,3] for i in range(2,9)],'attachment':'core'}]}]}


def report(*frames):
    return {'contract':'A7_REFERENCE_REGIONS_V1','sourceSha256':'a'*64,'frames':list(frames)}


def test_crop_shift_is_measured_in_cell_coordinates():
    r=analyze(report(frame(0),frame(1,x=2)),aligned=True)
    assert r['matchedTransitions']==1
    assert r['frames'][1]['candidates'][0]['tip']==[7,7]
    assert r['frames'][0]['candidates'][0]['track']==r['frames'][1]['candidates'][0]['track']
    assert not r['semanticLabelsInferred']


def test_no_cross_action_or_gap_or_large_motion():
    r=analyze(report(frame(0),frame(2),frame(3,x=30),frame(0,action='walk')),aligned=True)
    assert r['matchedTransitions']==0 and r['tracksStarted']==4


def test_ambiguity_and_nonreciprocal_matches():
    a={'tip':[0,0],'base':[10,0],'length':10}
    b={'tip':[1,0],'base':[11,0],'length':10}
    assert pair([a],[b,b],12,1.5)==[]
    assert pair([a,b],[b],12,.5)==[(1,0,0)]


def test_validation_and_unanchored_exclusion():
    f=frame(0); f['components'][0]['terminalCandidates'][0]['attachment']='unanchored'
    assert analyze(report(f),aligned=True)['tracksStarted']==0
    with pytest.raises(ValueError,match='Aligned'):
        analyze(report(f))
    with pytest.raises(ValueError,match='Duplicate'):
        analyze(report(f,f),aligned=True)
