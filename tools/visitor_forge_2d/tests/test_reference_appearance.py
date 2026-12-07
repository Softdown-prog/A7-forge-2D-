import copy
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw
import pytest

from visitor_forge_2d.reference_detail import pack as pack_masks, unpack
from visitor_forge_2d.reference_appearance import pack, unpack_appearance
from visitor_forge_2d.reference_landmarks import track
from visitor_forge_2d.reference_match import match_appearance


def test_pack_source_and_mask_integrity(tmp_path):
    im=Image.new('RGB',(64,64),(20,30,40))
    ImageDraw.Draw(im).rectangle((2,3,12,15),fill=(100,150,80))
    src=tmp_path/'source.png'; im.save(src)
    mask=Image.new('L',(64,64)); ImageDraw.Draw(mask).rectangle((2,3,12,15),fill=255)
    mask.save(tmp_path/'idle_00.png')
    report={'contract':'A7_REFERENCE_REPORT_V1','sourceSha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'size':[64,64],'frames':[{'action':'idle','index':0,'box':[0,0,64,64]}]}
    (tmp_path/'reference.json').write_text(json.dumps(report))
    detail=pack_masks(tmp_path); appearance=pack(src,report,detail)
    assert appearance==pack(src,report,detail,'idle')
    decoded=unpack_appearance(appearance,detail)
    assert set(decoded['idle',0])==unpack(detail)['idle',0]
    assert set(decoded['idle',0].values())=={(100,150,80)}
    with pytest.raises(ValueError,match='integrity'):
        unpack_appearance({**appearance,'dataSha256':'b'*64},detail)
    with pytest.raises(ValueError,match='mismatch'):
        unpack_appearance({**appearance,'maskSha256':'b'*64},detail)
    bad=copy.deepcopy(appearance); bad['palette'][0][0]^=1
    with pytest.raises(ValueError,match='integrity'):
        unpack_appearance(bad,detail)
    with pytest.raises(ValueError,match='source mismatch'):
        pack(src,{**report,'sourceSha256':'b'*64},detail)
    with pytest.raises(ValueError,match='No foreground'):
        pack(src,report,detail,'walk')


def test_textured_interior_translation_and_uniform_rejection():
    a={(x,y):(30+(x*17+y*11)%100,40+(x*9+y*19)%130,30+(x*7+y*23)%100)
       for x in range(10,36) for y in range(10,36)}
    b={(x+3,y+2):rgb for (x,y),rgb in a.items()}
    result=match_appearance(a,b,(22,22))
    assert result['status']=='matched' and result['point']==[25,24]
    flat={p:(70,100,60) for p in a}
    assert match_appearance(flat,flat,(22,22))['status']=='ambiguous'
    assert match_appearance(a,{},(22,22))['status']=='missing'


def test_hydra_idle_appearance():
    path=Path(__file__).resolve().parents[1]/'projects/terrania/hydra'
    read=lambda name:json.loads((path/name).read_text())
    detail,ann=read('reference.detail.json'),read('reference.landmarks.json')
    app=read('reference.appearance.idle.json')
    colors=unpack_appearance(app,detail)
    assert len(colors)==6
    result=track(detail,ann,app)
    assert result==track(detail,ann,app)
    assert result['method']=='appearance' and not result['rigInferred']
    count=lambda t:sum(o['status']=='matched' for tr in t['tracks'] for o in tr['observations'])
    assert count(track(detail,ann))==16
    assert count(result)==41
    for tr in result['tracks']:
        if tr['name'].startswith('head_'):
            assert all(o['status']=='matched' for o in tr['observations'][1:])
    assert any(o['status']=='ambiguous' for tr in result['tracks'] for o in tr['observations'])
    bad=copy.deepcopy(ann); bad['seeds']=[{**bad['seeds'][0],'action':'walk'}]
    with pytest.raises(ValueError,match='Missing appearance frame'):
        track(detail,bad,app)
