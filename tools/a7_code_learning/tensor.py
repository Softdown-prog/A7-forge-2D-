"""Small CPU reverse-mode autodiff core. NumPy only, real float64, eager DAG."""
import numpy as np


def _array(value):
    raw = np.asarray(value)
    if raw.dtype.kind not in "iuf" or not raw.size:
        raise ValueError("expected nonempty real numeric tensor")
    data = np.array(raw, dtype=np.float64, copy=True)
    if not np.isfinite(data).all():
        raise ValueError("non-finite tensor")
    data.setflags(write=False)
    return data


def _sum_to_shape(gradient, shape):
    """Reverse NumPy broadcasting, including scalar and leading dimensions."""
    while gradient.ndim > len(shape):
        gradient = gradient.sum(axis=0)
    for axis, size in enumerate(shape):
        if size == 1 and gradient.shape[axis] != 1:
            gradient = gradient.sum(axis=axis, keepdims=True)
    return gradient.reshape(shape)


class Tensor:
    """Immutable values, per-backward gradients, no global tape or device state."""
    __array_priority__ = 1000
    __slots__ = ("_data", "_requires_grad", "_grad", "_grad_pass", "_parents", "_vjp")

    def __init__(self, value, *, requires_grad=False):
        if type(requires_grad) is not bool:
            raise ValueError("requires_grad must be boolean")
        self._data = _array(value)
        self._requires_grad = requires_grad
        self._grad = None
        self._grad_pass = None
        self._parents = ()
        self._vjp = None

    @property
    def data(self):
        # Copy so caller writes cannot invalidate saved forward values.
        return self._data.copy()

    @property
    def shape(self):
        return self._data.shape

    @property
    def requires_grad(self):
        return self._requires_grad

    @property
    def grad(self):
        return None if self._grad is None else self._grad.copy()

    @staticmethod
    def _as_tensor(value):
        return value if isinstance(value, Tensor) else Tensor(value)

    @classmethod
    def _op(cls, value, parents, vjp):
        out = cls(value, requires_grad=any(p.requires_grad for p in parents))
        if out.requires_grad:
            out._parents = tuple(parents)
            out._vjp = vjp
        return out

    def _binary(self, other, forward, vjp):
        other = self._as_tensor(other)
        a, b = self._data, other._data
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            value = forward(a, b)

        def backward(g):
            ga, gb = vjp(g, a, b)
            return (_sum_to_shape(ga, a.shape), _sum_to_shape(gb, b.shape))
        return self._op(value, (self, other), backward)

    def __add__(self, other):
        return self._binary(other, np.add, lambda g, a, b: (g, g))

    __radd__ = __add__

    def __sub__(self, other):
        return self._binary(other, np.subtract, lambda g, a, b: (g, -g))

    def __rsub__(self, other):
        return self._as_tensor(other) - self

    def __mul__(self, other):
        return self._binary(other, np.multiply, lambda g, a, b: (g*b, g*a))

    __rmul__ = __mul__

    def __truediv__(self, other):
        return self._binary(other, np.divide, lambda g, a, b: (g/b, -(g/b)*(a/b)))

    def __rtruediv__(self, other):
        return self._as_tensor(other) / self

    def __neg__(self):
        return self._op(-self._data, (self,), lambda g: (-g,))

    def __matmul__(self, other):
        other = self._as_tensor(other)
        a, b = self._data, other._data
        if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[0]:
            raise ValueError("matmul requires compatible rank-2 tensors")
        with np.errstate(over="raise", invalid="raise"):
            value = a @ b
        return self._op(value, (self, other), lambda g: (g @ b.T, a.T @ g))

    def __rmatmul__(self, other):
        return self._as_tensor(other) @ self

    def tanh(self):
        value = np.tanh(self._data)
        return self._op(value, (self,), lambda g: (g*(1-value*value),))

    def relu(self):
        value = np.maximum(self._data, 0)
        return self._op(value, (self,), lambda g: (g*(self._data > 0),))

    def reshape(self, *shape):
        return self._op(self._data.reshape(*shape), (self,), lambda g: (g.reshape(self.shape),))

    @property
    def T(self):
        if self._data.ndim != 2:
            raise ValueError("transpose requires rank-2 tensor")
        return self._op(self._data.T, (self,), lambda g: (g.T,))

    def _axes(self, axis):
        if axis is None:
            return tuple(range(self._data.ndim))
        axes = (axis,) if type(axis) is int else axis
        if not isinstance(axes, tuple) or any(type(a) is not int for a in axes):
            raise ValueError("axis must be int, tuple of ints or None")
        ndim = self._data.ndim
        if any(not -ndim <= a < ndim for a in axes):
            raise ValueError("axis out of range")
        normal = tuple(a % ndim for a in axes)
        if len(normal) != len(set(normal)):
            raise ValueError("duplicate axis")
        return tuple(sorted(normal))

    def sum(self, axis=None, keepdims=False):
        axes = self._axes(axis)
        if type(keepdims) is not bool:
            raise ValueError("keepdims must be boolean")
        with np.errstate(over="raise", invalid="raise"):
            value = self._data.sum(axis=axes, keepdims=keepdims)

        def backward(g):
            if not keepdims:
                for axis in axes:
                    g = np.expand_dims(g, axis)
            return (np.broadcast_to(g, self.shape),)
        return self._op(value, (self,), backward)

    def mean(self, axis=None, keepdims=False):
        axes = self._axes(axis)
        count = 1
        for a in axes:
            count *= self.shape[a]
        return self.sum(axes, keepdims) / count

    def backward(self, gradient=None):
        """Reverse this DAG. Publish fresh grads only after a complete finite pass.

        A non-scalar output requires an explicit seed of identical shape.
        Shared parents accumulate within a pass; repeated passes replace grads
        rather than accumulating stale state across different objectives.
        """
        if not self.requires_grad:
            raise ValueError("no differentiable graph")
        if gradient is None:
            if self.shape != ():
                raise ValueError("non-scalar output requires gradient seed")
            seed = np.array(1., dtype=np.float64)
        else:
            seed = _array(gradient)
            if seed.shape != self.shape:
                raise ValueError("gradient seed shape mismatch")

        # Iterative postorder; shared nodes visited once, no recursion depth
        # dependence. Parents are immutable and can only precede their result.
        order, seen = [], set()
        stack = [(self, False)]
        while stack:
            node, expanded = stack.pop()
            if expanded:
                order.append(node)
                continue
            if node in seen:
                continue
            seen.add(node)
            stack.append((node, True))
            stack.extend((p, False) for p in node._parents if p.requires_grad)

        pending = {self: seed}
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            for node in reversed(order):
                g = pending[node]
                if g.shape != node.shape or not np.isfinite(g).all():
                    raise FloatingPointError("invalid gradient")
                if node._vjp is None:
                    continue
                parts = node._vjp(g)
                if len(parts) != len(node._parents):
                    raise RuntimeError("invalid VJP arity")
                for parent, part in zip(node._parents, parts):
                    if not parent.requires_grad:
                        continue
                    part = np.asarray(part, dtype=np.float64)
                    if part.shape != parent.shape or not np.isfinite(part).all():
                        raise FloatingPointError("invalid parent gradient")
                    pending[parent] = pending[parent]+part if parent in pending else part
        # Nothing is committed on numerical or shape failure.
        # All gradients from one successful pass carry the same identity.
        # Optimizers can reject mixing gradients from unrelated objectives.
        prepared = [np.array(pending[node], copy=True) for node in order]
        pass_id = object()
        for node, grad in zip(order, prepared):
            node._grad = grad
            node._grad_pass = pass_id
