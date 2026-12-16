"""Differentiable losses for the CPU Tensor core."""
import numpy as np

from .tensor import Tensor


def cross_entropy(logits, labels):
    """Mean multiclass cross-entropy from logits, without clipping probabilities."""
    logits = Tensor._as_tensor(logits)
    if len(logits.shape) != 2 or logits.shape[1] < 2:
        raise ValueError("logits must have shape (batch, classes>=2)")
    indexes = np.asarray(labels)
    n, classes = logits.shape
    if (indexes.shape != (n,) or indexes.dtype.kind not in "iu"
            or np.any(indexes < 0) or np.any(indexes >= classes)):
        raise ValueError("invalid class indices")
    indexes = indexes.astype(np.intp, copy=True)
    scores = logits._data
    row = np.arange(n)
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        shifted = scores-scores.max(axis=1, keepdims=True)
        exp = np.exp(shifted)
        total = exp.sum(axis=1, keepdims=True)
        value = (np.log(total[:, 0])-shifted[row, indexes]).mean()
        grad = exp/total
        grad[row, indexes] -= 1
        grad /= n
    return Tensor._op(value, (logits,), lambda g: (grad*g,))


def mean_squared_error(prediction, target):
    prediction = Tensor._as_tensor(prediction)
    target = Tensor._as_tensor(target)
    if prediction.shape != target.shape:
        raise ValueError("MSE requires equal shapes")
    delta = prediction-target
    return (delta*delta).mean()
