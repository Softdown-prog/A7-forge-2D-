import copy
import json
from pathlib import Path

import pytest

from visitor_forge_2d.reference_graph import audit
from visitor_forge_2d.reference_landmarks import track

ROOT = Path(__file__).resolve().parents[1] / 'projects/terrania/hydra'


def fixture():
    def obs(i, status, p=None):
        return {'index':i,'status':status,**({'point':p} if p is not None else {})}
    tracks = {'contract':'A7_REFERENCE_TRACKS_V1','sourceSha256':'a'*64,'grid':[64,64],
              'tracks':[{'name':'body','action':'idle','observations':[
                  obs(0,'manual',[20,20]),obs(1,'manual',[20,20]),obs(2,'matched',[20,20]),obs(3,'manual',[20,20])]},
                        {'name':'head','action':'idle','observations':[
                  obs(0,'manual',[20,10]),obs(1,'matched',[50,10]),obs(2,'unobservable'),obs(3,'manual',[50,10])]}]}
    graph = {'contract':'A7_REFERENCE_GRAPH_V1','sourceSha256':'a'*64,'grid':[64,64],
             'edges':[{'a':'body','b':'head','minRatio':.5,'maxRatio':1.5,'slack':1}]}
    return tracks, graph


def test_conflict_unknown_and_nonmutation():
    tracks, graph = fixture()
    source = copy.deepcopy(tracks)
    report = audit(tracks,graph)
    assert tracks == source
    assert report['edgeChecks'] == {'within':1,'outside':2,'unknown':1}
    assert report['suspectAutomatic'] == [{'action':'idle','name':'head','index':1}]
    assert len(report['manualConflicts']) == 3
    assert report['automaticCandidates'] == 2 and report['notFlaggedAutomatic'] == 1
    assert not report['rigInferred'] and not report['artApproved']


def test_bad_graph_and_observations():
    tracks, graph = fixture()
    with pytest.raises(ValueError,match='mismatch'):
        audit(tracks,{**graph,'sourceSha256':'b'*64})
    with pytest.raises(ValueError,match='Duplicate'):
        audit(tracks,{**graph,'edges':graph['edges']+[{'a':'head','b':'body','minRatio':.5,'maxRatio':1.5,'slack':1}]})
    with pytest.raises(ValueError,match='tolerance'):
        audit(tracks,{**graph,'edges':[{**graph['edges'][0],'slack':True}]})
    with pytest.raises(ValueError,match='Missing edge endpoint'):
        audit(tracks,{**graph,'edges':[{**graph['edges'][0],'b':'tail'}]})
    bad = copy.deepcopy(tracks); bad['tracks'][1]['observations'][2]['point'] = [20,10]
    with pytest.raises(ValueError,match='cannot contain coordinates'):
        audit(bad,graph)
    bad = copy.deepcopy(tracks); bad['tracks'][1]['observations'][0]['point'] = [20,20]
    with pytest.raises(ValueError,match='Zero baseline'):
        audit(bad,graph)


def test_hydra_all_actions():
    read = lambda name: json.loads((ROOT/name).read_text())
    tracks = track(read('reference.detail.json'),read('reference.landmarks.review.json'),
                   read('reference.appearance.json'),max_gap=2)
    graph = read('reference.graph.json')
    report = audit(tracks,graph)
    assert len(report['relations']) == 50
    assert report['edgeChecks'] == {'within':147,'outside':0,'unknown':173}
    assert report['automaticCandidates'] == 180
    assert report['notFlaggedAutomatic'] == 180
    assert report['suspectAutomatic'] == []
    assert report == audit(tracks,graph)
