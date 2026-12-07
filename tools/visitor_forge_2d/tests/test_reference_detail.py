import copy
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw
import pytest

from visitor_forge_2d.reference_detail import pack, unpack
from visitor_forge_2d.reference_landmarks import match, track


def test_pack_roundtrip_and_integrity(tmp_path):
    im=Image.new('L',(64,64)); ImageDraw.Draw(im).rectangle((2,3,12,15),fill=255)
    im.save(tmp_path/'idle_00.png')
    (tmp_path/'reference.json').write_text(json.dumps({'contract':'A7_REFERENCE_REPORT_V1','sourceSha256':'a'*64,'frames':[{'action':'idle','index':0,'box':[0,0,64,64]}]}))
    detail=pack(tmp_path)
    assert detail==pack(tmp_path)
    assert unpack(detail)['idle',0]=={(x,y) for x in range(2,13) for y in range(3,16)}
    with pytest.raises(ValueError,match='integrity'):
        unpack({**detail,'maskSha256':'b'*64})
    with pytest.raises(ValueError,match='Duplicate'):
        unpack({**detail,'frames':detail['frames']*2})


def test_translation_and_ambiguous_patch():
    a={(x,y) for x in range(15,22) for y in range(15,22) if x<18 or y>18}
    b={(x+3,y+2) for x,y in a}
    result=match(a,b,(17,18))
    assert result['status']=='matched'
    assert result['point']==[20,20]
    full={(x,y) for x in range(5,35) for y in range(5,35)}
    assert match(full,full,(20,20))['status']=='ambiguous'
    assert match(a,set(),(17,18))['status']=='missing'


def test_real_hydra_masks_and_tracks():
    path=Path(__file__).resolve().parents[1]/'projects/terrania/hydra'
    detail=json.loads((path/'reference.detail.json').read_text())
    annotations=json.loads((path/'reference.landmarks.json').read_text())
    masks=unpack(detail)
    assert len(masks)==32 and all(masks.values())
    assert detail['maskSha256']=='4b3141a03b78d1aa812439e341cf638c955f12b89320c9470971e5ed66ef7623'
    first=track(detail,annotations)
    assert first==track(detail,annotations)
    assert len(first['tracks'])==11
    assert not first['rigInferred']
    assert all(len(t['observations'])==6 for t in first['tracks'])
    assert any(o['status']=='ambiguous' for t in first['tracks'] for o in t['observations'])
    assert all(o['status']=='matched' for t in first['tracks'] if t['name']=='front_foot_near' for o in t['observations'][1:])
    with pytest.raises(ValueError,match='mismatch'):
        track(detail,{**annotations,'sourceSha256':'b'*64})
    bad=copy.deepcopy(annotations); bad['seeds'][0]['point']=[0,0]
    with pytest.raises(ValueError,match='outside foreground'):
        track(detail,bad)
