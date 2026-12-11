"""Independent Canvas affine and Bezier relation verifier; no training or raster I/O."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

REVISION = '46a4f2d20388be705703b5682261e9d78aedd88b'
FAMILIES = ('translate','rotate','uniform_scale','anisotropic_scale','reflect','shear','compose','inverse','quadratic_split','cubic_split')
FLAGS = {'art_approved':False,'training_approved':False}
EPS = 1e-10
COORD = 'normalized_xy_y_down'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(items):
        out={}
        for k,v in items:
            require(k not in out,'duplicate JSON key');out[k]=v
        return out
    def bad(value):
        raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)


def read(path,limit=32*1024*1024):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=limit,'invalid file')
    raw=path.read_bytes();require(len(raw)<=limit,'file exceeds limit');return raw


def number(x):
    require(type(x) in (int,float) and math.isfinite(x) and abs(x)<=100,'invalid numeric value')
    return x


def vector(x,n):
    require(isinstance(x,list) and len(x)==n,'invalid vector')
    return [number(v) for v in x]


def fields(x,keys):
    require(isinstance(x,dict) and set(x)==set(keys.split()),'invalid fields')


def point(p):
    p=vector(p,2);require(all(.01-EPS<=v<=.99+EPS for v in p),'outside canvas');return p


def apply(m,p):
    a,b,c,d,e,f=m;x,y=p
    return [a*x+c*y+e,b*x+d*y+f]


def determinant(m):
    return m[0]*m[3]-m[1]*m[2]


def multiply(a,b):
    u=apply(a,b[4:]);return [a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],*u]


def invert(m):
    a,b,c,d,e,f=m;det=determinant(m);require(abs(det)>EPS,'singular matrix')
    return [d/det,-b/det,-c/det,a/det,(c*f-d*e)/det,(b*e-a*f)/det]


def around(a,b,c,d,p):
    x,y=point(p);return [a,b,c,d,x-a*x-c*y,y-b*x-d*y]


def matrix(f,p):
    if f=='translate':
        fields(p,'offset');return [1,0,0,1,*vector(p['offset'],2)]
    if f in ('compose','inverse'):
        if f=='compose':
            fields(p,'first second');return multiply(vector(p['second'],6),vector(p['first'],6))
        fields(p,'matrix');return invert(vector(p['matrix'],6))
    if f in ('rotate','reflect'):
        key='angle' if f=='rotate' else 'axis_angle';fields(p,key+' pivot');a=number(p[key]);c,s=math.cos(a),math.sin(a)
        return around(c,s,-s,c,p['pivot']) if f=='rotate' else around(c*c-s*s,2*c*s,2*c*s,s*s-c*c,p['pivot'])
    if f in ('uniform_scale','anisotropic_scale'):
        fields(p,'scale pivot');sx,sy=[number(p['scale'])]*2 if f=='uniform_scale' else vector(p['scale'],2)
        require(sx>0 and sy>0,'invalid scale');return around(sx,0,0,sy,p['pivot'])
    fields(p,'shear_x pivot');return around(1,0,number(p['shear_x']),1,p['pivot'])


def program(points,curve=False):
    cmds=[{'op':'moveTo','args':points[0]}]
    if curve:
        cmds.append({'op':'quadraticCurveTo' if len(points)==3 else 'bezierCurveTo','args':[v for p in points[1:] for v in p]})
    else:
        cmds.extend({'op':'lineTo','args':p} for p in points[1:]);cmds.append({'op':'closePath','args':[]})
    return {'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':COORD,'commands':cmds}


def polygon(p):
    fields(p,'schema coordinates commands');require(p['schema']=='A7_CANVAS_GEOMETRY_V1' and p['coordinates']==COORD,'invalid program')
    cmds=p['commands'];require(isinstance(cmds,list) and 4<=len(cmds)<=8,'invalid polygon count')
    for c in cmds:fields(c,'op args')
    require([c['op'] for c in cmds]==['moveTo']+['lineTo']*(len(cmds)-2)+['closePath'] and cmds[-1]['args']==[],'invalid polygon path')
    pts=[point(c['args']) for c in cmds[:-1]]
    turns=[(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]) for a,b,c in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])]
    require(all(t>EPS for t in turns) or all(t<-EPS for t in turns),'nonconvex or degenerate polygon');return pts


def subdivide(points,t):
    left=[points[0]];right=[points[-1]]
    while len(points)>1:
        points=[[x+t*(u-x),y+t*(v-y)] for (x,y),(u,v) in zip(points,points[1:])]
        left.append(points[0]);right.append(points[-1])
    return left,right[::-1]


def solve(source):
    """Only source and operation: never receives target, measurements or seed."""
    f=source['operation'];require(f in FAMILIES,'unknown operation')
    if f.endswith('_split'):
        fields(source,'operation control_points t');n=3 if f=='quadratic_split' else 4
        pts=source['control_points'];require(isinstance(pts,list) and len(pts)==n,'invalid curve degree')
        pts=[point(p) for p in pts];t=number(source['t']);require(0<t<1,'invalid split parameter')
        l,r=subdivide(pts,t)
        return {'left':program(l,True),'right':program(r,True),'left_control_points':l,'right_control_points':r}
    fields(source,'operation source parameters');pts=polygon(source['source']);m=matrix(f,source['parameters'])
    require(abs(determinant(m))>EPS,'singular matrix');dest=[point(apply(m,p)) for p in pts]
    return {'matrix':m,'program':program(dest)}


def compare(actual,expected):
    """Exact structure/types except int/float interchange; absolute numerical error."""
    if isinstance(actual,dict):
        require(isinstance(expected,dict) and actual.keys()==expected.keys(),'target structure mismatch')
        return max((compare(v,expected[k]) for k,v in actual.items()),default=0.)
    if isinstance(actual,list):
        require(isinstance(expected,list) and len(actual)==len(expected),'target length mismatch')
        return max((compare(a,b) for a,b in zip(actual,expected)),default=0.)
    if type(actual) in (int,float):return abs(actual-number(expected))
    require(type(actual) is type(expected) and actual==expected,'target value mismatch');return 0.


def verify(root,expected):
    root=Path(root);raw=read(root/'corpus.json',65536);require(digest(raw)==expected,'corpus hash mismatch');m=strict(raw)
    require(m['schema']=='A7_TRANSFORM_CORPUS_V1' and m['protocol']=='seed_group_in_domain' and m['families']==list(FAMILIES) and set(m['splits'])=={'train','validation'},'corpus contract')
    require(all(m.get(k) is v for k,v in {**FLAGS,'rgb_rendered':False,'png_written':False,'official_test_accessed':False,'exact_duplicates_checked':True}.items()),'corpus flags')
    cfg=m['request'];fields(cfg,'schema train_seeds validation_seeds per_family_per_seed');require(cfg['schema']=='A7_TRANSFORM_REQUEST_V1' and digest(canonical(cfg))==m['request_sha256'],'request identity')
    for k in ('train_seeds','validation_seeds'):
        s=cfg[k];require(isinstance(s,list) and s and all(type(g) is int for g in s) and len(s)==len(set(s)),'invalid seed groups')
    require(not set(cfg['train_seeds'])&set(cfg['validation_seeds']),'seed leakage');n=cfg['per_family_per_seed'];require(type(n) is int and 0<n<=10000,'invalid count')
    ids=set();inputs=set();reports={};total=0
    for split in ('train','validation'):
        info=m['splits'][split];count=len(cfg[split+'_seeds'])*n;require(info['path']==split+'.jsonl' and info['per_family']==count and info['count']==count*len(FAMILIES)<=20000,'split metadata')
        raw=read(root/info['path']);require(digest(raw)==info['sha256'],'manifest hash mismatch');lines=raw.splitlines();require(len(lines)==info['count'],'manifest count mismatch')
        schedule=((g,f,i) for g in cfg[split+'_seeds'] for f in FAMILIES for i in range(n));stats={f:{'count':0,'passed':0,'maxAbsError':0.,'errors':Counter()} for f in FAMILIES}
        for line,(g,f,i) in zip(lines,schedule):
            row=strict(line);fields(row,'schema sample_id input target measurements provenance art_approved training_approved split');src=row['input'];target=row['target'];key=digest(canonical({'input':src,'target':target}));inp=digest(canonical(src))
            require(row['schema']=='A7_TRANSFORM_SAMPLE_V1' and row['split']==split and row['sample_id']==key and key not in ids and inp not in inputs and src['operation']==f and row['provenance']=={'source':'original_analytic_formula','seed_group':g,'index':i} and all(row[k] is v for k,v in FLAGS.items()),'row identity, schedule or duplicate mismatch')
            ids.add(key);inputs.add(inp);s=stats[f];s['count']+=1
            try:
                error=compare(solve(src),target);s['maxAbsError']=max(s['maxAbsError'],error);require(error<=EPS,'numeric mismatch');s['passed']+=1
            except (ValueError,KeyError,TypeError,OverflowError) as e:s['errors'][str(e)[:120]]+=1
        reports[split]={'manifestSha256':info['sha256'],'families':stats,'count':len(lines),'passed':sum(s['passed'] for s in stats.values())};total+=len(lines)
    require(total==m['count'],'corpus total mismatch')
    return {'schema':'A7_TRANSFORM_VERIFICATION_V1','datasetRevisionExpected':REVISION,'engineSha256':digest(Path(__file__).read_bytes()),'corpusSha256':expected,'tolerance':EPS,'splits':reports,'count':total,'passed':sum(r['passed'] for r in reports.values()),'targetUsedForSolve':False,'trainingPerformed':False,'artApproved':False,'runtimePromotion':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--corpus',type=Path,required=True);p.add_argument('--corpus-sha',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try:
        result=verify(a.corpus,a.corpus_sha)
        with a.output.open('xb') as f:f.write(canonical(result)+b'\n')
    except (ValueError,OSError,KeyError,TypeError,OverflowError) as e:p.exit(2,f'transform verification rejected: {e}\n')
    if result['passed']!=result['count']:p.exit(3,'transform mismatch; report preserved\n')


if __name__=='__main__':main()
