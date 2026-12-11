"""Verify official Lote 006 without loading the upstream generator."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile
from . import planar_articulation as g

REVISION='aba3bab391db6485631e8fd8e7480623027daa4f'
ZIP_SHA='d468c071a0cf5aae5c2e10295fd095c14b484d4e2efcc4706c8fb2fbb3958464'
CORPUS_SHA='13ba1088e69dce28242573b363dc3853c15eef60b5a1cfba1b8e038a77263c42'
SEEDS={'train':[6001,6002,6003,6004],'validation':[9601]}
FLAGS={'art_approved':False,'training_approved':False}
require=g.require


def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x): return hashlib.sha256(x).hexdigest()


def strict(raw):
    def pairs(items):
        d={}
        for k,v in items:require(k not in d,'duplicate JSON key');d[k]=v
        return d
    def bad(x):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)


def delta(a,b):
    if isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys():return max((delta(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):return max((delta(x,y) for x,y in zip(a,b)),default=0.)
    if type(a) is float and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b):return abs(a-b)
    require(type(a) is type(b) and a==b,'target structure or value mismatch');return 0.


def evaluate(rows):
    stats={f:{'count':0,'passed':0,'failed':0,'max_abs_error':0.,'max_length_error':0.,'failures':[]} for f in g.FAMILIES}
    for row in rows:
        s=stats[row['input']['family']];s['count']+=1
        try:
            actual,metrics=g.solve(row['input']);error=max(delta(actual,row['target']),delta(metrics,row['measurements']))
            s['max_abs_error']=max(s['max_abs_error'],error);s['max_length_error']=max(s['max_length_error'],metrics['max_length_error']);require(error<=g.EPS,'numeric mismatch');s['passed']+=1
        except (ValueError,TypeError,KeyError,ArithmeticError) as e:s['failed']+=1;s['failures'].append({'id':row['sample_id'],'reason':str(e)[:160]})
    return {'count':len(rows),'passed':sum(s['passed'] for s in stats.values()),'failed':sum(s['failed'] for s in stats.values()),'families':stats}


def verify(archive,*,audit_train=False):
    path=Path(archive);require(path.is_file() and not path.is_symlink() and path.stat().st_size<=2_000_000,'invalid ZIP');raw=path.read_bytes();require(digest(raw)==ZIP_SHA,'official ZIP SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate ZIP entry');require(z.read('generator-revision.txt').decode().strip()==REVISION,'revision mismatch')
        root='articulation/corpus/';meta=z.read(root+'corpus.json');require(digest(meta)==CORPUS_SHA,'corpus hash mismatch');m=strict(meta)
        req={'schema':'A7_ARTICULATION_REQUEST_V1','train_seeds':SEEDS['train'],'validation_seeds':SEEDS['validation'],'per_family_per_seed':20}
        require(m['schema']=='A7_ARTICULATION_CORPUS_V1' and m['request']==req and m['request_sha256']==digest(canonical(req)) and m['families']==list(g.FAMILIES) and m['protocol']=='seed_group_in_domain' and m['count']==1000 and set(m['splits'])==set(SEEDS),'corpus contract')
        require(all(m.get(k) is v for k,v in {**FLAGS,'exact_duplicates_checked':True,'official_test_accessed':False,'png_written':False,'rgb_rendered':False}.items()),'corpus flags')
        receipt=strict(z.read('articulation/receipt.json'));require(receipt['status']=='completed' and receipt['task']=='articulation','receipt status');assets={a['path']:a for a in receipt['assets']};require(set(assets)=={'corpus/corpus.json','corpus/train.jsonl','corpus/validation.jsonl'},'receipt assets')
        ids=set();inputs=set();data={}
        for name in assets:
            b=z.read('articulation/'+name);require(assets[name]['sha256']==digest(b) and assets[name]['bytes']==len(b),'receipt hash or size mismatch')
        for split,seeds in SEEDS.items():
            info=m['splits'][split];schedule=[(s,f,i) for s in seeds for f in g.FAMILIES for i in range(20)];require(info['path']==split+'.jsonl' and info['count']==len(schedule) and info['per_family']==len(seeds)*20,'manifest metadata')
            b=z.read(root+info['path']);lines=b.splitlines();require(digest(b)==info['sha256'] and len(lines)==len(schedule),'manifest hash/count mismatch');data[split]=[]
            for line,(seed,f,i) in zip(lines,schedule):
                row=strict(line);src=row['input'];key=digest(canonical({'input':src,'target':row['target']}));finger=digest(canonical(src))
                require(set(row)=={'schema','sample_id','input','target','measurements','provenance','split',*FLAGS} and row['schema']=='A7_ARTICULATION_SAMPLE_V1' and row['split']==split and row['sample_id']==key and src['family']==f and src['operation']=='pose_planar_skeleton' and row['provenance']=={'source':'original_analytic_formula','seed_group':seed,'index':i} and all(row[k] is v for k,v in FLAGS.items()),'row contract')
                require(key not in ids and finger not in inputs,'duplicate sample or input');ids.add(key);inputs.add(finger)
                if split=='validation' or audit_train:data[split].append(row)
    report={'schema':'A7_ARTICULATION_VERIFICATION_V1','dataset_revision':REVISION,'zip_sha256':ZIP_SHA,'corpus_sha256':CORPUS_SHA,'split_sha256':{k:v['sha256'] for k,v in m['splits'].items()},'core_sha256':digest(Path(g.__file__).read_bytes()),'verifier_sha256':digest(Path(__file__).read_bytes()),'unique_inputs':len(inputs),'unique_samples':len(ids),'validation':evaluate(data['validation']),**FLAGS}
    if audit_train:report['train_audit']=evaluate(data['train'])
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifact',required=True);p.add_argument('--report',required=True,type=Path);p.add_argument('--audit-train',action='store_true');a=p.parse_args()
    try:
        report=verify(a.artifact,audit_train=a.audit_train)
        with a.report.open('xb') as f:f.write(canonical(report)+b'\n')
        return int(bool(report['validation']['failed'] or report.get('train_audit',{}).get('failed',0)))
    except (ValueError,OSError,KeyError,TypeError,ArithmeticError,zipfile.BadZipFile) as e:p.exit(2,f'articulation corpus rejected: {e}\n')


if __name__=='__main__':raise SystemExit(main())
