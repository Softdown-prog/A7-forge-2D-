from PIL import Image, ImageDraw
from visitor_forge_2d.reference_shape import thin
from visitor_forge_2d.reference_topology import describe


def test_thin_preserves_disjoint_compact_components():
    small = {(x,y) for x in range(2) for y in range(2)}
    other = {(x+10,y+10) for x,y in small}
    result = thin(small|other)
    assert result & small and result & other
    assert result <= small|other
    assert thin(result)==result


def test_native_crop_no_upscale():
    mask = Image.new('L',(256,256))
    ImageDraw.Draw(mask).rectangle((119,184,136,203),fill=255)
    d = describe(mask)
    assert d['bounds']==[119,184,137,204]
    assert d['grid']==[18,20]
    assert d['occupiedCells']==360 and d['skeleton']


def test_cycle_and_point_not_fake_endpoints():
    mask = Image.new('L',(30,30))
    draw = ImageDraw.Draw(mask)
    draw.rectangle((2,2,15,15),outline=255)
    draw.point((25,25),fill=255)
    d = describe(mask)
    assert not d['endpoints']
    assert {c['kind'] for c in d['components']}=={'cycle','point'}
    assert sum(c['cycleRank'] for c in d['components'])==1


def test_large_crop_bounded_and_aspect_preserved():
    mask = Image.new('L',(256,256))
    ImageDraw.Draw(mask).rectangle((0,0,255,127),fill=255)
    d = describe(mask)
    assert d['grid']==[128,64] and d['skeleton']
