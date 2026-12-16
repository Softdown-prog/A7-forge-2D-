"""Bounded synthetic learning assay; no production data, checkpoints or promotion."""
import argparse
import json
import math
import time

import numpy as np

from . import tokenizer, instruction_data as data
from .learning_health import GradientHealth
from .tensor_optimizers import Adam
from .transformer import TransformerConfig, CausalLanguageModel

SCHEMA = "A7_LEARNING_PROBE_V1"


def examples(digits):
    # Nuisance digit changes independently of the class; unseen digits in dev/test.
    # Correct answer depends on first character, not digit or last character.
    items=[]
    for d in digits:
        for key,answer in (("P","A"),("Q","B")):
            ids=tokenizer.encode(key+str(d)+":"+answer)
            items.append((ids[:-1],ids[1:],[False,False,False,True,True]))
    return data.padded_instruction_batch(items,context=8,max_examples=12)


def metrics(model,batch):
    x,y,lengths,mask=batch
    loss=float(data.response_loss(model,x,y,lengths,mask,training=False).data)
    # Autoregressive greedy generation of the two supervised tokens, without labels as input.
    prefix=x[:,:4]
    def greedy(ids):
        scores=model.next_logits(ids).copy()
        scores[:,[tokenizer.PAD,tokenizer.BOS]]=-np.inf
        return scores.argmax(axis=-1)
    first=greedy(prefix)
    second=greedy(np.column_stack((prefix,first)))
    correct=(first==y[:,3]) & (second==tokenizer.EOS)
    return dict(loss=loss,exact=int(correct.sum()),total=len(x),accuracy=float(correct.mean()))


def run(*,steps=100,rates=(.001,.003,.01),seed=42):
    if type(steps) is not int or not 1<=steps<=500:
        raise ValueError("probe steps must be 1..500")
    rates=list(rates)
    if not 1<=len(rates)<=6 or len(set(rates))!=len(rates) or any(
        type(r) not in (int,float) or not math.isfinite(r) or not 0<r<=.1 for r in rates):
        raise ValueError("invalid probe learning rates")
    cfg=TransformerConfig(context=8,width=16,heads=2,hidden=32,layers=1)
    train,dev,test=(examples(ds) for ds in (range(6),range(6,8),range(8,10)))
    candidates=[]
    winner=None
    winner_key=None
    start=time.monotonic()
    for lr in rates:
        model=CausalLanguageModel(cfg,seed=seed)
        optimizer=Adam(model.named_parameters(),lr=lr,max_grad_norm=1.)
        health=GradientHealth()
        initial=dict(train=metrics(model,train),development=metrics(model,dev))
        for _ in range(steps):
            loss=data.response_loss(model,*train)
            loss.backward()
            health.observe(optimizer.step())
        final=dict(train=metrics(model,train),development=metrics(model,dev))
        item=dict(lr=lr,initial=initial,final=final,gradient_health=health.report())
        candidates.append(item)
        key=(final["development"]["loss"],lr)
        if winner_key is None or key<winner_key:
            winner,winner_key=model,key
    return dict(schema=SCHEMA,seed=seed,numpy=np.__version__,steps_per_candidate=steps,
                parameters=cfg.parameter_count,candidates=candidates,
                selected_probe_lr=winner_key[1],selected_test=metrics(winner,test),
                seconds=time.monotonic()-start,synthetic_only=True,production_training_started=False,
                promoted=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--steps",type=int,default=100)
    p.add_argument("--lr",type=float,nargs="+",default=[.001,.003,.01])
    p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    print(json.dumps(run(steps=a.steps,rates=a.lr,seed=a.seed),allow_nan=False))


if __name__=="__main__":
    main()
