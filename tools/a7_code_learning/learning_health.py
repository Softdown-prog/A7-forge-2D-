"""Constant-memory optimizer telemetry shared by the CPU trainers."""
import math
import numpy as np


class GradientHealth:
    def __init__(self):
        self.steps = self.clipped = self.zero = self.overflow = 0
        self.max_norm = 0.
        self.mean_norm = 0.
        self.finite_norms = 0
        self.layers = {}

    def observe_layers(self, gradients):
        # Input is the actual gradient passed to Adam after global clipping.
        norms = {}
        for name,gradient in gradients.items():
            parts = name.split(".")
            group = ".".join(parts[:2]) if parts[0]=="blocks" else parts[0]
            norms[group] = math.hypot(norms.get(group,0.),float(np.linalg.norm(gradient)))
        for group,norm in norms.items():
            item = self.layers.setdefault(group,dict(updates=0,zero_updates=0,mean=0.,maximum=0.))
            item["updates"] += 1
            item["zero_updates"] += int(norm==0)
            item["mean"] += (norm-item["mean"])/item["updates"]
            item["maximum"] = max(norm,item["maximum"])

    def observe(self, result):
        self.steps += 1
        self.clipped += int(result.clip_factor < 1.)
        norm = result.gradient_norm
        if norm is None or not math.isfinite(norm):
            self.overflow += 1
        else:
            self.zero += int(norm == 0.)
            self.max_norm = max(self.max_norm,norm)
            self.finite_norms += 1
            self.mean_norm += (norm-self.mean_norm)/self.finite_norms

    def report(self):
        return dict(layer_norms_after_clipping=self.layers,updates=self.steps,clipped_updates=self.clipped,zero_gradient_updates=self.zero,
                    unrepresentable_norm_updates=self.overflow,
                    max_finite_gradient_norm=self.max_norm if self.finite_norms else None,
                    mean_finite_gradient_norm=self.mean_norm if self.finite_norms else None)
