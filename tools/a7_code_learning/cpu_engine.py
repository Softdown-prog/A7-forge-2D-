"""Opt-in CPU training driver for the existing A7 Network.

The driver orchestrates bounded minibatches. Network remains the single
implementation of the model, forward pass and optimizer.
"""
from dataclasses import dataclass
from math import isfinite

from .network import Network


@dataclass(frozen=True)
class TrainingResult:
    start_step: int
    end_step: int
    losses: tuple[float, ...]


class CpuEngine:
    """Train from pre-vectorized, explicitly labeled batches, not raw projects."""

    def __init__(self, config, labels, *, state=None, gradient_backend="analytic"):
        if config.get("device") != "cpu":
            raise ValueError("CpuEngine requires device=cpu")
        if gradient_backend not in ("analytic", "autodiff"):
            raise ValueError("unknown gradient backend")
        self.gradient_backend = gradient_backend
        labels = list(labels)
        if len(labels) < 2 or len(set(labels)) != len(labels):
            raise ValueError("at least two distinct labels are required")
        self.model = Network(dict(config), labels, state)
        if len(self.model.velocity) != len(self.model.weights):
            raise ValueError("training state must include optimizer velocity")

    def run(self, batches, *, steps):
        if type(steps) is not int or steps < 1:
            raise ValueError("steps must be a positive integer")
        start = self.model.steps
        losses = []
        pending = iter(batches)
        xp = self.model.xp
        for _ in range(steps):
            try:
                batch = list(next(pending))
            except StopIteration:
                raise ValueError("not enough minibatches for requested steps") from None
            if not batch:
                raise ValueError("minibatch must not be empty")
            x = xp.asarray([v for v, _ in batch], dtype=xp.float64)
            if x.shape != (len(batch), self.model.config["width"]) or not xp.isfinite(x).all():
                raise ValueError("minibatch contains invalid features")
            if any(label not in self.model.ids for _, label in batch):
                raise ValueError("minibatch contains an unknown label")
            normalized = [(row, label) for row, (_, label) in zip(x, batch)]
            update = (self.model.update_autodiff if self.gradient_backend == "autodiff"
                      else self.model.update)
            loss = update(normalized)
            if not isfinite(loss):
                raise FloatingPointError("non-finite training loss")
            losses.append(loss)
        return TrainingResult(start, self.model.steps, tuple(losses))
