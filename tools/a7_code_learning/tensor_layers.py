"""Reusable CPU layers, immutable graph snapshots and named model parameters."""
import math
import numpy as np

from .tensor import Tensor


def _size(value):
    if type(value) is not int or value < 1:
        raise ValueError("features must be positive integers")
    return value


def initialize(fan_in, fan_out, *, seed, method="glorot_uniform"):
    fan_in, fan_out = _size(fan_in), _size(fan_out)
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    if method == "glorot_uniform":
        limit = math.sqrt(6/(fan_in+fan_out))
    elif method == "he_uniform":
        limit = math.sqrt(6/fan_in)
    else:
        raise ValueError("unknown initializer")
    return np.random.default_rng(seed).uniform(-limit, limit, (fan_in, fan_out))


class Parameter:
    """Persistent parameter identity with a fresh immutable Tensor per update."""
    def __init__(self, value):
        self._tensor = Tensor(value, requires_grad=True)

    @property
    def tensor(self):
        return self._tensor

    @property
    def value(self):
        return self._tensor.data

    @property
    def shape(self):
        return self._tensor.shape

    @property
    def grad(self):
        return self._tensor.grad

    def _prepare(self, value):
        leaf = Tensor(value, requires_grad=True)
        if leaf.shape != self.shape:
            raise ValueError("parameter shape mismatch")
        return leaf

    def _replace(self, leaf):
        # Only called after all candidate leaves have been validated.
        self._tensor = leaf


def checked_parameters(parameters):
    result = dict(parameters)
    if any(not isinstance(name, str) or not name or not isinstance(p, Parameter)
           for name, p in result.items()):
        raise ValueError("invalid named parameters")
    if len({id(p) for p in result.values()}) != len(result):
        raise ValueError("shared parameters not supported in this phase")
    return result


class Module:
    """Explicit parameter registry, no dynamic attribute introspection."""
    def named_parameters(self):
        return {}

    def __call__(self, x, *, training=True):
        if type(training) is not bool:
            raise ValueError("training must be boolean")
        x = Tensor._as_tensor(x)
        if not training and x.requires_grad:
            x = Tensor(x.data)
        return self.forward(x, training=training)

    def forward(self, x, *, training):
        raise NotImplementedError

    def state_dict(self):
        return {name: p.value.tolist() for name,p in checked_parameters(self.named_parameters()).items()}

    def load_state_dict(self, state):
        parameters = checked_parameters(self.named_parameters())
        if not isinstance(state, dict) or state.keys() != parameters.keys():
            raise ValueError("model state keys mismatch")
        prepared = {name: p._prepare(state[name]) for name,p in parameters.items()}
        for name,p in parameters.items():
            p._replace(prepared[name])


class Dense(Module):
    """Rank-2 affine transform with optional bias and explicit initialization."""
    def __init__(self, in_features, out_features, *, seed, initializer="glorot_uniform", bias=True):
        self.in_features, self.out_features = _size(in_features), _size(out_features)
        if type(bias) is not bool:
            raise ValueError("bias must be boolean")
        self.weight = Parameter(initialize(in_features, out_features, seed=seed, method=initializer))
        self.bias = Parameter(np.zeros(out_features)) if bias else None

    def named_parameters(self):
        return {"weight": self.weight, **({"bias": self.bias} if self.bias is not None else {})}

    def forward(self, x, *, training):
        if len(x.shape) != 2 or x.shape[1] != self.in_features:
            raise ValueError("Dense expects (batch, in_features)")
        weight = self.weight.tensor if training else Tensor(self.weight.value)
        result = x @ weight
        if self.bias is not None:
            result = result + (self.bias.tensor if training else Tensor(self.bias.value))
        return result


class ReLU(Module):
    def forward(self, x, *, training):
        return x.relu()


class Tanh(Module):
    def forward(self, x, *, training):
        return x.tanh()


class Sequential(Module):
    def __init__(self, *layers):
        if not layers or any(not isinstance(layer, Module) for layer in layers):
            raise ValueError("Sequential requires modules")
        self.layers = tuple(layers)
        # Validate at construction, and again if queried later.
        self.named_parameters()

    def named_parameters(self):
        return checked_parameters({f"{i}.{name}": p for i,layer in enumerate(self.layers)
                                   for name,p in layer.named_parameters().items()})

    def forward(self, x, *, training):
        for layer in self.layers:
            x = layer(x, training=training)
        return x
