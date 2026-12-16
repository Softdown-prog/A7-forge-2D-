"""Decoder-only causal language model, built on the A7 NumPy autodiff core."""
from dataclasses import asdict, dataclass
import math

import numpy as np

from . import tokenizer
from .tensor import Tensor
from .tensor_layers import Module, Dense, Parameter, _size, checked_parameters
from .tensor_sequence import (
    CausalAttention, TokenPositionEmbedding, _indices, sequence_cross_entropy,
)

SCHEMA = "A7_CAUSAL_TRANSFORMER_V1"


def _epsilon(value):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or not 0 < value <= 1):
        raise ValueError("epsilon must be finite and in (0, 1]")
    return float(value)


def _seed(value):
    if type(value) is not int or value < 0:
        raise ValueError("seed must be a nonnegative integer")
    return value


def _lengths(lengths, batch, time):
    if lengths is None:
        return np.full(batch, time, dtype=np.int64)
    values = np.asarray(lengths)
    if (values.shape != (batch,) or values.dtype.kind not in "iu"
            or values.min() < 1 or values.max() > time):
        raise ValueError("invalid sequence lengths")
    return values.astype(np.int64, copy=True)


def _registry(modules):
    return checked_parameters({
        f"{prefix}.{name}": p for prefix, module in modules
        for name, p in module.named_parameters().items()
    })


def normalize_last(value, *, epsilon=1e-5):
    """LayerNorm standardization, independently along each token's features."""
    x = Tensor._as_tensor(value)
    eps = _epsilon(epsilon)
    if not x.shape:
        raise ValueError("normalization requires features")
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        # Divide before summing to avoid overflow from summing large offsets.
        centered = x._data - (x._data / x.shape[-1]).sum(-1, keepdims=True)
        # Scale before squaring to keep the variance representable. The floor
        # also avoids dividing by zero for constant/tiny rows.
        scale = np.maximum(np.abs(centered).max(-1, keepdims=True), math.sqrt(eps))
        scaled = centered / scale
        denom = np.sqrt(np.mean(scaled*scaled, axis=-1, keepdims=True)
                        + (math.sqrt(eps)/scale)**2)
        normalized = scaled/denom
        inverse = (1/scale)/denom

    def backward(g):
        return (inverse * (g - g.mean(-1, keepdims=True)
                           - normalized*(g*normalized).mean(-1, keepdims=True)),)
    return Tensor._op(normalized, (x,), backward)


class LayerNorm(Module):
    """Trainable gain and offset per feature; no batch statistics."""
    def __init__(self, width, *, epsilon=1e-5):
        self.width, self.epsilon = _size(width), _epsilon(epsilon)
        self.gain = Parameter(np.ones(width))
        self.offset = Parameter(np.zeros(width))

    def named_parameters(self):
        return {"gain": self.gain, "offset": self.offset}

    def forward(self, x, *, training):
        if not x.shape or x.shape[-1] != self.width:
            raise ValueError("LayerNorm feature mismatch")
        gain = self.gain.tensor if training else Tensor(self.gain.value)
        offset = self.offset.tensor if training else Tensor(self.offset.value)
        return normalize_last(x, epsilon=self.epsilon)*gain+offset


class FeedForward(Module):
    """Position-wise two-layer ReLU MLP; no mixing of tokens."""
    def __init__(self, width, hidden, *, seed):
        self.width, self.hidden = _size(width), _size(hidden)
        self.up = Dense(width, hidden, seed=_seed(seed), initializer="he_uniform")
        self.down = Dense(hidden, width, seed=seed+1)

    def named_parameters(self):
        return _registry((("up", self.up), ("down", self.down)))

    def forward(self, x, *, training):
        if not x.shape or x.shape[-1] != self.width:
            raise ValueError("feed-forward feature mismatch")
        h = self.up(x.reshape(-1,self.width), training=training).relu()
        return self.down(h, training=training).reshape(*x.shape)


class TransformerBlock(Module):
    """Pre-normalized residual self-attention and position-wise feed-forward."""
    def __init__(self, width, heads, context, hidden, *, seed, epsilon=1e-5,
                 max_score_elements=1_048_576):
        self.width, self.context = _size(width), _size(context)
        self.attn_norm = LayerNorm(width, epsilon=epsilon)
        self.attention = CausalAttention(width, heads, context, seed=_seed(seed),
                                         max_score_elements=max_score_elements)
        self.ff_norm = LayerNorm(width, epsilon=epsilon)
        self.ff = FeedForward(width, hidden, seed=seed+4)

    def named_parameters(self):
        return _registry((("attn_norm", self.attn_norm), ("attention", self.attention),
                          ("ff_norm", self.ff_norm), ("ff", self.ff)))

    def __call__(self, value, *, training=True, lengths=None):
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        x = Tensor._as_tensor(value)
        if not training and x.requires_grad:
            x = Tensor(x.data)
        if len(x.shape) != 3 or x.shape[-1] != self.width or x.shape[1] > self.context:
            raise ValueError("Transformer block expects (batch, time, width)")
        batch, time, _ = x.shape
        lengths = _lengths(lengths, batch, time)
        mask = (np.arange(time)[None,:] < lengths[:,None])[:,:,None].astype(float)
        x = x*mask
        x = x+self.attention(self.attn_norm(x, training=training),
                             training=training, lengths=lengths)
        x = x+self.ff(self.ff_norm(x, training=training), training=training)
        return x*mask


@dataclass(frozen=True)
class TransformerConfig:
    context: int = 64
    width: int = 32
    heads: int = 4
    hidden: int = 64
    layers: int = 2
    epsilon: float = 1e-5
    max_parameters: int = 2_000_000
    max_score_elements: int = 1_048_576
    max_work_elements: int = 8_388_608

    def __post_init__(self):
        for name in ("context", "width", "heads", "hidden", "layers",
                     "max_parameters", "max_score_elements", "max_work_elements"):
            _size(getattr(self, name))
        _epsilon(self.epsilon)
        if self.width < 2 or self.width % self.heads:
            raise ValueError("width must be >=2 and divisible by heads")
        if self.parameter_count > self.max_parameters:
            raise ValueError("model parameter budget exceeded")

    @property
    def parameter_count(self):
        w, f, v = self.width, self.hidden, tokenizer.VOCAB_SIZE
        per_block = 4*(w*w+w) + 2*w*f+f+w + 4*w
        return (v+self.context)*w + self.layers*per_block + 2*w + w*v+v

    def check_batch(self, batch, time):
        _size(batch)
        _size(time)
        if time > self.context:
            raise ValueError("context exceeded")
        scores = batch*self.heads*time*time
        if scores > self.max_score_elements:
            raise ValueError("attention score budget exceeded")
        # Shape-based proxy, NOT a process RAM or all-allocation cap.
        work = batch*time*(3*tokenizer.VOCAB_SIZE+4*self.width)
        work += self.layers*(4*scores + batch*time*(20*self.width+4*self.hidden))
        if work > self.max_work_elements:
            raise ValueError("model work budget exceeded")


class CausalLanguageModel(Module):
    """Fixed UTF-8 byte vocabulary, learned positions, logits per token."""
    def __init__(self, config, *, seed):
        if not isinstance(config, TransformerConfig):
            raise ValueError("TransformerConfig required")
        _seed(seed)
        self.config = config
        c = config
        self.embedding = TokenPositionEmbedding(tokenizer.VOCAB_SIZE, c.width, c.context, seed=seed)
        self.blocks = tuple(TransformerBlock(
            c.width, c.heads, c.context, c.hidden, seed=seed+2+6*i,
            epsilon=c.epsilon, max_score_elements=c.max_score_elements
        ) for i in range(c.layers))
        self.norm = LayerNorm(c.width, epsilon=c.epsilon)
        self.head = Dense(c.width, tokenizer.VOCAB_SIZE, seed=seed+2+6*c.layers)

    def named_parameters(self):
        return _registry((("embedding", self.embedding),
                          *((f"blocks.{i}", block) for i,block in enumerate(self.blocks)),
                          ("norm", self.norm), ("head", self.head)))

    def architecture(self):
        """Serializable contract for a future joint optimizer/model checkpoint."""
        return {"schema": SCHEMA, "tokenizer": tokenizer.SCHEMA,
                "vocab_size": tokenizer.VOCAB_SIZE, "config": asdict(self.config)}

    def _inputs(self, ids, lengths):
        raw = np.asarray(ids)
        if raw.ndim != 2:
            raise ValueError("expected token IDs (batch, time)")
        batch, time = raw.shape
        self.config.check_batch(batch, time)
        ids = _indices(raw, tokenizer.VOCAB_SIZE)
        lengths = _lengths(lengths, batch, time)
        valid = np.arange(time)[None,:] < lengths[:,None]
        if np.any((ids == tokenizer.PAD) != ~valid):
            raise ValueError("PAD must appear exactly after sequence length")
        return ids, lengths, valid

    def _logits(self, ids, lengths, valid, *, training):
        c = self.config
        mask = valid[:,:,None].astype(float)
        x = self.embedding(ids, training=training)*mask
        for block in self.blocks:
            x = block(x, training=training, lengths=lengths)
        x = self.norm(x, training=training)
        return self.head(x.reshape(-1,c.width), training=training).reshape(
            *ids.shape, tokenizer.VOCAB_SIZE)*mask

    def __call__(self, ids, *, training=True, lengths=None):
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        return self._logits(*self._inputs(ids, lengths), training=training)

    def loss(self, ids, targets, *, lengths=None, training=True):
        """Mean next-token CE, ignoring PAD and rejecting inconsistent windows."""
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        ids, lengths, valid = self._inputs(ids, lengths)
        targets = _indices(targets, tokenizer.VOCAB_SIZE)
        if targets.shape != ids.shape or np.any((targets == tokenizer.PAD) != ~valid):
            raise ValueError("target shape or PAD mask mismatch")
        if np.any((targets[:,:-1] != ids[:,1:]) & valid[:,1:]):
            raise ValueError("targets must be next-token shifts")
        logits = self._logits(ids, lengths, valid, training=training)
        return sequence_cross_entropy(logits, targets, ignore_index=tokenizer.PAD)

    def next_logits(self, ids, *, lengths=None):
        """One next-token score vector per sequence, no sampling or generation."""
        ids, lengths, valid = self._inputs(ids, lengths)
        logits = self._logits(ids, lengths, valid, training=False)
        return logits.data[np.arange(len(ids)), lengths-1]
