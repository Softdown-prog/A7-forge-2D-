"""Bounded native-crop topology; geometric evidence, not anatomical joints."""
from pathlib import Path

from PIL import Image

from .reference_shape import NEIGHBORS, thin
from .reference_detail import keys


def graph_neighbors(p, points):
    x,y = p
    for dx,dy in NEIGHBORS:
        q = (x+dx,y+dy)
        if q not in points:
            continue
        # Suppress redundant diagonals when a cardinal bridge exists.
        if dx and dy and ((x+dx,y) in points or (x,y+dy) in points):
            continue
        yield q


def describe(mask):
    if mask.mode != 'L' or mask.width > 4096 or mask.height > 4096:
        raise ValueError('Expected bounded grayscale mask')
    bounds = mask.getbbox()
    if not bounds:
        return {'bounds':None,'grid':[0,0],'occupiedCells':0,'skeleton':[],
                'endpoints':[],'junctions':[],'components':[]}
    crop = mask.crop(bounds)
    # Retain native pixels for small silhouettes; never upscale.
    w,h = crop.size
    scale = min(1,128/max(w,h))
    size = (max(1,round(w*scale)),max(1,round(h*scale)))
    if size != crop.size:
        crop = crop.resize(size,Image.Resampling.BOX)
    points = {(i%size[0],i//size[0]) for i,v in enumerate(crop.tobytes()) if v>=64}
    skeleton = thin(points)
    graph = {p:set(graph_neighbors(p,skeleton)) for p in skeleton}
    order = lambda p:(p[1],p[0])
    endpoints = sorted((p for p,n in graph.items() if len(n)==1),key=order)
    junctions = sorted((p for p,n in graph.items() if len(n)>=3),key=order)
    pending = set(skeleton); components = []
    while pending:
        seed = min(pending,key=order); pending.remove(seed)
        stack = [seed]; members = {seed}
        while stack:
            for q in graph[stack.pop()] & pending:
                pending.remove(q); members.add(q); stack.append(q)
        edges = sum(len(graph[p]) for p in members)//2
        ends = sum(len(graph[p])==1 for p in members)
        cycles = edges-len(members)+1
        kind = ('point' if len(members)==1 else 'cycle' if not ends and cycles
                else 'branched' if any(len(graph[p])>=3 for p in members) else 'path')
        components.append({'nodes':len(members),'edges':edges,'endpoints':ends,
                           'cycleRank':cycles,'kind':kind})
    return {'bounds':list(bounds),'grid':list(size),'occupiedCells':len(points),
            'skeleton':[list(p) for p in sorted(skeleton,key=order)],
            'endpoints':[list(p) for p in endpoints],'junctions':[list(p) for p in junctions],
            'components':components}


def analyze(directory, report):
    if report.get('contract') != 'A7_REFERENCE_REPORT_V1':
        raise ValueError('Expected full reference report')
    frames = report['frames']; ids = keys(frames); results = []
    for frame,(action,index) in zip(frames,ids,strict=True):
        with Image.open(Path(directory)/f'{action}_{index:02}.png') as mask:
            x,y,r,b = frame['box']
            if mask.size != (r-x,b-y):
                raise ValueError('Mask dimensions differ from source cell')
            result = describe(mask)
            if result['bounds'] != frame['bounds']:
                raise ValueError('Mask bounds differ from report')
        results.append({'action':action,'index':index,**result})
    return {'contract':'A7_REFERENCE_TOPOLOGY_V1','sourceSha256':report['sourceSha256'],
            'coordinateSpace':'crop-relative-grid','maxGridSide':128,'frames':results,
            'rigInferred':False,'artApproved':False}
