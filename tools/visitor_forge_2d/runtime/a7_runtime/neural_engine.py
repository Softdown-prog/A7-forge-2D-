"""Small dense autoencoder with interchangeable NumPy and standard-library SGD."""
import math
import os
import random
import subprocess
import sys

ENGINE = "a7-dense-sgd-v2"
WIDTHS = (36, 24, 12, 24, 36)
WEIGHT_SHAPES = tuple(s for a, b in zip(WIDTHS, WIDTHS[1:]) for s in ((a,b),(b,)))


def valid_weights(weights):
    def shape(v, dims):
        if not dims:
            return type(v) in (int, float) and math.isfinite(v) and abs(v) <= 1e6
        return isinstance(v, list) and len(v) == dims[0] and all(shape(x,dims[1:]) for x in v)
    return isinstance(weights,list) and len(weights)==8 and all(
        shape(v,d) for v,d in zip(weights,WEIGHT_SHAPES,strict=True))


def valid_backend(cp):
    if "engine" not in cp:
        return cp.get("tensorflow") == "2.21.0" and "backend" not in cp
    return cp["engine"] == ENGINE and cp.get("backend") in ("numpy","python") and "tensorflow" not in cp


def initial_weights(seed):
    rng = random.Random(seed)
    result = []
    for a,b in zip(WIDTHS,WIDTHS[1:]):
        bound = math.sqrt(6/(a+b))
        result.extend([[[rng.uniform(-bound,bound) for _ in range(b)] for _ in range(a)], [0.0]*b])
    return result


def sigmoid(x):
    if x >= 0:
        return 1/(1+math.exp(-x))
    e = math.exp(x)
    return e/(1+e)


class PythonEngine:
    def __init__(self, weights):
        from copy import deepcopy
        self.weights = deepcopy(weights)

    def forward(self, row):
        activations = [row]
        for layer in range(4):
            w,b = self.weights[2*layer:2*layer+2]
            z = [bias+sum(x*v for x,v in zip(activations[-1],col,strict=True))
                 for col,bias in zip(zip(*w),b,strict=True)]
            activations.append([sigmoid(v) if layer==3 else max(0.0,v) for v in z])
        return activations

    def loss(self, rows):
        return sum((p-t)**2 for x in rows for p,t in zip(self.forward(x)[-1],x,strict=True))/(len(rows)*36)

    def gradients(self, rows):
        grads = [[[0.0]*d[1] for _ in range(d[0])] if len(d)==2 else [0.0]*d[0]
                 for d in WEIGHT_SHAPES]
        factor = 2/(len(rows)*36)
        for x in rows:
            act = self.forward(x)
            delta = [factor*(p-t)*p*(1-p) for p,t in zip(act[-1],x,strict=True)]
            for layer in range(3,-1,-1):
                w = self.weights[2*layer]
                gw,gb = grads[2*layer:2*layer+2]
                for j,d in enumerate(delta):
                    gb[j] += d
                    for i,v in enumerate(act[layer]):
                        gw[i][j] += v*d
                if layer:
                    delta = [sum(v*d for v,d in zip(row,delta,strict=True)) if a>0 else 0.0
                             for row,a in zip(w,act[layer],strict=True)]
        return grads

    def step(self, rows, lr):
        grads = self.gradients(rows)
        for layer in range(4):
            w,b = self.weights[2*layer:2*layer+2]
            gw,gb = grads[2*layer:2*layer+2]
            for i,row in enumerate(w):
                for j in range(len(row)):
                    row[j] -= lr*gw[i][j]
            for j in range(len(b)):
                b[j] -= lr*gb[j]
        if not valid_weights(self.weights):
            raise ValueError("Nonfinite or out-of-range weights")

    def export(self):
        return self.weights


class NumpyEngine:
    def __init__(self, weights):
        import numpy as np
        self.np = np
        self.weights = [np.array(v,dtype=np.float64) for v in weights]

    def forward(self, rows):
        np = self.np
        act = [np.asarray(rows,dtype=np.float64)]
        for layer in range(4):
            w,b = self.weights[2*layer:2*layer+2]
            z = act[-1] @ w + b
            if layer == 3:
                # Stable sigmoid without overflowing either branch.
                e = np.exp(-np.abs(z))
                act.append(np.where(z>=0,1/(1+e),e/(1+e)))
            else:
                act.append(np.maximum(z,0))
        return act

    def loss(self, rows):
        act = self.forward(rows)
        return float(self.np.mean((act[-1]-act[0])**2))

    def gradients(self, rows):
        act = self.forward(rows)
        y = act[-1]
        delta = (2/y.size)*(y-act[0])*y*(1-y)
        grads = [None]*8
        for layer in range(3,-1,-1):
            grads[2*layer] = act[layer].T @ delta
            grads[2*layer+1] = delta.sum(axis=0)
            if layer:
                delta = (delta @ self.weights[2*layer].T)*(act[layer]>0)
        return [v.tolist() for v in grads]

    def step(self, rows, lr):
        for w,g in zip(self.weights,self.gradients(rows),strict=True):
            w -= lr*self.np.asarray(g)
        if not valid_weights(self.export()):
            raise ValueError("Nonfinite or out-of-range weights")

    def export(self):
        return [w.tolist() for w in self.weights]


def select_backend():
    requested = os.environ.get("A7_NEURAL_BACKEND","auto")
    if requested not in ("auto","numpy","python"):
        raise ValueError("Unknown neural backend")
    if requested == "python":
        return "python"
    # Native imports may terminate with SIGILL; probe in a disposable child.
    # Do not pass application credentials to this probe.
    env = {k:os.environ[k] for k in ("PATH","PYTHONPATH","LD_LIBRARY_PATH") if k in os.environ}
    env.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    try:
        result = subprocess.run([sys.executable,"-m","a7_runtime.neural_engine","--probe"],
                                env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                timeout=20,check=False)
        if result.returncode == 0:
            return "numpy"
    except (OSError,subprocess.TimeoutExpired):
        pass
    if requested == "numpy":
        raise ValueError("NumPy backend failed compatibility probe")
    return "python"


def make_engine(backend, weights):
    if not valid_weights(weights):
        raise ValueError("Invalid neural weights")
    if backend == "numpy":
        return NumpyEngine(weights)
    if backend == "python":
        return PythonEngine(weights)
    raise ValueError("Unknown neural backend")


if __name__ == "__main__":
    if sys.argv[1:] != ["--probe"]:
        raise SystemExit(2)
    engine = NumpyEngine(initial_weights(729))
    rows = [[1.0]+[0.0]*35]*8
    engine.step(rows,.05)
    if not math.isfinite(engine.loss(rows)):
        raise SystemExit(1)
