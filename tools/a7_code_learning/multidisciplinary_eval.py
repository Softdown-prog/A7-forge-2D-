"""Paired, read-only diagnostics for A7 checkpoints and held-out Forge code."""
import argparse
from hashlib import sha256
from .family_validation import POLICY as SAMPLE_POLICY
import json
import math
from pathlib import Path
import unicodedata

import numpy as np

from ..a7_execution_environment.workspace import canonical, require
from . import benchmark_questions as questions, campaign, curriculum
from .forge_lm_inference import InferenceLimits, Sampling, complete, load_model
from .forge_lm_training import SequenceIndex, SCHEMA as PRETRAIN_SCHEMA, _metrics, positive
from .forge_training import load_batches
from .languages import PROFILES

SCHEMA = "A7_MULTIDISCIPLINARY_EVAL_V1"
QUESTION_POLICY = "greedy-eos-exact-nfc-strip-v1"


def suite():
    """Frozen public original canaries, not generated from training templates."""
    require(set(questions.SUBJECT_QUESTIONS)==set(curriculum.profile_subjects("complete"))
            and set(questions.CODE_QUESTIONS)==set(PROFILES),"incomplete benchmark coverage")
    cases=[]
    for group,collection in (("curriculum",questions.SUBJECT_QUESTIONS),
                             ("code_reasoning",{k:[v] for k,v in questions.CODE_QUESTIONS.items()})):
        for subject,items in sorted(collection.items()):
            for i,(prompt,answer) in enumerate(items,1):
                cases.append(dict(id=f"{group}/{subject}/{i}",group=group,subject=subject,
                                  question=prompt,answer=answer))
    require(len({c["question"] for c in cases})==len(cases),"duplicate benchmark questions")
    return cases


def _normalize(value):
    return unicodedata.normalize("NFC",value).strip()


def evaluate_questions(model, *, max_new_tokens=24):
    """Generate an answer without teacher forcing or reference answer in prompt."""
    positive(max_new_tokens)
    require(max_new_tokens<=256,"question generation budget exceeded")
    cases=suite()
    results=[]
    groups={}
    for case in cases:
        prompt="Usuário: "+case["question"]+" Responda apenas o resultado.\nA7:"
        answer=complete(model,prompt,sampling=Sampling(temperature=0),
                        max_new_tokens=max_new_tokens,context_policy="sliding")
        correct=(answer.stop_reason=="eos" and _normalize(answer.text)==_normalize(case["answer"]))
        # A truncated prompt is visible in results; never imply full context.
        result=dict(**case,response=answer.text,correct=correct,stop_reason=answer.stop_reason,
                    dropped_context_tokens=answer.dropped_context_tokens,
                    sampled_tokens=answer.sampled_tokens)
        results.append(result)
        subjects=groups.setdefault(case["group"],{})
        metric=subjects.setdefault(case["subject"],dict(total=0,correct=0,truncated_context=0,
                                                         unfinished=0))
        metric["total"]+=1
        metric["correct"]+=int(correct)
        metric["truncated_context"]+=int(answer.dropped_context_tokens>0)
        metric["unfinished"]+=int(answer.stop_reason!="eos")
    for subjects in groups.values():
        for metric in subjects.values():
            metric["accuracy"]=metric["correct"]/metric["total"]
    totals={g:dict(total=sum(m["total"] for m in sub.values()),
                   correct=sum(m["correct"] for m in sub.values()),
                   truncated_context=sum(m["truncated_context"] for m in sub.values()),
                   unfinished=sum(m["unfinished"] for m in sub.values()))
            for g,sub in groups.items()}
    for metric in totals.values():
        metric["accuracy"]=metric["correct"]/metric["total"]
    return dict(policy=QUESTION_POLICY,suite_sha256=sha256(canonical(cases)).hexdigest(),
                max_new_tokens=max_new_tokens,groups=groups,totals=totals,cases=results)


def evaluate_code(model,index,*,split="validation",max_batches_per_language=8):
    """Only heldout, clean verified code; no compiler or generated code executed."""
    require(split in ("validation","test"),"reserved code split required")
    require(model.config.context==index.context,"code index context mismatch")
    if max_batches_per_language is not None:
        positive(max_batches_per_language)
    model.config.check_batch(index.batch_size,index.context)
    groups={}
    n=w=0
    total=0.
    for language in index.languages:
        tokens=windows=0
        loss_sum=0.
        families={}
        for x,y,lengths in index.heldout(split,language,limit=max_batches_per_language,coverage=families):
            count=int(lengths.sum())
            loss=float(model.loss(x,y,lengths=lengths,training=False).data)
            require(math.isfinite(loss) and loss>=0,"invalid code evaluation loss")
            tokens+=count
            windows+=len(x)
            loss_sum+=count*loss
        expected=index.counts[split][language]["tokens"]
        groups[language]=dict(**_metrics(tokens,loss_sum,windows),families=families,available_tokens=expected,
                              complete=expected==tokens)
        n+=tokens
        w+=windows
        total+=loss_sum
    identity=sha256(canonical(dict(index=index.metadata(),split=split,policy=SAMPLE_POLICY,
                                     selections={k:v["families"]["sha256"] for k,v in groups.items()},
                                     max_batches=max_batches_per_language))).hexdigest()
    return dict(split=split,index_sha256=identity,groups=groups,complete=all(g["complete"] for g in groups.values()),
                macro_loss=sum(g["loss"] for g in groups.values())/len(groups),
                **_metrics(n,total,w))


def evaluate_checkpoint(loaded,index,*,split,max_batches_per_language,max_new_tokens):
    return dict(checkpoint=loaded.sha256,step=loaded.step,schema=loaded.schema,
                architecture=loaded.architecture,initialization=loaded.initialization,
                code_source_batches=(loaded.dataset.get("batches")
                                     if loaded.schema==PRETRAIN_SCHEMA and loaded.dataset else None),
                questions=evaluate_questions(loaded.model,max_new_tokens=max_new_tokens),
                code=evaluate_code(loaded.model,index,split=split,
                                   max_batches_per_language=max_batches_per_language))


def compare(baseline,candidate,*,max_loss_increase):
    """Positive code delta is worse; negative accuracy delta is worse."""
    require(type(max_loss_increase) in (int,float) and math.isfinite(max_loss_increase)
            and max_loss_increase>=0,"invalid regression threshold")
    require(canonical(baseline["architecture"])==canonical(candidate["architecture"]),
            "checkpoint architectures differ")
    a,b=baseline["questions"],candidate["questions"]
    require(a["suite_sha256"]==b["suite_sha256"] and a["policy"]==b["policy"]
            and a["max_new_tokens"]==b["max_new_tokens"],"question evaluation differs")
    require(set(a["groups"])==set(b["groups"]),"question groups differ")
    question_delta={}
    for group,subjects in a["groups"].items():
        require(set(subjects)==set(b["groups"][group]),"question subjects differ")
        question_delta[group]={}
        for subject,x in subjects.items():
            y=b["groups"][group][subject]
            require(x["total"]==y["total"],"question coverage differs")
            question_delta[group][subject]=dict(
                baseline=x["accuracy"],candidate=y["accuracy"],
                delta=y["accuracy"]-x["accuracy"],regressed=y["accuracy"]<x["accuracy"])
    a_code,b_code=baseline["code"],candidate["code"]
    require(a_code["split"]==b_code["split"] and a_code["index_sha256"]==b_code["index_sha256"]
            and set(a_code["groups"])==set(b_code["groups"]),
            "code evaluation coverage differs")
    languages={}
    for language,x in a_code["groups"].items():
        y=b_code["groups"][language]
        require(all(x[k]==y[k] for k in ("tokens","windows","available_tokens","complete")),
                "code windows differ")
        delta=y["loss"]-x["loss"]
        languages[language]=dict(baseline_loss=x["loss"],candidate_loss=y["loss"],
                                 loss_delta=delta,regression_alert=delta>max_loss_increase)
    init=candidate["initialization"]
    direct_source=(baseline["schema"]==PRETRAIN_SCHEMA and isinstance(init,dict)
                   and init.get("kind")=="forge-pretrained" and init.get("sha256")==baseline["checkpoint"]
                   and init.get("step")==baseline["step"])
    old={c["id"]:c["correct"] for c in baseline["questions"]["cases"]}
    new={c["id"]:c["correct"] for c in candidate["questions"]["cases"]}
    require(set(old)==set(new),"question cases differ")
    return dict(question_delta=question_delta,code_delta=languages,
                questions_lost=sorted(k for k in old if old[k] and not new[k]),
                questions_gained=sorted(k for k in old if not old[k] and new[k]),
                macro_code_loss_delta=b_code["macro_loss"]-a_code["macro_loss"],
                token_weighted_code_loss_delta=b_code["loss"]-a_code["loss"],
                code_loss_increase_threshold=max_loss_increase,
                code_alerts=[lang for lang,m in languages.items() if m["regression_alert"]],
                recorded_pretraining_source_matches=direct_source,
                interpretation="direct-source-regression-diagnostic" if direct_source else "paired-comparison-only",
                promoted=False)


def run(*,baseline,candidate,batches,languages,split="validation",batch_size=2,
        max_batches_per_language=8,max_new_tokens=24,max_loss_increase,
        limits=InferenceLimits(),max_index_mib=512,max_windows=10_000_000,
        exclude_families=()):
    # Load and release checkpoints one at a time to avoid keeping both models in RAM.
    require(split in ("validation","test"),"reserved code split required")
    require(type(max_loss_increase) in (int,float) and math.isfinite(max_loss_increase)
            and max_loss_increase>=0,"invalid regression threshold")
    positive(max_new_tokens)
    require(max_new_tokens<=256,"question generation budget exceeded")
    if max_batches_per_language is not None:
        positive(max_batches_per_language)
    first=load_model(*baseline,limits=limits)
    db,pins=load_batches(batches,exclude_families=exclude_families)
    try:
        index=SequenceIndex(db,pins,languages=languages,context=first.model.config.context,
                            batch_size=batch_size,seed=0,max_index_mib=max_index_mib,
                            max_windows=max_windows)
    finally:
        db.db.close()
    try:
        opts=dict(split=split,max_batches_per_language=max_batches_per_language,
                  max_new_tokens=max_new_tokens)
        before=evaluate_checkpoint(first,index,**opts)
        del first
        second=load_model(*candidate,limits=limits)
        require(canonical(before["architecture"])==canonical(second.architecture),
                "checkpoint architectures differ")
        after=evaluate_checkpoint(second,index,**opts)
        del second
        comparison=compare(before,after,max_loss_increase=max_loss_increase)
        metadata=index.metadata()
        return dict(schema=SCHEMA,numpy=np.__version__,baseline=before,candidate=after,
                    code_index=metadata,max_batches_per_language=max_batches_per_language,
                    same_source_batch_pins=before["code_source_batches"]==metadata["batches"],
                    comparison=comparison,training_started=False,promoted=False)
    finally:
        index.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",nargs=2,required=True,metavar=("PATH","PIN"))
    p.add_argument("--candidate",nargs=2,required=True,metavar=("PATH","PIN"))
    p.add_argument("--batch",nargs=2,action="append",required=True,metavar=("DIR","PIN"))
    p.add_argument("--languages",nargs="+",choices=sorted(PROFILES),default=sorted(PROFILES))
    p.add_argument("--exclude-family",action="append",default=[])
    p.add_argument("--split",choices=("validation","test"),default="validation")
    m=p.add_mutually_exclusive_group()
    m.add_argument("--max-batches-per-language",type=int,default=8)
    m.add_argument("--full-code",action="store_true")
    p.add_argument("--max-loss-increase",type=float,required=True,
                   help="explicit diagnostic tolerance in nats per byte-token")
    for name,default in (("batch-size",2),("max-new-tokens",24),("max-index-mib",512),
                         ("max-windows",10_000_000),("max-checkpoint-mib",128),
                         ("max-parameters",2_000_000),("max-score-elements",1_048_576),
                         ("max-work-elements",8_388_608)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--output",required=True,type=Path,help="new immutable pinned report")
    a=p.parse_args()
    if a.output.exists():
        p.error("evaluation report already exists")
    report=run(baseline=a.baseline,candidate=a.candidate,batches=a.batch,languages=a.languages,
        split=a.split,batch_size=a.batch_size,max_new_tokens=a.max_new_tokens,
        max_batches_per_language=None if a.full_code else a.max_batches_per_language,
        max_loss_increase=a.max_loss_increase,max_index_mib=a.max_index_mib,max_windows=a.max_windows,
        exclude_families=a.exclude_family,limits=InferenceLimits(
            a.max_checkpoint_mib,a.max_parameters,a.max_score_elements,a.max_work_elements))
    pin=campaign.save(a.output,report)
    print(json.dumps(dict(report=str(a.output),sha256=pin,promoted=False,
                          code_alerts=report["comparison"]["code_alerts"]),allow_nan=False))


if __name__=="__main__":
    main()
