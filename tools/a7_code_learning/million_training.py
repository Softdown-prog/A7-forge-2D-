"""Expand a pinned A7 trainer to ~2M parameters and optionally continue its campaign."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import shutil
import time

import numpy as np

from ..a7_execution_environment.workspace import require
from . import campaign, instruction_data
from .forge_lm_inference import InferenceLimits, load_model, read_checkpoint
from .forge_lm_training import LanguageTrainer, SequenceIndex, positive
from .forge_training import load_batches
from .instruction_training import InstructionIndex, InstructionTrainer
from .model_growth import _compare
from .validation_control import ValidationControl
from .transformer import TransformerConfig

LIMITS = InferenceLimits(max_parameters=2_200_000, max_checkpoint_mib=256,
                         max_work_elements=16_777_216)


def target_config(old, batch_size):
    require(128 % old.width == 0 and old.layers <= 5 and old.hidden <= 1280,
            "2M profile requires width dividing 128, at most 5 layers and hidden <=1280")
    cfg = replace(old,width=128,layers=5,hidden=1280,max_parameters=LIMITS.max_parameters,
                  max_work_elements=LIMITS.max_work_elements,
                  max_score_elements=min(old.max_score_elements,LIMITS.max_score_elements))
    cfg.check_batch(batch_size,cfg.context)
    return cfg


def _replicate(name, value, ratio, moment):
    """Interleave residual channels, keeping the same head count and LayerNorm statistics."""
    if ratio == 1:
        return value
    axes = []
    scale = 1.
    if name.startswith("embedding."):
        axes = [1]
    elif name == "head.bias" or name.endswith(".ff.up.bias"):
        pass
    elif name == "head.weight" or name.endswith(".ff.up.weight"):
        axes = [0]
        scale = 1/ratio
    elif name.endswith(".ff.down.weight"):
        axes = [1]
    elif ".attention." in name:
        if name.endswith(".weight"):
            axes = [0,1]
            scale = 1/ratio
        else:
            axes = [0]
        # Each dot product repeats r times, and sqrt(head_dim) grows by sqrt(r).
        if ".attention.q." in name or ".attention.k." in name:
            scale *= ratio**(-.25)
    elif name.endswith(".ff.down.bias") or "norm." in name:
        axes = [0]
    else:
        raise ValueError("unknown growth parameter "+name)
    for axis in axes:
        value = np.repeat(value,ratio,axis=axis)
    # Under the initial symmetry each copy receives 1/(copies * weight scale)
    # of the original gradient. Transfer Adam first and second moments accordingly.
    factor = scale if not moment else (1/(ratio**len(axes)*scale))**moment
    return value*factor


def expand(trainer):
    """Construct a separate trainer, preserving index, global step and Adam history."""
    old = trainer.model.config
    cfg = target_config(old,trainer.index.batch_size)
    require(cfg.parameter_count > old.parameter_count,"already at target size")
    opts = dict(seed=trainer.seed,lr=trainer.lr)
    if isinstance(trainer,InstructionTrainer):
        opts["initialization"] = trainer.initialization
    new = type(trainer)(trainer.index,cfg,**opts)
    ratio = cfg.width//old.width
    old_params = trainer.model.named_parameters()
    # Work one tensor at a time. Avoid converting six million floats to Python
    # objects until immutable checkpoint serialization is actually needed.
    for name,param in new.model.named_parameters().items():
        value = param.value
        if name.endswith((".attention.out.weight",".attention.out.bias",
                          ".ff.down.weight",".ff.down.bias")):
            value.fill(0.)
        if name in old_params:
            weights = _replicate(name,old_params[name].value,ratio,0)
            region = tuple(slice(n) for n in weights.shape)
            value[region] = weights
            for key,order in (("first",1),("second",2)):
                slot = trainer.optimizer._state[name][key]
                new.optimizer._state[name][key][region] = _replicate(name,slot,ratio,order)
        param._replace(param._prepare(value))
    new.optimizer._steps = trainer.optimizer.steps
    difference = _compare(trainer.model,new.model)
    x,_,lengths,*_ = trainer.index.batch(trainer.optimizer.steps)
    a = trainer.model(x,lengths=lengths,training=False).data
    b = new.model(x,lengths=lengths,training=False).data
    require(np.isfinite(b).all() and np.allclose(a,b,rtol=1e-10,atol=1e-10),
            "growth changed training batch logits")
    return new,max(difference,float(np.max(np.abs(a-b))))


def _restore(path,pin,batches):
    loaded = load_model(path,pin,limits=LIMITS)
    meta = loaded.dataset
    cfg = TransformerConfig(**loaded.architecture["config"])
    instruction = loaded.schema == instruction_data.SCHEMA
    del loaded
    target_config(cfg,meta["batch_size"])
    require(sorted(p for _,p in batches)==meta["batches"],"campaign batch pins differ")
    doc = read_checkpoint(path,pin,max_mib=LIMITS.max_checkpoint_mib)
    opts = dict(seed=doc["model_seed"],lr=doc["optimizer"]["config"]["lr"])
    del doc
    args = {k:meta[k] for k in ("context","batch_size","seed","max_doc_bytes","max_windows","max_index_mib")}
    if instruction:
        index = InstructionIndex(batches,subjects=meta["subjects"],**args)
    else:
        db,pins = load_batches(batches,exclude_families=list(meta["excluded_families"]))
        try:
            index = SequenceIndex(db,pins,languages=meta["languages"],**args)
        finally:
            db.db.close()
    try:
        if instruction:
            return InstructionTrainer.restore(index,cfg,**opts,path=path,pin=pin,
                                              max_checkpoint_mib=LIMITS.max_checkpoint_mib)
        return LanguageTrainer(index,cfg,**opts).restore(path,pin,max_checkpoint_mib=LIMITS.max_checkpoint_mib)
    except BaseException:
        index.close()
        raise


def run(path,pin,batches,output,*,steps=0,checkpoint_every=50,eval_batches=8,
        lr=None,patience=3,lr_factor=.5,min_delta=.001,weight_decay=0.):
    require(type(steps) is int and steps>=0,"nonnegative additional steps required")
    positive(checkpoint_every)
    if eval_batches is not None:
        positive(eval_batches)
    require(lr is None or (np.isfinite(lr) and lr>0),"invalid learning rate")
    require(np.isfinite(weight_decay) and weight_decay>=0,"invalid weight decay")
    def evaluate(current):
        if isinstance(current,InstructionTrainer):
            return current.evaluate("validation",max_batches_per_subject=eval_batches)
        return current.evaluate("validation",max_batches_per_language=eval_batches)
    control = ValidationControl(evaluate=evaluate,patience=patience,factor=lr_factor,min_delta=min_delta)
    output = Path(output)
    require(not output.exists() and output.parent.is_dir(),"new run directory required")
    started = time.monotonic()
    trainer = _restore(path,pin,batches)
    index = trainer.index
    try:
        old = trainer.model.config
        target = target_config(old,index.batch_size)
        growing = old.parameter_count < target.parameter_count
        initial_lr = trainer.lr
        if lr is not None:
            trainer.optimizer.set_lr(lr)
            trainer.lr = lr
        require(trainer.lr*weight_decay < 1,"invalid decay for this learning rate")
        files = int(growing)+(steps+checkpoint_every-1)//checkpoint_every
        require(files>0,"already expanded, supply additional steps")
        require(shutil.disk_usage(output.parent).free >= files*LIMITS.max_checkpoint_mib*2**20,
                "insufficient output space for planned checkpoint budget")
        output.mkdir(mode=0o700)
        diff = None
        def receipt(file,sha):
            item = dict(checkpoint=str(file),sha256=sha,source_sha256=pin,
                        step=trainer.optimizer.steps,parameters=trainer.model.config.parameter_count)
            campaign.save(file.with_suffix(".receipt.json"),item)
            print(json.dumps(item),flush=True)
        if growing:
            trainer,diff = expand(trainer)
            dest = output/"expanded.json"
            path,pin_expanded = dest,trainer.save(dest)
            receipt(dest,pin_expanded)
        else:
            pin_expanded = pin
        report = dict(source_sha256=pin,old_parameters=old.parameter_count,
                      architecture=trainer.model.architecture(),parameters=trainer.model.config.parameter_count,
                      initial_step=trainer.optimizer.steps,max_abs_logit_difference=diff,
                      additional_steps=steps,promoted=False)
        if steps:
            control.evaluate(trainer)
            control.record(path,pin_expanded,initial=True)
            report["before"] = control.history[0]["validation"]
            report.update(source_lr=initial_lr,weight_decay=weight_decay,requested_steps=steps)
            report["training"] = trainer.run(steps=steps,directory=output,
                checkpoint_every=checkpoint_every,on_checkpoint=receipt,controller=control,
                weight_decay=weight_decay)
            report["additional_steps"] = trainer.optimizer.steps-report["initial_step"]
            report["after"] = control.history[-1]["validation"]
            report["control"] = control.report()
            campaign.save(output/"best.json",control.best)
        report["seconds"] = time.monotonic()-started
        campaign.save(output/"report.json",report)
        return report
    finally:
        index.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--resume",nargs=2,required=True,metavar=("CHECKPOINT","PIN"))
    p.add_argument("--batch",nargs=2,action="append",required=True,metavar=("DIR","PIN"))
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--steps",type=int,default=0)
    p.add_argument("--checkpoint-every",type=int,default=50)
    validation = p.add_mutually_exclusive_group()
    validation.add_argument("--eval-batches",type=int,default=8)
    validation.add_argument("--full-validation",action="store_true")
    p.add_argument("--lr",type=float)
    p.add_argument("--lr-factor",type=float,default=.5)
    p.add_argument("--patience",type=int,default=3)
    p.add_argument("--min-delta",type=float,default=.001)
    p.add_argument("--weight-decay",type=float,default=0.)
    a = p.parse_args()
    print(json.dumps(run(*a.resume,a.batch,a.output,steps=a.steps,checkpoint_every=a.checkpoint_every,
                         eval_batches=None if a.full_validation else a.eval_batches,
                         lr=a.lr,patience=a.patience,lr_factor=a.lr_factor,min_delta=a.min_delta,
                         weight_decay=a.weight_decay),allow_nan=False))


if __name__=="__main__":
    main()
