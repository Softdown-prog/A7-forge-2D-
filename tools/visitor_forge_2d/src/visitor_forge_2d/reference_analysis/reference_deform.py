"""Bounded, optional 2D similarity search; not a pose or occlusion solver."""
from math import cos, radians, sin

from .reference_detail import SIZE
from .reference_match import edges, match_appearance, window

# Discrete hypotheses; avoid arbitrary affine warps and unbounded search.
TRANSFORMS = ((0, 1.0), (-45, 1.0), (45, 1.0), (-90, 1.0), (90, 1.0),
              (180, 1.0), (0, .8), (0, 1.25), (-45, .8), (45, .8),
              (-45, 1.25), (45, 1.25))


def transformed(colors, center, radius, angle, scale):
    """Inverse-map a fixed window with nearest-cell sampling."""
    c, s = cos(radians(angle)), sin(radians(angle))
    cx, cy = center
    result = {}
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            dx = round((c*x + s*y)/scale)
            dy = round((-s*x + c*y)/scale)
            if (cx+dx, cy+dy) in colors:
                result[x,y] = colors[cx+dx,cy+dy]
    return result


def score_patch(a, ea, b, eb):
    common = a.keys() & b.keys()
    if len(common) < 9:
        return 0.0
    shape = len(common)/len(a.keys() | b.keys())
    # Require overlap on both sides; never match a tiny visible fragment alone.
    if shape < .60:
        return 0.0
    color = max(0, 1-sum(abs(a[p][0]-b[p][0])+abs(a[p][1]-b[p][1])+abs(a[p][2]-b[p][2])
                         for p in common)/(192*len(common)))
    shared = ea.keys() & eb.keys()
    texture = max(0, 1-sum(abs(ea[k]-eb[k]) for k in shared)/(40*len(shared))) if shared else 0
    return .35*shape + .45*color + .20*texture


def best_deformed(before, after, center, radius=4, search=10):
    template = window(before, center, radius)
    if len(template) < 9 or len(set(template.values())) < 3:
        return {'status':'ambiguous','reason':'uninformative_deformation_patch'}
    templates = []
    for angle, scale in TRANSFORMS:
        a = transformed(before, center, radius, angle, scale)
        if len(a) >= 9 and len(set(a.values())) >= 3:
            templates.append((a, edges(a), angle, scale))
    x,y = center
    scores = []
    for yy in range(max(0,y-search), min(SIZE,y+search+1)):
        for xx in range(max(0,x-search), min(SIZE,x+search+1)):
            if (xx,yy) not in after:
                continue
            b = window(after,(xx,yy),radius)
            if len(b) < 9:
                continue
            eb = edges(b)
            # One score per position, not per transform. A small complexity
            # penalty prefers unchanged appearance when evidence is equal.
            score, angle, scale = max((score_patch(a,ea,b,eb)-(.015 if angle or scale != 1 else 0), angle, scale)
                                      for a,ea,angle,scale in templates)
            scores.append((score,xx,yy,angle,scale))
    if not scores:
        return {'status':'missing','reason':'no_deformation_candidate'}
    scores.sort(key=lambda v:(-v[0],v[2],v[1]))
    score,xx,yy,angle,scale = scores[0]
    other = max((s for s,a,b,_,_ in scores[1:] if max(abs(a-xx),abs(b-yy))>1),default=0)
    evidence = {'score':round(score,4),'margin':round(score-other,4)}
    if score < .80:
        return {'status':'missing',**evidence}
    if score-other < .055:
        return {'status':'ambiguous',**evidence}
    return {'status':'matched','point':[xx,yy],'angle':angle,'scale':scale,**evidence}


def match_deformed(before, after, center):
    """Keep accepted legacy matches; try a conservative transform only on failure."""
    original = match_appearance(before,after,center)
    if original['status'] == 'matched':
        return original
    result = best_deformed(before,after,center)
    if result['status'] != 'matched':
        return {**original,'deformationStatus':result['status']}
    reverse = best_deformed(after,before,tuple(result['point']))
    if reverse['status'] != 'matched' or max(abs(a-b) for a,b in zip(reverse['point'],center))>1:
        return {**original,'deformationStatus':'ambiguous','deformationReason':'reverse_check_failed'}
    return {**result,'matchMethod':'similarity','reversePoint':reverse['point']}
