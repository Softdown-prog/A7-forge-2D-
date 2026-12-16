"""Differentiable CPU sequence primitives, embeddings and multi-head causal attention."""
import math

import numpy as np

from .tensor import Tensor
from .tensor_layers import Module, Parameter, Dense, initialize, _size, checked_parameters
from .tensor_losses import cross_entropy


def _indices(ids, size):
    ids = np.asarray(ids)
    if not ids.size or ids.dtype.kind not in "iu" or ids.min() < 0 or int(ids.max()) >= size:
        raise ValueError("invalid indices")
    return ids.astype(np.intp,copy=True)


def gather_rows(table, ids):
    """Differentiable row lookup; repeated indices accumulate gradients."""
    table = Tensor._as_tensor(table)
    if len(table.shape) != 2:
        raise ValueError("expected matrix")
    ids = _indices(ids,table.shape[0])
    def backward(g):
        result = np.zeros(table.shape)
        np.add.at(result,ids,g)
        return (result,)
    return Tensor._op(table._data[ids],(table,),backward)


def permute(value, axes):
    value = Tensor._as_tensor(value)
    axes = tuple(axes)
    if any(type(a) is not int for a in axes) or sorted(axes) != list(range(len(value.shape))):
        raise ValueError("invalid permutation")
    inverse = tuple(np.argsort(axes))
    return Tensor._op(value._data.transpose(axes),(value,),lambda g: (g.transpose(inverse),))


def batched_matmul(left,right):
    a,b = Tensor._as_tensor(left),Tensor._as_tensor(right)
    if (len(a.shape) < 2 or len(b.shape) < 2 or a.shape[:-2] != b.shape[:-2]
            or a.shape[-1] != b.shape[-2]):
        raise ValueError("incompatible batched matrix shapes")
    with np.errstate(over="raise",invalid="raise"):
        value = a._data @ b._data
    return Tensor._op(value,(a,b),lambda g: (g@b._data.swapaxes(-1,-2),a._data.swapaxes(-1,-2)@g))


def masked_softmax(value, mask):
    """Stable normalization of the last dimension, exactly zero masked gradients."""
    value = Tensor._as_tensor(value)
    mask = np.asarray(mask)
    if mask.dtype.kind != "b" or not value.shape:
        raise ValueError("boolean mask and non-scalar logits required")
    mask = np.broadcast_to(mask,value.shape).copy()
    if not mask.any(axis=-1).all():
        raise ValueError("all-masked attention row")
    with np.errstate(over="raise",invalid="raise",under="ignore"):
        logits = np.where(mask,value._data,-np.inf)
        exp = np.exp(logits-logits.max(axis=-1,keepdims=True))
        probs = exp/exp.sum(axis=-1,keepdims=True)
    return Tensor._op(probs,(value,),lambda g: (probs*(g-(g*probs).sum(axis=-1,keepdims=True)),))


def sequence_cross_entropy(logits, labels, *, ignore_index=None):
    logits = Tensor._as_tensor(logits)
    if len(logits.shape) != 3:
        raise ValueError("expected batch, time, vocabulary")
    labels = np.asarray(labels)
    if labels.shape != logits.shape[:2] or labels.dtype.kind not in "iu":
        raise ValueError("invalid sequence labels")
    if ignore_index is not None and type(ignore_index) is not int:
        raise ValueError("invalid ignore index")
    flat = labels.reshape(-1)
    selected = np.arange(len(flat)) if ignore_index is None else np.flatnonzero(flat != ignore_index)
    if not selected.size:
        raise ValueError("no supervised tokens")
    matrix = logits.reshape(-1,logits.shape[-1])
    return cross_entropy(gather_rows(matrix,selected),flat[selected])


class TokenPositionEmbedding(Module):
    def __init__(self, vocab, width, context, *, seed):
        self.vocab,self.width,self.context = _size(vocab),_size(width),_size(context)
        self.token = Parameter(initialize(vocab,width,seed=seed))
        self.position = Parameter(initialize(context,width,seed=seed+1))

    def named_parameters(self):
        return {"token":self.token,"position":self.position}

    def __call__(self, ids, *, training=True):
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        ids = _indices(ids,self.vocab)
        if ids.ndim != 2 or ids.shape[1] > self.context:
            raise ValueError("embedding expects batch, time within context")
        t = self.token.tensor if training else Tensor(self.token.value)
        p = self.position.tensor if training else Tensor(self.position.value)
        return gather_rows(t,ids)+gather_rows(p,np.arange(ids.shape[1]))


class CausalAttention(Module):
    """Multi-head self-attention, no future keys, explicit score allocation bound."""
    def __init__(self,width,heads,context,*,seed,max_score_elements=1_048_576):
        self.width,self.heads,self.context = _size(width),_size(heads),_size(context)
        self.max_score_elements = _size(max_score_elements)
        if width%heads:
            raise ValueError("width must be divisible by heads")
        self.q,self.k,self.v,self.out = (Dense(width,width,seed=seed+i) for i in range(4))

    def named_parameters(self):
        return checked_parameters({f"{name}.{key}":p for name in ("q","k","v","out")
                                   for key,p in getattr(self,name).named_parameters().items()})

    def __call__(self,x,*,training=True,lengths=None):
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        x = Tensor._as_tensor(x)
        if not training and x.requires_grad:
            x = Tensor(x.data)
        if len(x.shape) != 3 or x.shape[2] != self.width or x.shape[1] > self.context:
            raise ValueError("attention expects batch, time, width within context")
        batch,time,width = x.shape
        if batch*self.heads*time*time > self.max_score_elements:
            raise ValueError("attention score budget exceeded")
        if lengths is None:
            lengths = np.full(batch,time,dtype=np.int64)
        lengths = np.asarray(lengths)
        if lengths.shape != (batch,) or lengths.dtype.kind not in "iu" or lengths.min() < 1 or lengths.max() > time:
            raise ValueError("invalid sequence lengths")
        valid = np.arange(time)[None,:] < lengths[:,None]
        mask = np.tril(np.ones((time,time),dtype=bool))[None,None,:,:] & valid[:,None,None,:]
        dim = width//self.heads
        def project(layer):
            return permute(layer(x.reshape(-1,width),training=training).reshape(batch,time,self.heads,dim),(0,2,1,3))
        q,k,v = project(self.q),project(self.k),project(self.v)
        scores = batched_matmul(q,permute(k,(0,1,3,2)))/math.sqrt(dim)
        attended = batched_matmul(masked_softmax(scores,mask),v)
        merged = permute(attended,(0,2,1,3)).reshape(-1,width)
        return self.out(merged,training=training).reshape(batch,time,width)*valid[:,:,None].astype(float)
