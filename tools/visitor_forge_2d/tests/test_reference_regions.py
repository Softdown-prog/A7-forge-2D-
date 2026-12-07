import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_topology import describe as topology
from visitor_forge_2d.reference_regions import describe, thickness


def test_body_with_appendage_and_detached_point():
    mask=Image.new('L',(80,80)); d=ImageDraw.Draw(mask)
    d.rectangle((15,20,40,45),fill=255)
    d.rectangle((41,31,65,34),fill=255)
    d.point((5,5),fill=255)
    result=describe(mask,topology(mask))
    main,detached=result['components']
    assert main['roleHint']=='largest' and detached['roleHint']=='detached-unknown'
    assert main['coreCandidates'][0]['radiusL1']==13
    assert any(b['attachment']=='core' and b['steps']>=15 for b in main['terminalCandidates'])
    assert detached['cells']==1 and not detached['terminalCandidates']


def test_line_and_cycle_do_not_invent_anatomy():
    mask=Image.new('L',(32,32)); d=ImageDraw.Draw(mask)
    d.rectangle((3,3,20,20),outline=255)
    result=describe(mask,topology(mask))['components'][0]
    assert not result['terminalCandidates']
    assert result['coreCandidates'][0]['radiusL1']==1


def test_thickness_is_distance_to_background():
    p={(x,y) for x in range(5) for y in range(5)}
    d=thickness(p)
    assert d[(0,0)]==1 and d[(2,2)]==3 and d[(1,1)]==2


def test_bad_topology_rejected():
    mask=Image.new('L',(20,20),255)
    shape=topology(mask); shape['skeleton'].append([99,99])
    with pytest.raises(ValueError,match='foreground'):
        describe(mask,shape)
