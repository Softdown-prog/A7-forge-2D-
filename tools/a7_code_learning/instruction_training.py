"""Opt-in CPU instruction tuning on approved Portuguese curriculum batches."""
import argparse
from copy import deepcopy
from hashlib import sha256
from .family_validation import heldout as family_heldout
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

from ..a7_execution_environment.workspace import canonical, require
from . import campaign, corpus, curriculum, instruction_data as data, tokenizer
from .forge_lm_training import _metrics, positive, SCHEMA as PRETRAIN_SCHEMA
from .forge_lm_inference import InferenceLimits, load_model, read_checkpoint
from .tensor_optimizers import Adam
from .learning_health import GradientHealth
from .transformer import CausalLanguageModel, TransformerConfig

ORDER = "subject-round-robin-sha256-affine-v1"


class InstructionIndex:
    """Private disk index, verified before any optimizer update."""
    def __init__(self, batches, *, context, batch_size, seed, subjects=None,
                 max_doc_bytes=65536, max_index_mib=512, max_windows=10_000_000):
        for n in (context,batch_size,max_doc_bytes,max_index_mib,max_windows):
            positive(n)
        require(context>=2 and context*batch_size<=1_048_576,"invalid instruction batch budget")
        require(type(seed) is int and seed>=0,"invalid seed")
        batches = list(batches)
        require(batches and len({pin for _,pin in batches})==len(batches),"missing or repeated batch")
        allowed = set(curriculum.supported_subjects())
        if subjects is not None:
            subjects = list(subjects)
            require(subjects and len(set(subjects))==len(subjects)
                    and set(subjects)<=allowed,"invalid subjects")
        selected = allowed if subjects is None else set(subjects)
        self.context,self.batch_size,self.seed = context,batch_size,seed
        self.counts = {s:{} for s in corpus.SPLITS}
        self._context_counts = {s:{} for s in corpus.SPLITS}
        self._db = sqlite3.connect("")
        try:
            self._db.execute("PRAGMA temp_store=FILE")
            self._db.execute("PRAGMA cache_size=-4096")
            page = self._db.execute("PRAGMA page_size").fetchone()[0]
            self._db.execute(f"PRAGMA max_page_count={max_index_mib*2**20//page}")
            self._db.executescript("""
                CREATE TABLE ids(id TEXT PRIMARY KEY) WITHOUT ROWID;
                CREATE TABLE prompts(hash TEXT PRIMARY KEY) WITHOUT ROWID;
                CREATE TABLE families(family TEXT PRIMARY KEY, split TEXT) WITHOUT ROWID;
                CREATE TABLE windows(split TEXT, subject TEXT, ordinal INTEGER,
                    ids BLOB, mask BLOB, family TEXT, PRIMARY KEY(split,subject,ordinal)) WITHOUT ROWID;
            """)
            h = sha256()
            total = 0
            for directory,pin in sorted(batches,key=lambda b:b[1]):
                rows = curriculum.verified_rows(directory,pin)
                try:
                    for row in rows:
                        # Reject overlapping batches even when the overlap is not selected.
                        try:
                            self._db.execute("INSERT INTO ids VALUES(?)",(row["id"],))
                            for msg in row["messages"][::2]:
                                key = sha256(msg["text"].strip().casefold().encode("utf-8")).hexdigest()
                                self._db.execute("INSERT INTO prompts VALUES(?)",(key,))
                        except sqlite3.IntegrityError as exc:
                            raise ValueError("overlapping curriculum IDs or prompts") from exc
                        split,subject,family = row["split"],row["subject"],row["family"]
                        self._db.execute("INSERT OR IGNORE INTO families VALUES(?,?)",(family,split))
                        require(self._db.execute("SELECT split FROM families WHERE family=?",
                                                 (family,)).fetchone()[0]==split,"family split conflict")
                        if subject not in selected:
                            continue
                        raw = canonical(row)
                        require(len(raw)<=max_doc_bytes,"document byte budget exceeded")
                        item = self.counts[split].setdefault(subject,dict(documents=0,windows=0,tokens=0))
                        item["documents"]+=1
                        h.update(raw)
                        ctx = self._context_counts[split].setdefault(subject,{})
                        for x,y,mask in data.response_windows(row,context=context,context_counts=ctx):
                            require(total<max_windows,"window budget exceeded")
                            ids = np.asarray(x+[y[-1]],dtype="<u2").tobytes()
                            m = np.asarray(mask,dtype=np.uint8).tobytes()
                            ordinal = item["windows"]
                            self._db.execute("INSERT INTO windows VALUES(?,?,?,?,?,?)",
                                             (split,subject,ordinal,ids,m,family))
                            h.update(canonical([split,subject,ordinal,len(ids),len(m)]))
                            h.update(ids)
                            h.update(m)
                            item["windows"]+=1
                            item["tokens"]+=sum(mask)
                            total+=1
                finally:
                    rows.close()
                self._db.commit()
            self.subjects = sorted(selected if subjects is not None else self.counts["train"])
            require(self.subjects and all(set(c)==set(self.subjects) for c in self.counts.values()),
                    "missing selected subject in a split")
            require(all(v["tokens"]>0 for c in self.counts.values() for v in c.values()),
                    "empty subject split")
            self._metadata = dict(policy=data.POLICY,tokenizer=tokenizer.SCHEMA,order=ORDER,
                batches=sorted(pin for _,pin in batches),subjects=self.subjects,context=context,
                batch_size=batch_size,seed=seed,numpy=np.__version__,sha256=h.hexdigest(),
                counts=self.counts,max_doc_bytes=max_doc_bytes,max_index_mib=max_index_mib,
                max_windows=max_windows)
            self._metadata=deepcopy(self._metadata)
            self._db.execute("PRAGMA query_only=ON")
        except BaseException:
            self.close()
            raise

    def close(self):
        self._db.close()

    def context_report(self):
        """Diagnostics stay out of checkpoint compatibility metadata."""
        return deepcopy(self._context_counts)

    def metadata(self):
        return deepcopy(self._metadata)

    def position(self,step):
        require(type(step) is int and step>=0,"invalid training step")
        local,ix=divmod(step,len(self.subjects))
        subject=self.subjects[ix]
        n=self.counts["train"][subject]["windows"]
        epoch,batch=divmod(local,(n+self.batch_size-1)//self.batch_size)
        return dict(subject=subject,epoch=epoch,offset=batch*self.batch_size)

    def _ordinals(self,pos):
        n=self.counts["train"][pos["subject"]]["windows"]
        d=sha256(canonical([ORDER,self.seed,pos["subject"],pos["epoch"]])).digest()
        a=int.from_bytes(d[:16],"big")%n
        while math.gcd(a,n)!=1:
            a=(a+1)%n
        b=int.from_bytes(d[16:],"big")%n
        return ((a*i+b)%n for i in range(pos["offset"],min(n,pos["offset"]+self.batch_size)))

    def _pad(self,rows):
        def unpack():
            for blob,mask in rows:
                ids=np.frombuffer(blob,dtype="<u2").astype(np.int64)
                yield ids[:-1],ids[1:],np.frombuffer(mask,dtype=np.uint8).astype(bool)
        return data.padded_instruction_batch(unpack(),context=self.context,max_examples=self.batch_size)

    def batch(self,step):
        pos=self.position(step)
        return self._pad(self._db.execute(
            "SELECT ids,mask FROM windows WHERE split='train' AND subject=? AND ordinal=?",
            (pos["subject"],i)).fetchone() for i in self._ordinals(pos))

    def heldout(self, split, subject, *, limit=None, coverage=None):
        return family_heldout(self,split,subject,instruction=True,limit=limit,coverage=coverage)


class InstructionTrainer:
    def __init__(self,index,config,*,seed,lr,initialization=None):
        require(isinstance(index,InstructionIndex) and isinstance(config,TransformerConfig)
                and config.context==index.context,"incompatible instruction index")
        config.check_batch(index.batch_size,index.context)
        self.index,self.seed,self.lr=index,seed,lr
        self.initialization=deepcopy(data.validate_initialization(
            {"kind":"scratch"} if initialization is None else initialization))
        self.model=CausalLanguageModel(config,seed=seed)
        self.optimizer=Adam(self.model.named_parameters(),lr=lr,max_grad_norm=1.)

    @classmethod
    def from_pretrained(cls,index,config,*,seed,lr,path,pin,limits=InferenceLimits()):
        loaded=load_model(path,pin,limits=limits)
        require(loaded.schema==PRETRAIN_SCHEMA,"Forge pretraining checkpoint required")
        trainer=cls(index,config,seed=seed,lr=lr,
                    initialization=dict(kind="forge-pretrained",sha256=pin,step=loaded.step))
        require(canonical(trainer.model.architecture())==canonical(loaded.architecture),
                "pretrained architecture must match exactly")
        trainer.model.load_state_dict(loaded.model.state_dict())
        return trainer

    def _contract(self):
        return dict(schema=data.SCHEMA,architecture=self.model.architecture(),
                    dataset=self.index.metadata(),model_seed=self.seed,
                    initialization=deepcopy(self.initialization))

    def snapshot(self):
        step=self.optimizer.steps
        return dict(**self._contract(),step=step,cursor=self.index.position(step),
                    model=self.model.state_dict(),optimizer=self.optimizer.state_dict())

    def save(self,path):
        return campaign.save(path,self.snapshot())

    @classmethod
    def restore(cls,index,config,*,seed,lr,path,pin,max_checkpoint_mib=128):
        doc=read_checkpoint(path,pin,max_mib=max_checkpoint_mib)
        require(isinstance(doc,dict) and "initialization" in doc,"instruction checkpoint required")
        fresh=cls(index,config,seed=seed,lr=lr,initialization=doc["initialization"])
        c=fresh._contract()
        require(set(doc)==set(c)|{"step","cursor","model","optimizer"}
                and all(canonical(doc[k])==canonical(v) for k,v in c.items())
                and type(doc["step"]) is int and doc["step"]>0
                and canonical(doc["cursor"])==canonical(index.position(doc["step"]))
                and isinstance(doc["optimizer"],dict)
                and doc["optimizer"].get("step")==doc["step"],"incompatible instruction checkpoint")
        fresh.model.load_state_dict(doc["model"])
        fresh.optimizer.load_state_dict(doc["optimizer"])
        require(canonical(fresh.snapshot())==canonical(doc),"noncanonical instruction checkpoint")
        return fresh

    def run(self,*,steps,directory,checkpoint_every,seconds=None,on_checkpoint=None, controller=None, weight_decay=0.):
        positive(steps)
        positive(checkpoint_every)
        require(seconds is None or (type(seconds) in (int,float) and math.isfinite(seconds)
                                    and seconds>0),"invalid time budget")
        require(on_checkpoint is None or callable(on_checkpoint),"invalid checkpoint callback")
        start=self.optimizer.steps
        health=GradientHealth()
        deadline=None if seconds is None else time.monotonic()+seconds
        exposure={s:dict(updates=0,windows=0,tokens=0) for s in self.index.subjects}
        n=w=0
        total=0.
        path=pin=None
        def publish():
            path=Path(directory)/f"step-{self.optimizer.steps:012d}.json"
            if controller is not None:
                controller.evaluate(self)
            pin=self.save(path)
            if controller is not None:
                controller.record(path,pin)
            if on_checkpoint is not None:
                on_checkpoint(path,pin)
            return path,pin
        for i in range(steps):
            if i and deadline is not None and time.monotonic()>=deadline:
                break
            subject=self.index.position(self.optimizer.steps)["subject"]
            x,y,lengths,mask=self.index.batch(self.optimizer.steps)
            loss=data.response_loss(self.model,x,y,lengths,mask)
            count=int(mask.sum())
            value=float(loss.data)
            require(math.isfinite(value) and value>=0,"invalid instruction loss")
            loss.backward()
            health.observe(self.optimizer.step(weight_decay=weight_decay,observe_layers=health.observe_layers))
            n+=count
            w+=len(x)
            total+=value*count
            item=exposure[subject]
            item["updates"]+=1
            item["windows"]+=len(x)
            item["tokens"]+=count
            del loss,x,y,lengths,mask
            if (i+1)%checkpoint_every==0:
                path,pin=publish()
                if controller is not None and controller.stopped:
                    break
        end=self.optimizer.steps
        if (end-start)%checkpoint_every:
            path,pin=publish()
        return dict(start_step=start,step=end,checkpoint=str(path),sha256=pin,
                    exposure=exposure,gradient_health=health.report(),**_metrics(n,total,w))

    def evaluate(self,split,*,max_batches_per_subject=None):
        require(split in ("validation","test"),"reserved evaluation split required")
        if max_batches_per_subject is not None:
            positive(max_batches_per_subject)
        groups={}
        n=w=0
        total=0.
        for subject in self.index.subjects:
            count=windows=0
            loss_sum=0.
            families={}
            for x,y,lengths,mask in self.index.heldout(split,subject,limit=max_batches_per_subject,coverage=families):
                tokens=int(mask.sum())
                value=float(data.response_loss(self.model,x,y,lengths,mask,training=False).data)
                count+=tokens
                windows+=len(x)
                loss_sum+=value*tokens
            group=_metrics(count,loss_sum,windows)
            expected=self.index.counts[split][subject]["tokens"]
            groups[subject]=dict(**group,families=families,available_tokens=expected,complete=count==expected)
            n+=count
            w+=windows
            total+=loss_sum
        return dict(split=split,groups=groups,complete=all(g["complete"] for g in groups.values()),
                    macro_loss=sum(g["loss"] for g in groups.values())/len(groups),
                    **_metrics(n,total,w))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batch",nargs=2,action="append",required=True,metavar=("DIR","PIN"))
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--subjects",nargs="+",choices=sorted(curriculum.supported_subjects()))
    for name,default in (("context",64),("width",32),("heads",4),("hidden",64),
                         ("layers",2),("batch-size",2),("seed",42),("max-doc-bytes",65536),
                         ("max-index-mib",512),("max-windows",10_000_000),
                         ("max-checkpoint-mib",128),("max-parameters",2_000_000),
                         ("max-score-elements",1_048_576),("max-work-elements",8_388_608)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--lr",type=float,default=.001)
    p.add_argument("--steps",type=int,required=True)
    p.add_argument("--checkpoint-every",type=int,required=True)
    p.add_argument("--seconds",type=float)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--from-scratch",action="store_true")
    modes.add_argument("--initialize-from",nargs=2,metavar=("PATH","PIN"))
    modes.add_argument("--resume",nargs=2,metavar=("PATH","PIN"))
    p.add_argument("--eval-batches-per-subject",type=int)
    p.add_argument("--evaluate-test",action="store_true")
    p.add_argument("--reject-truncated-prompts",action="store_true",
        help="reject the batch before training if any window clips current user text")
    a=p.parse_args()
    cfg=TransformerConfig(context=a.context,width=a.width,heads=a.heads,hidden=a.hidden,
                          layers=a.layers,max_parameters=a.max_parameters,
                          max_score_elements=a.max_score_elements,max_work_elements=a.max_work_elements)
    cfg.check_batch(a.batch_size,a.context)
    positive(a.steps)
    positive(a.checkpoint_every)
    positive(a.max_checkpoint_mib)
    if a.eval_batches_per_subject is not None:
        positive(a.eval_batches_per_subject)
    index=InstructionIndex(a.batch,context=a.context,batch_size=a.batch_size,seed=a.seed,
                           subjects=a.subjects,max_doc_bytes=a.max_doc_bytes,
                           max_index_mib=a.max_index_mib,max_windows=a.max_windows)
    try:
        context_report=index.context_report()
        clipped=sum(group["user_text_clipped_windows"]
                    for groups in context_report.values() for group in groups.values())
        if clipped:
            print(json.dumps(dict(warning="instruction_user_text_truncated",
                context=cfg.context,user_text_clipped_windows=clipped,
                context_coverage=context_report)),file=sys.stderr,flush=True)
        if clipped and a.reject_truncated_prompts:
            p.error("instruction windows truncate current user text; review examples or --context")
        opts=dict(seed=a.seed,lr=a.lr)
        if a.resume:
            trainer=InstructionTrainer.restore(index,cfg,**opts,path=a.resume[0],pin=a.resume[1],
                                               max_checkpoint_mib=a.max_checkpoint_mib)
        elif a.initialize_from:
            trainer=InstructionTrainer.from_pretrained(index,cfg,**opts,path=a.initialize_from[0],
                pin=a.initialize_from[1],limits=InferenceLimits(a.max_checkpoint_mib,a.max_parameters,
                                                              a.max_score_elements,a.max_work_elements))
        else:
            trainer=InstructionTrainer(index,cfg,**opts)
        a.output.mkdir(mode=0o700)
        report=trainer.run(steps=a.steps,directory=a.output,checkpoint_every=a.checkpoint_every,
            seconds=a.seconds,on_checkpoint=lambda path,pin:print(
                json.dumps(dict(checkpoint=str(path),sha256=pin)),file=sys.stderr,flush=True))
        report.update(initialization=trainer.initialization,coverage=index.counts,
                      context_coverage=context_report,
                      validation=trainer.evaluate("validation",max_batches_per_subject=a.eval_batches_per_subject),
                      promoted=False)
        if a.evaluate_test:
            report["test"]=trainer.evaluate("test",max_batches_per_subject=a.eval_batches_per_subject)
        print(json.dumps(report,allow_nan=False))
    finally:
        index.close()


if __name__=="__main__":
    main()
