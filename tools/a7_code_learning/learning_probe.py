"""Bounded synthetic learning assay; no production data, checkpoints or promotion."""
import argparse
import json
import math
import time

import numpy as np

from . import tokenizer, instruction_data as data
from .learning_health import GradientHealth
from .forge_lm_inference import Sampling, complete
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



DOUBLE_SPLITS = {
    "train": ("a", "b", "m", "n", "x", "y", "valor", "total"),
    "development": ("z", "item", "saldo"),
    "test": ("k", "preco", "quantidade"),
}
DOUBLE_CONTEXT = 64


def _double_prompt(name, variant):
    question = (f"Python: dobre {name}.", f"Python: dobro de {name}.")[variant]
    return data.instruction_prompt(question)


def _double_batch(names):
    rows = []
    for name in names:
        for variant in range(2):
            prefix = tokenizer.encode(_double_prompt(name, variant))[:-1]
            answer = tokenizer.encode(" 2*"+name,boundaries=False)+[tokenizer.EOS]
            seq = prefix+answer
            rows.append((seq[:-1],seq[1:],[i>=len(prefix) for i in range(1,len(seq))]))
    return data.padded_instruction_batch(rows,context=DOUBLE_CONTEXT,max_examples=16)


def _double_metrics(model,names):
    batch = _double_batch(names)
    loss = float(data.response_loss(model,*batch,training=False).data)
    answers = []
    for name in names:
        for variant in range(2):
            prompt = _double_prompt(name,variant)
            result = complete(model,prompt,sampling=Sampling(temperature=0),
                              max_new_tokens=16,context_policy="stop")
            output = "".join(result.text.split())
            answers.append(dict(prompt=prompt,output=result.text,expected="2*"+name,
                                exact=output in ("2*"+name,name+"*2")))
    return dict(loss=loss,total=len(answers),exact=sum(a["exact"] for a in answers),
                answers=answers)


def run_double(*,steps=100,lr=.003,seed=42):
    """Synthetic curriculum control on one operation, with unseen variable names."""
    if type(steps) is not int or not 1<=steps<=500:
        raise ValueError("probe steps must be 1..500")
    if type(lr) not in (int,float) or not math.isfinite(lr) or not 0<lr<=.1:
        raise ValueError("invalid probe learning rate")
    cfg=TransformerConfig(context=DOUBLE_CONTEXT,width=16,heads=2,hidden=32,layers=1)
    model=CausalLanguageModel(cfg,seed=seed)
    optimizer=Adam(model.named_parameters(),lr=lr,max_grad_norm=1.)
    train=_double_batch(DOUBLE_SPLITS["train"])
    baseline={k:_double_metrics(model,ns) for k,ns in DOUBLE_SPLITS.items()}
    for _ in range(steps):
        loss=data.response_loss(model,*train)
        loss.backward()
        optimizer.step()
    return dict(schema=SCHEMA,operation="double",seed=seed,lr=lr,
                steps=optimizer.steps,context=DOUBLE_CONTEXT,parameters=cfg.parameter_count,
                baseline=baseline,final={k:_double_metrics(model,ns)
                                         for k,ns in DOUBLE_SPLITS.items()},
                synthetic_only=True,production_training_started=False,promoted=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--steps",type=int,default=100)
    p.add_argument("--operation",choices=("classification","double"),default="classification")
    p.add_argument("--lr",type=float,nargs="+")
    p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    if a.operation=="double":
        if a.lr is not None and len(a.lr)!=1:
            p.error("the double operation requires one learning rate")
        result=run_double(steps=a.steps,lr=(a.lr or [.003])[0],seed=a.seed)
    else:
        result=run(steps=a.steps,rates=a.lr or [.001,.003,.01],seed=a.seed)
    print(json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
