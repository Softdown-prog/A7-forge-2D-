"""Measure paired captures without treating suppressed pixels as a complete effect layer."""
from PIL import Image

from .reference_extract import extract_frame
from .reference_regions import describe as regions
from .reference_temporal import foreground
from .reference_topology import describe as topology


def metrics(mask):
    shape = topology(mask)
    if not shape['skeleton']:
        return {'skeletonCells':0,'mainTerminalCandidates':0}
    evidence = regions(mask,shape)
    return {'skeletonCells':len(shape['skeleton']),
            'mainTerminalCandidates':len(evidence['components'][0]['terminalCandidates'])}


def compare(original, variant, box, *, threshold=30, min_area=12, inset=3):
    if original.size != variant.size:
        raise ValueError('Paired images must have identical dimensions')
    _,a = extract_frame(original,box,threshold,min_area,inset)
    _,b = extract_frame(variant,box,threshold,min_area,inset)
    before,after = foreground(a),foreground(b)
    first = original.crop(box).convert('RGBA')
    second = variant.crop(box).convert('RGBA')
    changed = sum(p!=q for p,q in zip(first.getdata(),second.getdata(),strict=True))
    return {'originalPixels':len(before),'variantPixels':len(after),
            'removedForegroundPixels':len(before-after),'addedForegroundPixels':len(after-before),
            'changedRgbaPixels':changed,'originalGeometry':metrics(a),'variantGeometry':metrics(b)}
