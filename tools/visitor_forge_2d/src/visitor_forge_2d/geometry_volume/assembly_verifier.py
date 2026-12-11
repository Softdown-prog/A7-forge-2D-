"""Verify pinned Lote 005 semantic assemblies with independent Forge core."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile
from . import semantic_assembly as g
from .orthographic_geometry import EPS
from .orthographic_verifier import canonical, digest, strict, delta

REVISION='871aabbfd801f67ed718557fe8766ab69149d2fe'
ZIP_SHA='9e79186518817e395640b5f487aae9fd8f829016ec3ef067f0f137a0f080421f'
CORPUS_SHA='eaa46846b769ec0350b2e9bcda4b8b13120c0820c513b392cb3c966b69816ce3'
SEEDS={'train':[5001,5002,5003,5004],'validation':[9501]}
FLAGS={'art_approved':False,'training_approved':False}
require=g.require


def evaluate(rows):
    stats={f:{'count':0,'passed':0,'failed':0,'max_abs_error':0.,'failures':[]} for f in g.FAMILIES}
    for row in rows:
        s=stats[row['input']['family']];s['count']+=1
        try:
            actual,metrics=g.solve(row['input']);error=max(delta(actual,row['target']),delta(metrics,row['measurements']));s['max_abs_error']=max(error,s['max_abs_error']);require(error<=EPS,'numeric mismatch');s['passed']+=1
        except (ValueError,TypeError,KeyError,ArithmeticError) as e:s['failed']+=1;s['failures'].append({'id':row['sample_id'],'reason':str(e)[:160]})
    return {'count':len(rows),'passed':sum(s['passed'] for s in stats.values()),'failed':sum(s['failed'] for s in stats.values()),'families':stats}


def verify(archive,*,audit_train=False):
    path=Path(archive);require(path.is_file() and not path.is_symlink() and path.stat().st_size<=3_000_000,'invalid archive');raw=path.read_bytes();require(digest(raw)==ZIP_SHA,'official ZIP SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate ZIP entry');require(z.read('generator-revision.txt').decode().strip()==REVISION,'revision mismatch')
        root='assemblies/corpus/';meta=z.read(root+'corpus.json');require(digest(meta)==CORPUS_SHA,'corpus hash mismatch');m=strict(meta)
        req={'schema':'A7_ASSEMBLY_REQUEST_V1','train_seeds':SEEDS['train'],'validation_seeds':SEEDS['validation'],'per_family_per_seed':20}
        require(m['schema']=='A7_ASSEMBLY_CORPUS_V1' and m['request']==req and m['request_sha256']==digest(canonical(req)) and m['families']==list(g.FAMILIES) and m['protocol']=='seed_group_in_domain' and m['count']==1000 and set(m['splits'])==set(SEEDS),'corpus contract')
        require(all(m.get(k) is v for k,v in {**FLAGS,'exact_duplicates_checked':True,'official_test_accessed':False,'png_written':False,'rgb_rendered':False}.items()),'corpus flags')
        receipt=strict(z.read('assemblies/receipt.json'));require(receipt['status']=='completed' and receipt['task']=='assemblies','receipt status');assets={a['path']:a for a in receipt['assets']};require(set(assets)=={'corpus/corpus.json','corpus/train.jsonl','corpus/validation.jsonl'},'receipt assets')
        ids=set();inputs=set();data={}
        for name in assets:
            b=z.read('assemblies/'+name);require(assets[name]['sha256']==digest(b) and assets[name]['bytes']==len(b),'receipt hash or size mismatch')
        for split,seeds in SEEDS.items():
            info=m['splits'][split];schedule=[(s,f,i) for s in seeds for f in g.FAMILIES for i in range(20)];require(info['path']==split+'.jsonl' and info['count']==len(schedule) and info['per_family']==len(seeds)*20,'manifest metadata')
            b=z.read(root+info['path']);lines=b.splitlines();require(digest(b)==info['sha256'] and len(lines)==len(schedule),'manifest hash/count mismatch');data[split]=[]
            for line,(seed,f,i) in zip(lines,schedule):
                row=strict(line);src=row['input'];key=digest(canonical({'input':src,'target':row['target']}));finger=digest(canonical(src))
                require(set(row)=={'schema','sample_id','input','target','measurements','provenance','split',*FLAGS} and row['schema']=='A7_ASSEMBLY_SAMPLE_V1' and row['split']==split and row['sample_id']==key and src['family']==f and src['operation']=='construct_semantic_assembly' and row['provenance']=={'source':'original_analytic_formula','seed_group':seed,'index':i} and all(row[k] is v for k,v in FLAGS.items()),'row contract')
                require(key not in ids and finger not in inputs,'duplicate sample or input');ids.add(key);inputs.add(finger)
                if split=='validation' or audit_train:data[split].append(row)
    report={'schema':'A7_ASSEMBLY_VERIFICATION_V1','dataset_revision':REVISION,'zip_sha256':ZIP_SHA,'corpus_sha256':CORPUS_SHA,'split_sha256':{k:v['sha256'] for k,v in m['splits'].items()},'core_sha256':digest(Path(g.__file__).read_bytes()),'verifier_sha256':digest(Path(__file__).read_bytes()),'unique_inputs':len(inputs),'unique_samples':len(ids),'validation':evaluate(data['validation']),**FLAGS}
    if audit_train:report['train_audit']=evaluate(data['train'])
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifact',required=True);p.add_argument('--report',required=True,type=Path);p.add_argument('--audit-train',action='store_true');a=p.parse_args()
    try:
        report=verify(a.artifact,audit_train=a.audit_train)
        with a.report.open('xb') as f:f.write(canonical(report)+b'\n')
        return int(bool(report['validation']['failed'] or report.get('train_audit',{}).get('failed',0)))
    except (ValueError,OSError,KeyError,TypeError,ArithmeticError,zipfile.BadZipFile) as e:p.exit(2,f'assembly corpus rejected: {e}\n')


if __name__=='__main__':raise SystemExit(main())
