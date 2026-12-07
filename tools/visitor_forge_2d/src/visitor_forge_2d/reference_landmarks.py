"""Explicit 2D landmarks and conservative temporal correspondence."""
import argparse
import json
import zlib
from pathlib import Path

from .reference_detail import SIZE, unpack
from .reference_anchors import validate_anchors

CONTRACT = 'A7_REFERENCE_LANDMARKS_V1'


def point(value):
    if not isinstance(value,list) or len(value)!=2 or any(type(v) is not int or not 0<=v<SIZE for v in value):
        raise ValueError('Expected grid coordinate')
    return tuple(value)


def patch(mask, center, radius):
    x,y=center
    return {(dx,dy) for dy in range(-radius,radius+1) for dx in range(-radius,radius+1)
            if (x+dx,y+dy) in mask}


def match(before, after, center, radius=4, search=5):
    template=patch(before,center,radius)
    x,y=center
    if not template or len(template)==(2*radius+1)**2:
        return {'status':'ambiguous','reason':'uninformative_patch'}
    scores=[]
    for yy in range(max(0,y-search),min(SIZE,y+search+1)):
        for xx in range(max(0,x-search),min(SIZE,x+search+1)):
            if (xx,yy) not in after:
                continue
            target=patch(after,(xx,yy),radius)
            score=len(template & target)/len(template | target)
            scores.append((score,xx,yy))
    if not scores:
        return {'status':'missing','reason':'no_foreground_candidate'}
    scores.sort(key=lambda s:(-s[0],s[2],s[1]))
    score,xx,yy=scores[0]
    other=max((s for s,a,b in scores[1:] if max(abs(a-xx),abs(b-yy))>1),default=0)
    margin=score-other
    evidence={'score':round(score,4),'margin':round(margin,4)}
    if score<.65:
        return {'status':'missing',**evidence}
    if margin<.08:
        return {'status':'ambiguous',**evidence}
    return {'status':'matched','point':[xx,yy],**evidence}


def track(detail, annotations, appearance=None, *, max_gap=0, deform=False):
    if type(deform) is not bool or (deform and appearance is None):
        raise ValueError("Deformation requires appearance and a boolean option")
    if type(max_gap) is not int or not 0 <= max_gap <= 2:
        raise ValueError("max_gap must be 0..2")
    if max_gap and appearance is None:
        raise ValueError("Recovery requires appearance")
    if annotations.get('contract')!=CONTRACT or annotations.get('sourceSha256')!=detail.get('sourceSha256') or annotations.get('grid')!=[SIZE,SIZE]:
        raise ValueError('Annotation reference mismatch')
    masks=unpack(detail)
    colors=None
    if appearance is not None:
        from .reference_appearance import unpack_appearance
        from .reference_match import match_appearance
        colors=unpack_appearance(appearance, detail)
        if deform:
            from .reference_deform import match_deformed
            match_appearance=match_deformed
    seeds=annotations['seeds']
    if not isinstance(seeds,list) or not 1<=len(seeds)<=256:
        raise ValueError('Expected 1..256 seeds')
    seen=set(); tracks=[]
    # Validate seeds before using them to index explicit intermediate anchors.
    for seed in seeds:
        name,action,index=seed['name'],seed['action'],seed['index']
        if not isinstance(name,str) or not name.isascii() or not name.isidentifier() or not isinstance(action,str) or type(index) is not int or (action,index) not in masks or (action,name) in seen:
            raise ValueError('Invalid or duplicate seed')
        seen.add((action,name))
    overrides=validate_anchors(annotations,masks,seeds,point)
    for seed in seeds:
        name,action,index=seed['name'],seed['action'],seed['index']
        center=point(seed['point'])
        if center not in masks[action,index]:
            raise ValueError('Seed outside foreground: '+name)
        observations=[{'index':index,'point':list(center),'status':'manual'}]
        sequence=[index]+sorted(i for a,i in masks if a==action and i>index)
        if colors is not None and any((action,i) not in colors for i in sequence):
            raise ValueError("Missing appearance frame for "+action)
        previous=masks[action,index]
        anchor=index
        for i in sorted(i for a,i in masks if a==action and i>index):
            override=overrides.get((action,name,i))
            if override is not None:
                observations.append(override)
                if override['status']=='manual':
                    center=tuple(override['point']); previous=masks[action,i]; anchor=i
                else:
                    anchor=None
                continue
            if anchor is None:
                observations.append({'index':i,'status':'unobservable'}); continue
            if i-anchor>max_gap+1 or (max_gap==0 and observations[-1]['status'] not in ('manual','matched')):
                observations.append({'index':i,'status':'untracked'}); continue
            current=masks[action,i]
            result=(match(previous,current,center) if colors is None else
                    match_appearance(colors[action,anchor],colors[action,i],center))
            if i-anchor>1 and result['status']=='matched':
                result={**result,'status':'reacquired','anchorIndex':anchor}
                # A gap is never filled; resume only after stronger evidence.
                if result['score']<.80 or result['margin']<.055:
                    result={'status':'ambiguous','reason':'weak_recovery',
                            'score':result['score'],'margin':result['margin']}
            observations.append({'index':i,**result})
            if result['status'] in ('matched','reacquired'):
                center=tuple(result['point']); previous=current; anchor=i
        tracks.append({'name':name,'action':action,'observations':observations})
    return {'contract':'A7_REFERENCE_TRACKS_V1','sourceSha256':detail['sourceSha256'],
            'grid':[SIZE,SIZE],'method':'mask' if colors is None else ('appearance-similarity' if deform else 'appearance'), 'maxGap':max_gap,'tracks':tracks,'rigInferred':False,'artApproved':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('detail','annotations','output'):
        parser.add_argument('--'+arg,required=True,type=Path)
    parser.add_argument('--appearance',type=Path)
    parser.add_argument('--max-gap',type=int,default=0)
    parser.add_argument('--deform',action='store_true')
    args=parser.parse_args()
    try:
        read=lambda path:json.loads(path.read_text(encoding='utf-8'))
        result=track(read(args.detail),read(args.annotations),read(args.appearance) if args.appearance else None,max_gap=args.max_gap,deform=args.deform)
        with args.output.open('x',encoding='utf-8') as stream:
            json.dump(result,stream,indent=2); stream.write('\n')
    except (ValueError,KeyError,TypeError,OSError,zlib.error) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__=='__main__':
    main()
