"""Bounded CPU training over pre-vectorized arrays, with joint disk snapshots."""
from copy import copy, deepcopy
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import time

import numpy as np

from ..a7_execution_environment.workspace import canonical
from . import campaign
from .tensor_layers import Dense, ReLU, Sequential, Tanh
from .tensor_losses import cross_entropy, mean_squared_error
from .tensor_optimizers import Adam, SGD

SCHEMA = "A7_NUMPY_TRAINING_V1"
LOSSES = {"classification": cross_entropy, "regression": mean_squared_error}


def _positive(n):
    if type(n) is not int or n <= 0:
        raise ValueError("positive integer required")
    return n


class ArrayLoader:
    """Own a fixed snapshot and cache just one epoch's index permutation."""
    def __init__(self, features, targets, *, batch_size, seed, task, max_bytes):
        if task not in LOSSES or type(seed) is not int or seed < 0:
            raise ValueError("invalid task or seed")
        x, y = np.asarray(features), np.asarray(targets)
        if x.ndim != 2 or not x.size or x.dtype.kind not in "iuf":
            raise ValueError("expected nonempty real feature matrix")
        if task == "classification":
            if (y.shape != (len(x),) or y.dtype.kind not in "iu"
                    or y.min() < 0 or int(y.max()) > np.iinfo(np.int64).max):
                raise ValueError("invalid class indices")
        elif y.ndim != 2 or not y.size or len(y) != len(x) or y.dtype.kind not in "iuf":
            raise ValueError("expected matching regression targets")
        self._batch = _positive(batch_size)
        self._seed, self._task = seed, task
        # Float64 features, int64 or float64 targets, int64 permutation and one batch.
        rows = len(x)
        row_bytes = 8 * (x.size + y.size) // rows
        self.required_bytes = (rows + min(rows, batch_size))*row_bytes + 8*rows
        if self.required_bytes > _positive(max_bytes):
            raise ValueError("array loader budget exceeded")
        self._x = np.array(x, dtype="<f8", order="C", copy=True)
        self._y = np.array(y, dtype="<i8" if task == "classification" else "<f8",
                           order="C", copy=True)
        for a in (self._x, self._y):
            if not np.isfinite(a).all():
                raise ValueError("non-finite data")
            a.setflags(write=False)
        digest = sha256(canonical([task, x.shape, y.shape]))
        digest.update(memoryview(self._x).cast("B"))
        digest.update(memoryview(self._y).cast("B"))
        self._digest = digest.hexdigest()
        self._epoch = self._order = None

    @property
    def task(self):
        return self._task

    def metadata(self):
        return dict(task=self.task, digest=self._digest, rows=len(self._x),
                    seed=self._seed, batch_size=self._batch, shuffle="PCG64-v1",
                    numpy=np.__version__)

    def position(self, step):
        if type(step) is not int or step < 0:
            raise ValueError("invalid step")
        epoch, batch = divmod(step, (len(self._x)+self._batch-1)//self._batch)
        return dict(epoch=epoch, offset=batch*self._batch)

    def batch(self, step):
        pos = self.position(step)
        epoch, offset = pos["epoch"], pos["offset"]
        if epoch != self._epoch:
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(self._seed, spawn_key=(epoch,))))
            self._order = self._epoch = None
            order = np.arange(len(self._x), dtype=np.int64)
            rng.shuffle(order)
            self._order, self._epoch = order, epoch
        ix = self._order[offset:offset+self._batch]
        return self._x[ix], self._y[ix]


def _architecture(layer):
    if type(layer) is Sequential:
        return ["Sequential", [_architecture(child) for child in layer.layers]]
    if type(layer) is Dense:
        return ["Dense", layer.in_features, layer.out_features, layer.bias is not None]
    if type(layer) in (ReLU, Tanh):
        return [type(layer).__name__]
    raise ValueError("unsupported layer")


@dataclass(frozen=True)
class RunResult:
    start_step: int
    end_step: int
    examples: int
    mean_loss: float
    checkpoint: Path | None
    sha256: str | None


class Trainer:
    """Single-writer owner of model, optimizer and deterministic training cursor."""
    def __init__(self, model, optimizer, loader):
        if type(optimizer) not in (SGD, Adam) or optimizer.steps != 0:
            raise ValueError("use restore for existing optimizer state")
        if not isinstance(loader, ArrayLoader):
            raise ValueError("expected training loader")
        _architecture(model)
        if model.named_parameters() != optimizer._parameters:
            raise ValueError("optimizer must own exactly this model's parameters")
        self.model, self.optimizer, self.loader = model, optimizer, loader

    def _contract(self):
        return dict(schema=SCHEMA, architecture=_architecture(self.model),
                    dataset=self.loader.metadata())

    def snapshot(self):
        step = self.optimizer.steps
        return dict(**self._contract(), model=self.model.state_dict(),
                    optimizer=self.optimizer.state_dict(), step=step,
                    cursor=self.loader.position(step))

    def save(self, path):
        return campaign.save(path, self.snapshot())

    def restore(self, path, expected):
        """Return a new validated trainer. A bad snapshot never mutates the caller."""
        if not isinstance(expected, str) or len(expected) != 64:
            raise ValueError("trusted checkpoint digest required")
        doc = campaign.load(path, expected)
        contract = self._contract()
        if (not isinstance(doc, dict) or set(doc) != set(contract) | {"model","optimizer","step","cursor"}
                or any(canonical(doc[k]) != canonical(v) for k,v in contract.items())
                or canonical(doc["cursor"]) != canonical(self.loader.position(doc["step"]))
                or not isinstance(doc["optimizer"], dict)
                or doc["step"] != doc["optimizer"].get("step")):
            raise ValueError("incompatible training checkpoint")
        model, opt = deepcopy((self.model, self.optimizer))
        model.load_state_dict(doc["model"])
        opt.load_state_dict(doc["optimizer"])
        restored = copy(self)
        restored.model, restored.optimizer = model, opt
        if canonical(restored.snapshot()) != canonical(doc):
            raise ValueError("noncanonical training checkpoint")
        return restored

    def run(self, *, steps, directory=None, checkpoint_every=None, seconds=None, on_checkpoint=None):
        """Run at most steps updates. Optional wall budget checked between batches."""
        _positive(steps)
        if seconds is not None and (type(seconds) not in (float, int)
                                    or not np.isfinite(seconds) or seconds <= 0):
            raise ValueError("invalid time budget")
        if on_checkpoint is not None and not callable(on_checkpoint):
            raise ValueError("invalid checkpoint callback")
        if directory is None and (checkpoint_every is not None or on_checkpoint is not None):
            raise ValueError("checkpoint directory required")
        interval = steps if checkpoint_every is None else _positive(checkpoint_every)
        start = self.optimizer.steps
        deadline = None if seconds is None else time.monotonic()+seconds
        count, mean = 0, 0.
        def publish(step):
            path = Path(directory)/f"step-{step:012d}.json"
            pin = self.save(path)
            if on_checkpoint is not None:
                on_checkpoint(path, pin)
            return path, pin

        path = pin = None
        for i in range(steps):
            if i and deadline is not None and time.monotonic() >= deadline:
                break
            x, y = self.loader.batch(self.optimizer.steps)
            loss = LOSSES[self.loader.task](self.model(x), y)
            loss.backward()
            result = self.optimizer.step()
            count += len(x)
            mean += (float(loss.data)-mean)*(len(x)/count)
            del x, y, loss
            if directory is not None and (i+1) % interval == 0:
                path, pin = publish(result.step)
        end = self.optimizer.steps
        if directory is not None and (end-start) % interval:
            path, pin = publish(end)
        return RunResult(start, end, count, mean, path, pin)
