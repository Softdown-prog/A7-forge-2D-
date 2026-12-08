from visitor_forge_2d.reference_material_texture import describe, predict, analyze
from test_reference_materials import fixture


def stripes(vertical):
    return {(x,y): ((20,20,20) if (x if vertical else y)%2 else (220,220,220))
            for x in range(8) for y in range(8)}


def test_equal_color_different_direction():
    a,b=describe(stripes(True)),describe(stripes(False))
    assert a['color']==b['color']
    assert a['texture'][1]>a['texture'][2] and b['texture'][2]>b['texture'][1]
    prototypes={'vertical':[a],'horizontal':[b]}
    assert predict(a,prototypes,texture=False)=='unknown'
    assert predict(a,prototypes,texture=True)=='vertical'


def test_sparse_and_missing_class_abstain():
    assert describe({(x*2,y*2):(10,20,30) for x in range(4) for y in range(4)}) is None
    a=describe(stripes(True))
    assert predict(a,{'wood':[a],'metal':[]},texture=True)=='unknown'
    assert predict(None,{'wood':[a]},texture=True)=='unknown'


def test_same_splits_and_no_mask_changes(tmp_path):
    source,layout,checker,policy=fixture(tmp_path)
    before=source.read_bytes()
    result=analyze(source,layout,checker,policy)
    assert result['trainingSamples']==2 and result['validationSamples']==2
    assert result['colorOnly']==result['colorTexture']=={'correct':2,'unknown':0,'wrong':0}
    assert result['candidatePixels']==288 and not result['materialMasksChanged']
    assert source.read_bytes()==before
    assert result==analyze(source,layout,checker,policy)
