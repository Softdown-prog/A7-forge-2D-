from PIL import Image
from visitor_forge_2d.reference_region_appearance import recover_pairs, patch_descriptor


def c(x, rgb):
    d=(rgb,{tuple(v//64 for v in rgb):1})
    return {'tip':[x,0],'base':[x,10],'length':10,'descriptor':[d,d]}


def test_color_resolves_geometric_tie():
    red=(255,0,0); blue=(0,0,255)
    assert recover_pairs([c(0,red),c(0,blue)],[c(0,blue),c(0,red)],4,set(),set())==[(0,1,0),(1,0,0)]


def test_same_color_ambiguity_and_existing_matches():
    a=c(0,(255,0,0)); b=c(0,(0,0,255))
    assert not recover_pairs([a],[a,a],4,set(),set())
    assert not recover_pairs([a,b],[b,a],4,{0,1},{0,1})
    assert not recover_pairs([a],[a],4,set(),set())
    assert not recover_pairs([a],[c(9,(255,0,0)),b],4,set(),set())


def test_missing_descriptor_blocks_competitor():
    a=c(0,(255,0,0)); b=c(0,(0,0,255)); b['descriptor']=None
    assert not recover_pairs([a],[a,b],4,set(),set())


def test_patch_only_samples_foreground():
    im=Image.new('RGB',(9,9),(0,0,255)); mask=Image.new('L',im.size)
    for x in range(3,6):
        for y in range(3,6):
            im.putpixel((x,y),(255,0,0));mask.putpixel((x,y),255)
    assert patch_descriptor(im,mask,[4,4])==((255,0,0),{(3,0,0):1})
    assert patch_descriptor(im,mask,[0,0]) is None
