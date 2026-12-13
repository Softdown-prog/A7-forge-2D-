"""Small hashed-feature MLP, trained by minibatch backpropagation with momentum."""
from collections import Counter
from hashlib import blake2s
import math

from .languages import features

EOS = "<end>"


def vector(lang, sources, width, prefix=None):
    counts = Counter(features(lang, sources))
    if prefix is not None:
        for length in range(1, 6):
            counts[f"suffix{length}:{prefix[-length:]}"] += 4
        counts["position:" + str(len(prefix))] += 3
    x = [0.] * width
    for key, n in counts.items():
        h = int.from_bytes(blake2s(key.encode(), digest_size=4).digest(), "big")
        x[h % width] += (1 if h < 2**31 else -1) * math.log1p(n)
    length = math.sqrt(sum(a*a for a in x)) or 1
    return [a/length for a in x]


class Network:
    def __init__(self, config, labels, state=None):
        if config["device"] == "cuda":
            import cupy as xp
        else:
            import numpy as xp
        self.xp = xp
        self.config, self.labels = config, labels
        self.ids = {label: i for i, label in enumerate(labels)}
        self.steps = 0
        n, h, m = config["width"], config["hidden"], len(labels)
        if state:
            self.weights = [xp.asarray(a, dtype=xp.float64) for a in state["weights"]]
            self.velocity = [xp.asarray(a, dtype=xp.float64) for a in state.get("velocity", [])]
            self.steps = state["steps"]
        else:
            import random
            rng = random.Random(config["seed"])
            def matrix(rows, cols):
                return xp.asarray([[rng.gauss(0, 1/math.sqrt(rows)) for _ in range(cols)]
                                   for _ in range(rows)])
            self.weights = [matrix(n, h), xp.zeros(h), matrix(h, m), xp.zeros(m)]
            self.velocity = [xp.zeros_like(a) for a in self.weights]

    def state(self, optimizer=True):
        data = dict(weights=[w.tolist() for w in self.weights], steps=self.steps)
        if optimizer:
            data["velocity"] = [v.tolist() for v in self.velocity]
        return data

    def forward(self, x):
        w, b, out, bias = self.weights
        h = self.xp.tanh(x @ w + b)
        scores = h @ out + bias
        p = self.xp.exp(scores - scores.max(axis=1, keepdims=True))
        return h, p / p.sum(axis=1, keepdims=True)

    def update(self, batch):
        x = self.xp.asarray([v for v, _ in batch])
        y = [self.ids[t] for _, t in batch]
        h, p = self.forward(x)
        idx = self.xp.arange(len(batch)), self.xp.asarray(y)
        loss = -float(self.xp.log(p[idx].clip(1e-15)).mean())
        p[idx] -= 1
        p /= len(batch)
        hidden = (p @ self.weights[2].T) * (1 - h*h)
        gradients = [x.T @ hidden, hidden.sum(0), h.T @ p, p.sum(0)]
        for a, v, g in zip(self.weights, self.velocity, gradients):
            v *= self.config["momentum"]
            v += g
            a -= self.config["lr"] * v
        self.steps += 1
        return loss

    def predict(self, lang, sources, threshold=0., max_tokens=None):
        generation = self.config["task"] in ("code", "patch")
        prefix = "" if generation else None
        if generation and (type(max_tokens) is not int or max_tokens <= 0):
            raise ValueError("explicit decoding budget required")
        confidence = 1.
        while True:
            x = vector(lang, sources, self.config["width"], prefix)
            _, probs = self.forward(self.xp.asarray([x]))
            i = int(probs[0].argmax())
            confidence = min(confidence, float(probs[0, i]))
            if confidence < threshold:
                return None, confidence
            token = self.labels[i]
            if not generation:
                return token, confidence
            if token == EOS:
                return prefix, confidence
            if len(prefix) == max_tokens:
                return None, confidence
            prefix += token
