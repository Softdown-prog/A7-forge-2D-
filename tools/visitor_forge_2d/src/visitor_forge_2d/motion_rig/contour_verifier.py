"""Verify a pinned-content Lote 007 corpus directory; no fitting or raster I/O."""
import argparse
import hashlib
from pathlib import Path
from . import anatomical_contours as g
from .articulation_verifier import canonical, digest, strict, delta

REVISION='d06853d2e60dbdc9ddc092e5657f56a3ede1bfaa'
SEEDS={'train':[7001,7002,7003,7004],'validation':[9701]}
FLAGS={'art_approved':False,'training_approved':False}
require=g.require


def stats():
    return {f:{'count':0,'passed':0,'failed':0,'max_abs_error':0.,'closed_parts':0,'contacts':0,'failures':[]} for f in g.FAMILIES}


def evaluate_row(row,s):
    s['count']+=1
    try:
        target,metrics=g.solve(row['input'])
        error=max(delta(target,row['target']),delta(metrics,row['measurements']))
        s['max_abs_error']=max(error,s['max_abs_error']);require(error<=g.EPS,'numeric mismatch')
        s['passed']+=1;s['closed_parts']+=metrics['closed_parts'];s['contacts']+=metrics['contacts']
    except (ValueError,TypeError,KeyError,ArithmeticError) as e:
        s['failed']+=1;s['failures'].append({'id':row['sample_id'],'reason':str(e)[:160]})


def safe(root,name,limit):
    p=root/name
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root) and p.stat().st_size<=limit,'invalid corpus file')
    return p


def verify(root,expected,*,audit_train=False):
    root=Path(root).resolve(strict=True)
    raw=safe(root,'corpus.json',65536).read_bytes();require(len(raw)<=65536 and digest(raw)==expected,'corpus hash mismatch');m=strict(raw)
    req={'schema':'A7_ANATOMICAL_CONTOUR_REQUEST_V1','train_seeds':SEEDS['train'],'validation_seeds':SEEDS['validation'],'per_family_per_seed':20}
    require(m['schema']=='A7_ANATOMICAL_CONTOUR_CORPUS_V1' and m['request']==req and m['request_sha256']==digest(canonical(req)) and m['families']==list(g.FAMILIES) and m['protocol']=='seed_group_in_domain' and m['count']==1000 and set(m['splits'])==set(SEEDS),'invalid corpus contract')
    require(all(m.get(k) is v for k,v in {**FLAGS,'rgb_rendered':False,'png_written':False,'official_test_accessed':False,'exact_duplicates_checked':True}.items()),'invalid corpus flags')
    ids=set();inputs=set();results={}
    for split,seeds in SEEDS.items():
        info=m['splits'][split];schedule=[(seed,f,i) for seed in seeds for f in g.FAMILIES for i in range(20)]
        require(info['path']==split+'.jsonl' and info['count']==len(schedule) and info['per_family']==len(seeds)*20,'manifest metadata')
        h=hashlib.sha256();s=stats();size=0
        with safe(root,info['path'],256*1024**2).open('rb') as stream:
            for seed,f,i in schedule:
                line=stream.readline(512*1024+1);size+=len(line)
                require(line.endswith(b'\n') and len(line)<=512*1024 and size<=256*1024**2,'missing or oversized row');h.update(line)
                row=strict(line);src=row['input'];key=digest(canonical({'input':src,'target':row['target']}));finger=digest(canonical(src))
                require(set(row)=={'schema','sample_id','input','target','measurements','provenance','split',*FLAGS} and row['schema']=='A7_ANATOMICAL_CONTOUR_SAMPLE_V1' and row['split']==split and row['sample_id']==key and src['family']==f and src['operation']=='construct_articulated_contours' and row['provenance']=={'source':'original_analytic_formula','seed_group':seed,'index':i} and all(row[k] is v for k,v in FLAGS.items()),'row contract')
                require(key not in ids and finger not in inputs,'duplicate sample or input');ids.add(key);inputs.add(finger)
                if split=='validation' or audit_train:evaluate_row(row,s[f])
            require(not stream.read(1) and h.hexdigest()==info['sha256'],'manifest hash/count mismatch')
        if split=='validation' or audit_train:results[split]={'count':len(schedule),'passed':sum(v['passed'] for v in s.values()),'failed':sum(v['failed'] for v in s.values()),'families':s}
    return {'schema':'A7_CONTOUR_VERIFICATION_V1','dataset_revision_expected':REVISION,'official_artifact_verified':False,'corpus_sha256':expected,'split_sha256':{k:v['sha256'] for k,v in m['splits'].items()},'core_sha256':digest(Path(g.__file__).read_bytes()),'verifier_sha256':digest(Path(__file__).read_bytes()),'rig_sha256':digest(Path(g.rig.__file__).read_bytes()),'unique_inputs':len(inputs),'unique_samples':len(ids),'train_integrity_count':800,'validation':results['validation'],**({'train_audit':results['train']} if audit_train else {}),**FLAGS}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--corpus',type=Path,required=True);p.add_argument('--corpus-sha',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--audit-train',action='store_true');a=p.parse_args()
    try:
        result=verify(a.corpus,a.corpus_sha,audit_train=a.audit_train)
        with a.report.open('xb') as f:f.write(canonical(result)+b'\n')
        return int(bool(result['validation']['failed'] or result.get('train_audit',{}).get('failed',0)))
    except (ValueError,OSError,KeyError,TypeError,ArithmeticError) as e:p.exit(2,f'contour corpus rejected: {e}\n')


if __name__=='__main__':raise SystemExit(main())
