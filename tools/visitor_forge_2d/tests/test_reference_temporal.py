import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_temporal import analyze


def fixture(tmp_path, targets, shift=0):
    frames=[]
    for action, extras in [('idle',[[],[]]),('walk',[[],[]]),('attack',targets)]:
        for i, boxes in enumerate(extras):
            mask=Image.new('L',(64,64)); d=ImageDraw.Draw(mask)
            x=10+(shift if action=='attack' else 0)
            d.rectangle((x,10,x+9,19),fill=255)
            for box in boxes:
                d.rectangle(box,fill=255)
            mask.save(tmp_path/f'{action}_{i:02}.png')
            frames.append({'action':action,'index':i,'box':[0,0,64,64],'bounds':list(mask.getbbox())})
    return {'contract':'A7_REFERENCE_REPORT_V1','sourceSha256':'a'*64,'frames':frames}


def run(path,report,**kw):
    return analyze(path,report,baseline_actions=('idle','walk'),target_action='attack',**kw)


def test_detached_and_attached_novelty_preserves_masks(tmp_path):
    report=fixture(tmp_path,[[(35,35,39,39),(20,13,28,15)],[]])
    before={p:p.read_bytes() for p in tmp_path.glob('*.png')}
    result=run(tmp_path,report,aligned=True,tolerance=2)
    a,b=result['frames']
    assert {r['kind'] for r in a['regions']}=={'attached-novel','detached-novel'}
    assert a['baselineSupportedPixels']+a['novelPixels']==a['foregroundPixels']
    assert a['smallNovelPixels']+sum(r['pixels'] for r in a['regions'])==a['novelPixels']
    assert all(r['otherTargetOverlap']==0 for r in a['regions'])
    assert not b['regions'] and not result['effectsConfirmed']
    assert before=={p:p.read_bytes() for p in before}


def test_unanchored_displacement_is_unknown(tmp_path):
    report=fixture(tmp_path,[[],[]],shift=30)
    result=run(tmp_path,report,aligned=True)
    assert all(f['regions'][0]['kind']=='unanchored-unknown' for f in result['frames'])
    assert all(f['regions'][0]['otherTargetOverlap']==1 for f in result['frames'])


def test_small_motion_within_tolerance(tmp_path):
    report=fixture(tmp_path,[[],[]],shift=2)
    result=run(tmp_path,report,aligned=True,tolerance=3)
    assert all(f['novelPixels']==0 for f in result['frames'])


def test_alignment_and_baseline_required(tmp_path):
    report=fixture(tmp_path,[[],[]])
    with pytest.raises(ValueError,match='alignment'):
        run(tmp_path,report)
    report['frames'].pop(0)
    with pytest.raises(ValueError,match='baseline'):
        run(tmp_path,report,aligned=True)
