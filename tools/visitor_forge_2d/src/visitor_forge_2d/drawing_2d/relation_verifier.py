"""Pinned Lote 003 verifier, independent of the Dataset generator."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import zipfile
from .core import region_geometry as g

REVISION='735dea194a48774d7755d979b77a4f90652f207c'
ZIP_SHA='022d4e5fef593124b25a561c6551f89ee00c4ebbd1cfa7ba7d90efe9076e2108'
CORPUS_SHA='848bd2e82ca3862d7b4a50a2cf7273389a36f1861ae78c9314b8c6180dc58ada'
FAMILIES=('segment_cross','segment_parallel','segment_overlap','circle_cross','circle_tangent','circle_disjoint',*g.BOOL)
SEEDS={'train':[3001,3002,3003,3004],'validation':[9301]}
FLAGS={'art_approved':False,'training_approved':False}
EPS=1e-9
require=g.require


def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x): return hashlib.sha256(x).hexdigest()


def strict(raw):
    def pairs(items):
        d={}
        for k,v in items:
            require(k not in d,'duplicate JSON key');d[k]=v
        return d
    def bad(x): raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)


def delta(a,b,approx=False):
    if isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys():
        return max((delta(a[k],b[k],approx) for k in a),default=0.)
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        return max((delta(x,y,approx) for x,y in zip(a,b)),default=0.)
    if approx and type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b): return abs(a-b)
    require(type(a) is type(b) and a==b,'exact target mismatch');return 0.


def checks(src,out,target,measured,family):
    op=src['operation'];error=delta(out,target,op=='circle_boundary_relation')
    require(error<=EPS,'numeric mismatch')
    if op in g.BOOL:
        a,b=src['a_rect_grid'],src['b_rect_grid'];aa,bb,i=g.area(a),g.area(b),g.overlap(a,b)
        wanted={'union':aa+bb-i,'intersection':i,'difference':aa-i,'xor':aa+bb-2*i}[op]
        cells=out['cells_grid']
        require(sum(map(g.area,cells))==wanted and all(g.overlap(c,d)==0 for j,c in enumerate(cells) for d in cells[j+1:]),'area or partition invariant')
        require(measured['area_grid_squared']==wanted and measured['operand_overlap_grid_squared']==i,'area measurements mismatch')
    elif op=='circle_boundary_relation':
        require(out['kind']=={'circle_cross':'cross','circle_tangent':'tangent','circle_disjoint':'disjoint'}[family],'circle classification')
        for x,y in out['points_grid']:
            for key in ('a_circle_grid','b_circle_grid'):
                (u,v),r=g.circle(src[key]);require(math.isclose((x-u)**2+(y-v)**2,r*r,rel_tol=EPS,abs_tol=EPS),'point not on circle')
        require(measured=={'scenario':family,'intersection_count':len(out['points_grid'])},'circle measurements mismatch')
    else:
        from fractions import Fraction as Q
        require(out['kind']=={'segment_cross':'point','segment_parallel':'parallel_disjoint','segment_overlap':'overlap'}[family],'segment classification')
        for p in out['points_rational']:
            x=[Q(*v) for v in p]
            for key in ('a_segment_grid','b_segment_grid'):
                a,b=src[key];require(g.cross(g.sub(x,a),g.sub(b,a))==0 and all(min(u,v)<=z<=max(u,v) for z,u,v in zip(x,a,b)),'point not on segment')
        require(measured=={'scenario':family,'intersection_count':len(out['points_rational'])},'segment measurements mismatch')
    return error


def evaluate(rows):
    stats={f:{'count':0,'passed':0,'failed':0,'max_abs_error':0.,'failures':[]} for f in FAMILIES}
    for f,row in rows:
        s=stats[f];s['count']+=1
        try:
            error=checks(row['input'],g.solve(row['input']),row['target'],row['measurements'],f)
            s['max_abs_error']=max(s['max_abs_error'],error);s['passed']+=1
        except (ValueError,TypeError,KeyError,ArithmeticError) as e:
            s['failed']+=1;s['failures'].append({'sample_id':row['sample_id'],'reason':str(e)[:160]})
    return {'count':len(rows),'passed':sum(s['passed'] for s in stats.values()),'failed':sum(s['failed'] for s in stats.values()),'families':stats}


def verify(archive,*,audit_train=False):
    path=Path(archive);require(path.is_file() and not path.is_symlink() and path.stat().st_size<=2_000_000,'invalid ZIP')
    raw=path.read_bytes();require(digest(raw)==ZIP_SHA,'official ZIP SHA-256 mismatch')
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate ZIP entry')
        require(z.read('generator-revision.txt').decode().strip()==REVISION,'revision mismatch')
        root='relations/corpus/';meta=z.read(root+'corpus.json');require(digest(meta)==CORPUS_SHA,'corpus hash mismatch');m=strict(meta)
        req={'schema':'A7_RELATION_REQUEST_V1','train_seeds':SEEDS['train'],'validation_seeds':SEEDS['validation'],'per_family_per_seed':20}
        require(m['schema']=='A7_RELATION_CORPUS_V1' and m['request']==req and m['request_sha256']==digest(canonical(req)) and m['families']==list(FAMILIES) and m['protocol']=='seed_group_in_domain' and m['count']==1000 and set(m['splits'])==set(SEEDS),'corpus contract')
        require(all(m.get(k) is v for k,v in {**FLAGS,'exact_duplicates_checked':True,'official_test_accessed':False,'png_written':False,'rgb_rendered':False}.items()),'corpus flags')
        receipt=strict(z.read('relations/receipt.json'));require(receipt['status']=='completed' and receipt['task']=='relations','receipt status')
        assets={a['path']:a for a in receipt['assets']};require(set(assets)=={'corpus/corpus.json','corpus/train.jsonl','corpus/validation.jsonl'},'receipt assets')
        ids=set();inputs=set();data={}
        for name in assets:
            b=z.read('relations/'+name);require(assets[name]['sha256']==digest(b) and assets[name]['bytes']==len(b),'receipt hash or size mismatch')
        for split,seeds in SEEDS.items():
            info=m['splits'][split];schedule=[(s,f,i) for s in seeds for f in FAMILIES for i in range(20)]
            require(info['path']==split+'.jsonl' and info['count']==len(schedule) and info['per_family']==len(seeds)*20,'manifest metadata')
            b=z.read(root+info['path']);lines=b.splitlines();require(digest(b)==info['sha256'] and len(lines)==len(schedule),'manifest hash/count mismatch')
            data[split]=[]
            for line,(seed,f,i) in zip(lines,schedule):
                row=strict(line);src=row['input'];key=digest(canonical({'input':src,'target':row['target']}));finger=digest(canonical(src));op=f if f in g.BOOL else 'segment_relation' if f.startswith('segment') else 'circle_boundary_relation'
                require(set(row)=={'schema','sample_id','input','target','measurements','provenance','split',*FLAGS} and row['schema']=='A7_RELATION_SAMPLE_V1' and row['split']==split and row['sample_id']==key and src['operation']==op and row['provenance']=={'source':'original_analytic_formula','seed_group':seed,'index':i} and all(row[k] is v for k,v in FLAGS.items()),'row contract')
                require(key not in ids and finger not in inputs,'duplicate sample or input');ids.add(key);inputs.add(finger)
                if split=='validation' or audit_train: data[split].append((f,row))
    report={'schema':'A7_RELATION_VERIFICATION_V1','dataset_revision':REVISION,'zip_sha256':ZIP_SHA,'corpus_sha256':CORPUS_SHA,'split_sha256':{k:v['sha256'] for k,v in m['splits'].items()},'core_sha256':digest(Path(g.__file__).read_bytes()),'verifier_sha256':digest(Path(__file__).read_bytes()),'unique_inputs':len(inputs),'unique_samples':len(ids),'train_integrity_count':800,'circle_tolerance':EPS,'validation':evaluate(data['validation']),**FLAGS}
    if audit_train: report['train_audit']=evaluate(data['train'])
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifact',required=True);p.add_argument('--report',required=True,type=Path);p.add_argument('--audit-train',action='store_true');a=p.parse_args()
    try:
        report=verify(a.artifact,audit_train=a.audit_train)
        with a.report.open('xb') as f:f.write(canonical(report)+b'\n')
        return int(bool(report['validation']['failed'] or report.get('train_audit',{}).get('failed',0)))
    except (ValueError,OSError,KeyError,TypeError,ArithmeticError,zipfile.BadZipFile) as e:p.exit(2,f'relation corpus rejected: {e}\n')


if __name__=='__main__':raise SystemExit(main())
