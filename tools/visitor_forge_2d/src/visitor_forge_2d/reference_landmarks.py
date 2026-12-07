"""Explicit 2D landmarks and conservative mask-only temporal correspondence."""
import argparse
import json
from pathlib import Path

from .reference_detail import SIZE, unpack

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


def track(detail, annotations):
    if annotations.get('contract')!=CONTRACT or annotations.get('sourceSha256')!=detail.get('sourceSha256') or annotations.get('grid')!=[SIZE,SIZE]:
        raise ValueError('Annotation reference mismatch')
    masks=unpack(detail)
    seeds=annotations['seeds']
    if not isinstance(seeds,list) or not 1<=len(seeds)<=256:
        raise ValueError('Expected 1..256 seeds')
    seen=set(); tracks=[]
    for seed in seeds:
        name,action,index=seed['name'],seed['action'],seed['index']
        if not isinstance(name,str) or not name.isascii() or not name.isidentifier() or type(index) is not int or (action,index) not in masks or (action,name) in seen:
            raise ValueError('Invalid or duplicate seed')
        seen.add((action,name)); center=point(seed['point'])
        if center not in masks[action,index]:
            raise ValueError('Seed outside foreground: '+name)
        observations=[{'index':index,'point':list(center),'status':'manual'}]
        previous=masks[action,index]
        for i in sorted(i for a,i in masks if a==action and i>index):
            if i!=observations[-1]['index']+1 or observations[-1]['status'] not in ('manual','matched'):
                observations.append({'index':i,'status':'untracked'}); continue
            current=masks[action,i]
            result=match(previous,current,center)
            observations.append({'index':i,**result})
            if result['status']=='matched':
                center=tuple(result['point']); previous=current
        tracks.append({'name':name,'action':action,'observations':observations})
    return {'contract':'A7_REFERENCE_TRACKS_V1','sourceSha256':detail['sourceSha256'],
            'grid':[SIZE,SIZE],'tracks':tracks,'rigInferred':False,'artApproved':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('detail','annotations','output'):
        parser.add_argument('--'+arg,required=True,type=Path)
    args=parser.parse_args()
    try:
        read=lambda path:json.loads(path.read_text(encoding='utf-8'))
        result=track(read(args.detail),read(args.annotations))
        with args.output.open('x',encoding='utf-8') as stream:
            json.dump(result,stream,indent=2); stream.write('\n')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__=='__main__':
    main()
