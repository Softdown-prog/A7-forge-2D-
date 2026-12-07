import json
from pathlib import Path

import pytest

from visitor_forge_2d.reference_deform import match_deformed
from visitor_forge_2d.reference_landmarks import track
from visitor_forge_2d.reference_match import match_appearance

ROOT = Path(__file__).resolve().parents[1] / 'projects/terrania/hydra'


def test_rotated_translated_patch_and_uniform_rejection():
    a = {(x,y):(30+(x*17+y*11)%100,40+(x*9+y*19)%130,30+(x*7+y*23)%100)
         for x in range(15,28) for y in range(15,28) if x<22 or y>22}
    b = {(31-(y-21),28+(x-21)):rgb for (x,y),rgb in a.items()}
    assert match_appearance(a,b,(21,21))['status'] != 'matched'
    result = match_deformed(a,b,(21,21))
    assert result['status'] == 'matched' and result['point'] == [31,28]
    assert result['angle'] == 90 and result['reversePoint'] == [21,21]
    flat = {(x,y):(70,100,60) for x in range(5,40) for y in range(5,40)}
    assert match_deformed(flat,flat,(20,20))['status'] == 'ambiguous'
    assert match_deformed(a,{},(21,21))['status'] == 'missing'
    assert match_deformed(a,a,(21,21)) == match_appearance(a,a,(21,21))


def pilot():
    read = lambda name: json.loads((ROOT/name).read_text())
    return read('reference.detail.json'), read('reference.landmarks.all.json'), read('reference.appearance.json')


def test_unobservable_interval_and_manual_restart():
    detail, ann, app = pilot()
    seed = next(s for s in ann['seeds'] if s['action']=='death' and s['name']=='torso')
    ann['seeds'] = [seed]
    base = {'action':'death','name':'torso'}
    ann['anchors'] = [{**base,'index':1,'status':'unobservable'},
                      {**base,'index':3,'status':'manual','point':[28,44]}]
    result = track(detail,ann,app,max_gap=2)['tracks'][0]['observations']
    assert result[1:3] == [{'index':1,'status':'unobservable'},{'index':2,'status':'unobservable'}]
    assert result[3] == {'index':3,'status':'manual','point':[28,44]}
    ann['anchors'].append({**base,'index':3,'status':'unobservable'})
    with pytest.raises(ValueError,match='Duplicate'):
        track(detail,ann,app)
    ann['anchors'] = [{**base,'index':1,'status':'unobservable','point':[28,42]}]
    with pytest.raises(ValueError,match='Invalid anchor'):
        track(detail,ann,app)
    ann['anchors'] = [{**base,'index':1,'status':'manual','point':[0,0]}]
    with pytest.raises(ValueError,match='outside foreground'):
        track(detail,ann,app)
    with pytest.raises(ValueError,match='requires appearance'):
        track(detail,ann,deform=True)


def test_hydra_review_never_invents_occluded_points():
    detail, _, app = pilot()
    ann = json.loads((ROOT/'reference.landmarks.review.json').read_text())
    ann['seeds'] = [s for s in ann['seeds'] if s['action']=='death']
    result = track(detail,ann,app,max_gap=2,deform=True)
    assert result['method'] == 'appearance-similarity' and not result['rigInferred']
    unobservable = [o for t in result['tracks'] for o in t['observations'] if o['status']=='unobservable']
    assert len(unobservable) == 30 and all('point' not in o for o in unobservable)
    torso = next(t for t in result['tracks'] if t['name']=='torso')
    assert torso['observations'][1] == {'index':1,'status':'manual','point':[28,42]}
