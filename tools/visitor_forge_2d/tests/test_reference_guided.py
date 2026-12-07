import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.reference_guided import choose, refine
from visitor_forge_2d.reference_landmarks import track
from visitor_forge_2d.reference_match import match_appearance

ROOT = Path(__file__).resolve().parents[1] / 'projects/terrania/hydra'


def test_graph_disambiguates_two_identical_patches():
    a = {(x,y):(40+(x*17+y*11)%100,50+(x*9+y*19)%130,30+(x*7+y*23)%100)
         for x in range(19,22) for y in range(17,24)}
    b = {(x+dx,y):rgb for (x,y),rgb in a.items() for dx in (-4,4)}
    assert match_appearance(a,b,(20,20))['status'] == 'ambiguous'
    assert choose(a,b,(20,20),[]) is None
    assert choose(a,b,(20,20),[([20,30],0,30)]) is None
    result = choose(a,b,(20,20),[([24,30],9.9,10.1)])
    assert result['point'] == [24,20]
    assert choose(a,b,(20,20),[([0,0],0,1)]) is None
    reverse = choose(b,a,(24,20),[([20,30],9.9,10.1)])
    assert reverse['point'] == [20,20]


def test_hydra_preserves_manual_and_unobserved_points():
    read = lambda name: json.loads((ROOT/name).read_text())
    detail,ann,appearance,graph = map(read,('reference.detail.json','reference.landmarks.review.json',
                                          'reference.appearance.json','reference.graph.json'))
    tracks = track(detail,ann,appearance,max_gap=2)
    original = copy.deepcopy(tracks)
    result = refine(detail,appearance,tracks,graph)
    assert tracks == original
    assert result['tracks'] == tracks['tracks']
    assert result['guidance'] == {'contract':'A7_REFERENCE_GUIDANCE_V1','proposed':0,'rejected':0,'added':0,
                                 'before':{'within':147,'outside':0,'unknown':173},
                                 'after':{'within':147,'outside':0,'unknown':173}}
    assert not result['rigInferred'] and not result['artApproved']
    with pytest.raises(ValueError,match='Track reference mismatch'):
        refine(detail,appearance,{**tracks,'sourceSha256':'b'*64},graph)


def test_refine_adds_only_supported_candidate(monkeypatch):
    a = {(x,y):(40+(x*17+y*11)%100,50+(x*9+y*19)%130,30+(x*7+y*23)%100)
         for x in range(19,22) for y in range(17,24)}
    b = {(x+dx,y):rgb for (x,y),rgb in a.items() for dx in (-4,4)}
    a[20,30] = b[24,30] = (50,100,70)
    monkeypatch.setattr('visitor_forge_2d.reference_guided.unpack_appearance',
                        lambda app,detail:{('idle',0):a,('idle',1):b})
    detail = {'sourceSha256':'a'*64,'grid':[64,64]}
    tracks = {**detail,'contract':'A7_REFERENCE_TRACKS_V1','tracks':[
        {'action':'idle','name':'body','observations':[{'index':0,'status':'manual','point':[20,30]},
                                                     {'index':1,'status':'manual','point':[24,30]}]},
        {'action':'idle','name':'head','observations':[{'index':0,'status':'manual','point':[20,20]},
                                                     {'index':1,'status':'ambiguous'}]}]}
    graph = {**detail,'contract':'A7_REFERENCE_GRAPH_V1','edges':[
        {'a':'body','b':'head','minRatio':1,'maxRatio':1,'slack':.1}]}
    result = refine(detail,{},tracks,graph)
    assert result['guidance']['added'] == 1
    assert result['tracks'][1]['observations'][1]['point'] == [24,20]
    assert result['tracks'][0] == tracks['tracks'][0]
    assert tracks['tracks'][1]['observations'][1] == {'index':1,'status':'ambiguous'}
    tracks['tracks'][1]['observations'][1]['status'] = 'unobservable'
    assert refine(detail,{},tracks,graph)['guidance']['added'] == 0
