import hashlib
import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_temporal import analyze


def fixture(tmp_path, *, attached=False, same_color=False, persistent=False):
    sheet=Image.new('RGBA',(64*4,64)); frames=[]
    for col,(action,index) in enumerate([('idle',0),('idle',1),('attack',0),('attack',1)]):
        cell=Image.new('RGBA',(64,64)); draw=ImageDraw.Draw(cell)
        draw.rectangle((10,10,19,19),fill=(32,128,32,255))
        if action=='attack' and (index==0 or persistent):
            box=(20,12,29,16) if attached else (35,35,39,39)
            draw.rectangle(box,fill=(32,128,32,255) if same_color else (255,0,255,255))
        mask=cell.getchannel('A'); mask.save(tmp_path/f'{action}_{index:02}.png')
        sheet.paste(cell,(64*col,0))
        frames.append({'action':action,'index':index,'box':[64*col,0,64*(col+1),64],
                       'bounds':list(mask.getbbox())})
    source=tmp_path/'source.png'; sheet.save(source)
    report={'contract':'A7_REFERENCE_REPORT_V1','size':list(sheet.size),
            'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'frames':frames}
    return source,report


def run(path,source,report):
    return analyze(path,report,baseline_actions=('idle',),target_action='attack',aligned=True,source=source)


@pytest.mark.parametrize('options,hint,fraction',[
    ({},'priority-effect-review',1),
    ({'same_color':True},'ambiguous',0),
    ({'attached':True},'color-novel-review',1),
    ({'persistent':True},'color-novel-review',1),
])
def test_review_not_classification(tmp_path,options,hint,fraction):
    source,report=fixture(tmp_path,**options)
    before={p:p.read_bytes() for p in tmp_path.glob('*.png')}
    result=run(tmp_path,source,report)
    evidence=result['frames'][0]['regions'][0]['colorEvidence']
    assert evidence['reviewHint']==hint and evidence['unusualFraction']==fraction
    assert not result['effectsConfirmed'] and not result['masksModified']
    assert before=={p:p.read_bytes() for p in before}


def test_hash_mismatch(tmp_path):
    source,report=fixture(tmp_path); report['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='hash mismatch'):
        run(tmp_path,source,report)
