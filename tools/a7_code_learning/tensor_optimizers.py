"""Transactional SGD/Adam on the CPU Tensor engine; versioned in-memory state."""
from dataclasses import dataclass
import math
import numpy as np

from .tensor_layers import checked_parameters

SCHEMA = "A7_NUMPY_OPTIMIZER_V1"


def _number(value, name, *, lower, upper=None, inclusive=False):
    if (type(value) not in (int,float) or not math.isfinite(value)
            or (value < lower if inclusive else value <= lower)
            or (upper is not None and value >= upper)):
        raise ValueError("invalid "+name)
    return float(value)


@dataclass(frozen=True)
class StepResult:
    step: int
    gradient_norm: float | None  # None if the true norm exceeds float64 range
    clip_factor: float


class Optimizer:
    algorithm = None
    slots = ()

    def __init__(self, parameters, *, lr, max_grad_norm=None, **config):
        self._parameters = checked_parameters(parameters)
        if not self._parameters:
            raise ValueError("optimizer requires parameters")
        self._config = dict(lr=_number(lr,"lr",lower=0), max_grad_norm=(
            None if max_grad_norm is None else _number(max_grad_norm,"max_grad_norm",lower=0)), **config)
        self._steps = 0
        self._state = {name: {slot: np.zeros(p.shape,dtype=np.float64) for slot in self.slots}
                       for name,p in self._parameters.items()}

    @property
    def steps(self):
        return self._steps

    def zero_grad(self):
        # Replacing leaves invalidates stale graphs as well as stale gradients.
        prepared = {name:p._prepare(p.value) for name,p in self._parameters.items()}
        for name,p in self._parameters.items():
            p._replace(prepared[name])

    def _gradients(self):
        gradients = {}
        pass_id = None
        for name,p in self._parameters.items():
            leaf = p.tensor
            g = leaf.grad
            if (g is None or leaf._grad_pass is None or g.shape != p.shape
                    or not np.isfinite(g).all()):
                raise ValueError("missing or invalid gradient for "+name)
            if pass_id is None:
                pass_id = leaf._grad_pass
            elif pass_id is not leaf._grad_pass:
                raise ValueError("gradients must originate from the same backward pass")
            gradients[name] = g
        # Compute a global L2 norm without squaring huge values directly.
        scale = max(float(np.abs(g).max()) for g in gradients.values())
        if not scale:
            return gradients, 0., 1.
        with np.errstate(under="ignore"):
            unit_norm = math.sqrt(sum(float(np.square(g/scale).sum()) for g in gradients.values()))
        norm = scale*unit_norm
        limit = self._config["max_grad_norm"]
        factor = 1. if limit is None else min(1., (limit/scale)/unit_norm)
        if factor < 1.:
            # Equivalent to g * factor, but avoids premature underflow of factor.
            gradients = {name:(g/scale)*(limit/unit_norm) for name,g in gradients.items()}
        return gradients, norm if math.isfinite(norm) else None, factor

    def set_lr(self, value):
        self._config["lr"] = _number(value,"lr",lower=0)

    def step(self, *, weight_decay=0., observe_layers=None):
        decay = self._config["lr"] * _number(weight_decay,"weight_decay",lower=0,inclusive=True)
        if decay >= 1:
            raise ValueError("learning rate times weight decay must be below one")
        gradients,norm,factor = self._gradients()
        if observe_layers is not None:
            observe_layers(gradients)
        proposed, next_state = {}, {}
        # All candidate parameters and optimizer slots are validated before
        # committing any update. Failed steps leave values/slots/counter intact.
        with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
            for name,p in self._parameters.items():
                value,slots = self._candidate(p.value, gradients[name], self._state[name], self._steps+1)
                if decay and len(p.shape) >= 2:
                    value = value - decay*p.value
                if any(a.shape != p.shape or not np.isfinite(a).all() for a in slots.values()):
                    raise FloatingPointError("invalid optimizer slot")
                proposed[name] = p._prepare(value)
                next_state[name] = slots
        for name,p in self._parameters.items():
            p._replace(proposed[name])
        self._state = next_state
        self._steps += 1
        return StepResult(self._steps,norm,factor)

    def _candidate(self, value, gradient, state, step):
        raise NotImplementedError

    def state_dict(self):
        return dict(schema=SCHEMA, algorithm=self.algorithm, config=dict(self._config), step=self._steps,
                    slots={name:{slot:array.tolist() for slot,array in states.items()}
                           for name,states in self._state.items()})

    def load_state_dict(self, state):
        if (not isinstance(state,dict) or set(state) != {"schema","algorithm","config","step","slots"}
                or state["schema"] != SCHEMA or state["algorithm"] != self.algorithm
                or state["config"] != self._config or type(state["step"]) is not int or state["step"] < 0
                or not isinstance(state["slots"],dict) or state["slots"].keys() != self._parameters.keys()):
            raise ValueError("incompatible optimizer state")
        validated = {}
        for name,p in self._parameters.items():
            slots = state["slots"][name]
            if not isinstance(slots,dict) or set(slots) != set(self.slots):
                raise ValueError("optimizer slot names mismatch")
            validated[name] = {}
            for slot,value in slots.items():
                a = p._prepare(value).data
                if (slot == "second" and np.any(a < 0)) or (state["step"] == 0 and np.any(a)):
                    raise ValueError("invalid optimizer moment")
                validated[name][slot] = a
        # Clear gradients on successful restore; never apply a pre-restore graph.
        self.zero_grad()
        self._state = validated
        self._steps = state["step"]


class SGD(Optimizer):
    algorithm = "sgd_momentum"
    slots = ("velocity",)

    def __init__(self, parameters, *, lr, momentum=0., max_grad_norm=None):
        super().__init__(parameters, lr=lr, max_grad_norm=max_grad_norm,
                         momentum=_number(momentum,"momentum",lower=0,upper=1,inclusive=True))

    def _candidate(self, value, gradient, state, step):
        velocity = self._config["momentum"]*state["velocity"]+gradient
        return value-self._config["lr"]*velocity, {"velocity":velocity}


class Adam(Optimizer):
    algorithm = "adam"
    slots = ("first","second")

    def __init__(self, parameters, *, lr, beta1=.9, beta2=.999, epsilon=1e-8, max_grad_norm=None):
        super().__init__(parameters,lr=lr,max_grad_norm=max_grad_norm,
                         beta1=_number(beta1,"beta1",lower=0,upper=1,inclusive=True),
                         beta2=_number(beta2,"beta2",lower=0,upper=1,inclusive=True),
                         epsilon=_number(epsilon,"epsilon",lower=0))

    def _candidate(self, value, gradient, state, step):
        b1,b2 = self._config["beta1"],self._config["beta2"]
        first = b1*state["first"]+(1-b1)*gradient
        second = b2*state["second"]+(1-b2)*np.square(gradient)
        corrected1 = first/(1-b1**step)
        corrected2 = second/(1-b2**step)
        return value-self._config["lr"]*corrected1/(np.sqrt(corrected2)+self._config["epsilon"]), {
            "first":first,"second":second}
