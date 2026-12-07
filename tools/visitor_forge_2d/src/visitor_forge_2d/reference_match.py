"""Conservative local appearance matching using color, texture and shape."""
from .reference_detail import SIZE


def window(colors, center, radius):
    x,y=center
    return {(dx,dy):colors[x+dx,y+dy] for dy in range(-radius,radius+1)
            for dx in range(-radius,radius+1) if (x+dx,y+dy) in colors}


def luma(rgb):
    return (rgb[0]+2*rgb[1]+rgb[2])/4


def edges(patch):
    return {(x,y,dx,dy):luma(patch[x+dx,y+dy])-luma(rgb)
            for (x,y),rgb in patch.items() for dx,dy in ((1,0),(0,1))
            if (x+dx,y+dy) in patch}


def candidates(before, after, center, radius, search):
    a=window(before,center,radius)
    if len(a)<9 or (len(a)==(2*radius+1)**2 and len(set(a.values()))<3):
        return [], 'uninformative_patch'
    ea=edges(a); x,y=center; scores=[]
    for yy in range(max(0,y-search),min(SIZE,y+search+1)):
        for xx in range(max(0,x-search),min(SIZE,x+search+1)):
            if (xx,yy) not in after:
                continue
            b=window(after,(xx,yy),radius); common=a.keys() & b.keys()
            if len(common)<9:
                continue
            shape=len(common)/len(a.keys() | b.keys())
            color=max(0,1-sum(sum(abs(u-v) for u,v in zip(a[p],b[p]))/3 for p in common)/(64*len(common)))
            eb=edges(b); shared=ea.keys() & eb.keys()
            texture=max(0,1-sum(abs(ea[k]-eb[k]) for k in shared)/(40*len(shared))) if shared else 0
            score=.35*shape+.45*color+.20*texture
            scores.append((score,xx,yy))
    return sorted(scores,key=lambda s:(-s[0],s[2],s[1])), None


def best(before,after,center,radius,search):
    scores,reason=candidates(before,after,center,radius,search)
    if reason:
        return {'status':'ambiguous','reason':reason}
    if not scores:
        return {'status':'missing','reason':'no_foreground_candidate'}
    score,x,y=scores[0]
    alternative=max((s for s,a,b in scores[1:] if max(abs(a-x),abs(b-y))>1),default=0)
    margin=score-alternative
    evidence={'score':round(score,4),'margin':round(margin,4)}
    if score<.72:
        return {'status':'missing',**evidence}
    if margin<.035:
        return {'status':'ambiguous',**evidence}
    return {'status':'matched','point':[x,y],**evidence}


def match_appearance(before,after,center,radius=4,search=5):
    result=best(before,after,center,radius,search)
    if result['status']!='matched':
        return result
    reverse=best(after,before,tuple(result['point']),radius,search)
    if reverse['status']!='matched' or max(abs(a-b) for a,b in zip(reverse['point'],center))>1:
        return {'status':'ambiguous','reason':'reverse_check_failed','score':result['score'],'margin':result['margin']}
    return result
