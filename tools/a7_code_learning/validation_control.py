"""Validation-driven stopping and checkpoint selection for bounded A7 runs."""
import math
from pathlib import Path

from ..a7_execution_environment.workspace import require
from . import campaign


class ValidationControl:
    def __init__(self, *, evaluate, patience=3, factor=.5, min_delta=.001):
        require(type(patience) is int and patience>=2, "patience must be at least two")
        require(0 < factor < 1 and math.isfinite(min_delta) and min_delta>=0, "invalid plateau policy")
        self.evaluate_fn = evaluate
        self.patience,self.factor,self.min_delta = patience,factor,min_delta
        self.history = []
        self.best = None
        self.reference = math.inf
        self.stale = 0
        self.stopped = False

    def evaluate(self, trainer):
        result = self.evaluate_fn(trainer)
        loss = result["loss"]
        require(math.isfinite(loss) and loss>=0,"invalid validation loss")
        signature = {k:(v["families"]["sha256"],v["tokens"]) for k,v in result["groups"].items()}
        require(signature and not any(v["families"]["missing"] for v in result["groups"].values()),
                "validation omits families: increase --eval-batches or use --full-validation")
        if self.history:
            require(signature==self.signature,"validation sample changed")
        self.signature = signature
        lr = trainer.lr
        if loss < self.reference-self.min_delta:
            self.reference = loss
            self.stale = 0
        else:
            self.stale += 1
            self.stopped = self.stale >= self.patience
            if not self.stopped:
                trainer.optimizer.set_lr(lr*self.factor)
                trainer.lr = lr*self.factor
        self.pending = dict(step=trainer.optimizer.steps,loss=loss,lr=lr,next_lr=trainer.lr,
                            stale=self.stale,stopped=self.stopped,validation=result)

    def record(self,path,pin,*,initial=False):
        item = dict(**self.pending,checkpoint=str(path),sha256=pin)
        if self.best is None or item["loss"] < self.best["loss"]:
            self.best = {k:item[k] for k in ("step","loss","checkpoint","sha256")}
        self.history.append(item)
        if not initial:
            campaign.save(Path(path).with_suffix(".validation.json"),dict(**item,best=self.best))

    def report(self):
        return dict(best=self.best,history=self.history,stopped_early=self.stopped,
                    patience=self.patience,lr_factor=self.factor,min_delta=self.min_delta)
