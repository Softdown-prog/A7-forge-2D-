"""Read-only preflight on real pinned inputs, before the first production update."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import tempfile

import numpy as np

from . import curriculum, instruction_data as data
from .forge_lm_inference import InferenceLimits
from .forge_lm_training import SequenceIndex, LanguageTrainer, positive
from .forge_training import load_batches
from .instruction_training import InstructionIndex, InstructionTrainer
from .languages import PROFILES
from .transformer import TransformerConfig

SCHEMA = "A7_TRAINING_READINESS_V1"


def runtime():
    flags=None
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("flags"):
                flags=line.partition(":")[2].split()
                break
    except OSError:
        pass
    return dict(python=platform.python_version(),numpy=np.__version__,
                architecture=platform.machine(),avx_visible=None if flags is None else "avx" in flags,
                openblas_threads=os.environ.get("OPENBLAS_NUM_THREADS"),
                omp_threads=os.environ.get("OMP_NUM_THREADS"))


def check(*,stage,batches,config,batch_size,seed,lr,output,languages=None,subjects=None,
          exclude_families=(),initialize_from=None,resume=None,from_scratch=False,
          max_doc_bytes=None,max_index_mib=512,max_windows=10_000_000,
          max_checkpoint_mib=128,min_free_mib=256):
    report=dict(schema=SCHEMA,stage=stage,runtime=runtime(),checks=[],blockers=[],
                production_training_started=False,promoted=False)
    def record(name,fn):
        try:
            value=fn()
        except (ValueError,TypeError,RuntimeError,OSError,KeyError,OverflowError,sqlite3.Error) as exc:
            report["blockers"].append(dict(check=name,error=f"{type(exc).__name__}: {exc}"))
            return False
        report["checks"].append(dict(check=name,result=value))
        return True
    def storage():
        positive(min_free_mib)
        target=Path(output)
        if target.exists() or not target.parent.is_dir() or not os.access(target.parent,os.W_OK|os.X_OK):
            raise ValueError("output must be new; parent must exist and be writable")
        paths=(target.parent,Path(tempfile.gettempdir()))
        free=[shutil.disk_usage(p).free//2**20 for p in paths]
        if min(free)<min_free_mib:
            raise ValueError(f"free disk below {min_free_mib} MiB: {free}")
        return dict(output_parent_free_mib=free[0],temporary_free_mib=free[1],
                    min_free_mib=min_free_mib)
    record("storage",storage)
    def settings():
        if stage not in ("forge","instruction"):
            raise ValueError("unknown stage")
        if type(seed) is not int or seed<0 or type(lr) not in (int,float) or not math.isfinite(lr) or lr<=0:
            raise ValueError("invalid seed or learning rate")
        for v in (max_index_mib,max_windows,max_checkpoint_mib):
            positive(v)
        config.check_batch(batch_size,config.context)
        return dict(parameters=config.parameter_count,context_bytes=config.context,
                    model_and_adam_arrays_mib=config.parameter_count*8*3/2**20,
                    batch_size=batch_size)
    good_config=record("configuration",settings)
    def mode():
        count=sum((bool(initialize_from),bool(resume),bool(from_scratch)))
        if stage=="instruction" and count!=1:
            raise ValueError("instruction requires exactly one of initialize_from, resume, from_scratch")
        if stage=="forge" and (initialize_from or from_scratch):
            raise ValueError("Forge pretraining starts normally or resumes its own checkpoint")
        return "resume" if resume else "transfer" if initialize_from else "scratch"
    good_mode=record("initialization_mode",mode)
    if not batches:
        report["blockers"].append(dict(check="dataset",error="no pinned local dataset batches supplied"))
    elif good_config:
        index=None
        def data_check():
            nonlocal index
            opts=dict(context=config.context,batch_size=batch_size,seed=seed,
                      max_index_mib=max_index_mib,max_windows=max_windows)
            if max_doc_bytes is not None:
                opts["max_doc_bytes"]=max_doc_bytes
            if stage=="forge":
                db,pins=load_batches(batches,exclude_families=exclude_families)
                try:
                    index=SequenceIndex(db,pins,languages=sorted(PROFILES) if languages is None else languages,**opts)
                finally:
                    db.db.close()
            else:
                index=InstructionIndex(batches,subjects=subjects,**opts)
            result=index.metadata()
            if stage=="instruction":
                result["context_coverage"]=index.context_report()
            return result
        try:
            if record("verified_data_and_index",data_check) and good_mode:
                def first_batch():
                    if stage=="forge":
                        trainer=LanguageTrainer(index,config,seed=seed,lr=lr)
                        if resume:
                            trainer=trainer.restore(*resume,max_checkpoint_mib=max_checkpoint_mib)
                        x,y,lengths=index.batch(trainer.optimizer.steps)
                        loss=trainer.model.loss(x,y,lengths=lengths,training=False)
                    else:
                        opts=dict(seed=seed,lr=lr)
                        if resume:
                            trainer=InstructionTrainer.restore(index,config,**opts,path=resume[0],pin=resume[1],
                                                               max_checkpoint_mib=max_checkpoint_mib)
                        elif initialize_from:
                            trainer=InstructionTrainer.from_pretrained(index,config,**opts,
                                path=initialize_from[0],pin=initialize_from[1],
                                limits=InferenceLimits(max_checkpoint_mib,config.max_parameters,
                                                       config.max_score_elements,config.max_work_elements))
                        else:
                            trainer=InstructionTrainer(index,config,**opts)
                        loss=data.response_loss(trainer.model,*index.batch(trainer.optimizer.steps),training=False)
                    value=float(loss.data)
                    if not math.isfinite(value) or value<0:
                        raise ValueError("invalid forward loss")
                    return dict(loss=value,optimizer_step=trainer.optimizer.steps,updates_performed=0)
                record("checkpoint_and_forward",first_batch)
        finally:
            if index is not None:
                index.close()
    report["status"]="blocked" if report["blockers"] else "ready_for_bounded_pilot"
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage",choices=("forge","instruction"),required=True)
    p.add_argument("--batch",nargs=2,action="append",default=[],metavar=("DIR","PIN"))
    p.add_argument("--output",required=True,type=Path,help="intended new training directory; not created")
    p.add_argument("--languages",nargs="+",choices=sorted(PROFILES))
    p.add_argument("--subjects",nargs="+",choices=sorted(curriculum.supported_subjects()))
    p.add_argument("--exclude-family",action="append",default=[])
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--initialize-from",nargs=2,metavar=("PATH","PIN"))
    modes.add_argument("--resume",nargs=2,metavar=("PATH","PIN"))
    modes.add_argument("--from-scratch",action="store_true")
    for name,default in (("context",64),("width",32),("heads",4),("hidden",64),("layers",2),
                         ("batch-size",2),("seed",42),("max-index-mib",512),
                         ("max-windows",10_000_000),("max-checkpoint-mib",128),("min-free-mib",256),
                         ("max-parameters",2_000_000),("max-score-elements",1_048_576),
                         ("max-work-elements",8_388_608)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--max-doc-bytes",type=int)
    p.add_argument("--lr",type=float,default=.001)
    a=p.parse_args()
    if (a.stage=="forge" and a.subjects) or (a.stage=="instruction" and (a.languages or a.exclude_family)):
        p.error("language/exclusion flags are Forge-only; subjects are instruction-only")
    try:
        cfg=TransformerConfig(context=a.context,width=a.width,heads=a.heads,hidden=a.hidden,layers=a.layers,
                              max_parameters=a.max_parameters,max_score_elements=a.max_score_elements,
                              max_work_elements=a.max_work_elements)
    except ValueError as exc:
        print(json.dumps(dict(schema=SCHEMA,status="blocked",blockers=[dict(check="configuration",error=str(exc))],
                              production_training_started=False,promoted=False)))
        raise SystemExit(2)
    report=check(stage=a.stage,batches=a.batch,config=cfg,batch_size=a.batch_size,
                 seed=a.seed,lr=a.lr,output=a.output,languages=a.languages,subjects=a.subjects,
                 exclude_families=a.exclude_family,initialize_from=a.initialize_from,resume=a.resume,
                 from_scratch=a.from_scratch,max_doc_bytes=a.max_doc_bytes,max_index_mib=a.max_index_mib,
                 max_windows=a.max_windows,max_checkpoint_mib=a.max_checkpoint_mib,min_free_mib=a.min_free_mib)
    print(json.dumps(report,allow_nan=False))
    if report["status"]=="blocked":
        raise SystemExit(2)


if __name__=="__main__":
    main()
