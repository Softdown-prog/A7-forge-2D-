"""Conservative geometric region evidence from a mask and adaptive skeleton."""
from collections import deque
from pathlib import Path
from statistics import median

from PIL import Image

from .reference_detail import keys
from .reference_shape import NEIGHBORS
from .reference_topology import graph_neighbors

CARDINAL = NEIGHBORS[::2]


def order(p):
    return p[1], p[0]


def adjacent(p, offsets):
    return ((p[0]+dx,p[1]+dy) for dx,dy in offsets)


def components(points):
    pending = set(points)
    while pending:
        seed = min(pending,key=order); pending.remove(seed)
        group = {seed}; queue = deque([seed])
        while queue:
            for q in adjacent(queue.popleft(),NEIGHBORS):
                if q in pending:
                    pending.remove(q); group.add(q); queue.append(q)
        yield group


def thickness(points):
    """Integer L1 distance to background, including outside the grid."""
    distance = {p:1 for p in points if any(q not in points for q in adjacent(p,CARDINAL))}
    queue = deque(distance)
    while queue:
        p = queue.popleft()
        for q in adjacent(p,CARDINAL):
            if q in points and q not in distance:
                distance[q] = distance[p]+1; queue.append(q)
    return distance


def describe(mask, topology):
    bounds = mask.getbbox()
    if not bounds or list(bounds) != topology['bounds'] or mask.mode != 'L':
        raise ValueError('Mask and topology bounds differ')
    w,h = topology['grid']
    cw,ch = bounds[2]-bounds[0],bounds[3]-bounds[1]
    scale = min(1,128/max(cw,ch))
    if (w,h) != (max(1,round(cw*scale)),max(1,round(ch*scale))):
        raise ValueError('Invalid topology grid')
    crop = mask.crop(bounds)
    if crop.size != (w,h):
        crop = crop.resize((w,h),Image.Resampling.BOX)
    points = {(i%w,i//w) for i,v in enumerate(crop.tobytes()) if v>=64}
    skeleton = {tuple(p) for p in topology['skeleton']}
    if not skeleton or not skeleton <= points or len(points) != topology['occupiedCells']:
        raise ValueError('Skeleton differs from foreground')
    distance = thickness(points)
    graph = {p:set(graph_neighbors(p,skeleton)) for p in skeleton}
    groups = sorted(components(points),key=lambda g:(-len(g),order(min(g,key=order))))
    result = []
    for index,group in enumerate(groups):
        nodes = skeleton & group
        peak = max(distance[p] for p in group)
        # A broad plateau is one candidate, not one joint per pixel.
        core = {p for p in group if distance[p]*5 >= peak*3}
        core_regions = []
        for region in components(core):
            best = min(region,key=lambda p:(-distance[p],order(p)))
            core_regions.append({'point':list(best),'cells':len(region),'radiusL1':distance[best]})
        branches = []; short = 0; seen = set()
        for tip in sorted(nodes,key=order):
            if len(graph[tip]) != 1 or tip in core:
                continue
            path = [tip]; previous = None; current = tip
            while True:
                choices = graph[current] - ({previous} if previous is not None else set())
                if current != tip and (current in core or len(graph[current]) != 2):
                    break
                if len(choices) != 1:
                    break
                nxt = next(iter(choices)); path.append(nxt)
                previous,current = current,nxt
            edge_key = frozenset(frozenset((a,b)) for a,b in zip(path,path[1:]))
            if edge_key in seen:
                continue
            seen.add(edge_key)
            anchored = current in core or len(graph[current]) >= 3
            length = len(path)-1
            if length < max(3,(peak+1)//2):
                short += 1; continue
            branches.append({'tip':list(tip),'base':list(current),'path':[list(p) for p in path],
                             'steps':length,'medianRadiusL1':median(distance[p] for p in path),
                             'attachment':'core' if current in core else 'junction' if anchored else 'unanchored'})
        result.append({'component':index,'cells':len(group),'skeletonCells':len(nodes),
                       'roleHint':'largest' if index==0 else 'detached-unknown',
                       'coreCandidates':core_regions,'terminalCandidates':branches,
                       'shortTerminalPaths':short})
    return {'bounds':list(bounds),'grid':[w,h],'components':result}


def analyze(directory, report, topology):
    if (report.get('contract') != 'A7_REFERENCE_REPORT_V1' or
            topology.get('contract') != 'A7_REFERENCE_TOPOLOGY_V1' or
            report['sourceSha256'] != topology['sourceSha256']):
        raise ValueError('Reference/topology contract mismatch')
    frames = report['frames']; ids = keys(frames)
    if ids != keys(topology['frames']):
        raise ValueError('Reference/topology frame mismatch')
    results = []
    for frame,shape,(action,index) in zip(frames,topology['frames'],ids,strict=True):
        with Image.open(Path(directory)/f'{action}_{index:02}.png') as mask:
            x,y,r,b = frame['box']
            if mask.size != (r-x,b-y) or frame['bounds'] != shape['bounds']:
                raise ValueError('Mask geometry differs from report')
            results.append({'action':action,'index':index,**describe(mask,shape)})
    return {'contract':'A7_REFERENCE_REGIONS_V1','sourceSha256':report['sourceSha256'],
            'coordinateSpace':'crop-relative-grid','frames':results,
            'rigInferred':False,'artApproved':False,'semanticLabelsInferred':False}
