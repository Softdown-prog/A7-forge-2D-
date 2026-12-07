"""Deterministic rigid and optionally skinned hierarchy for volumetric mesh animation.

All pivots are expressed in the bind mesh's coordinates (Z up).
Local rotations use the existing XYZ Euler convention; parent transforms
are composed after child transforms. No renderer or game-specific state.
"""
from dataclasses import dataclass
import math

from .volume_geometry import rotate_xyz
from .volume_skin import SkinChain


@dataclass(frozen=True)
class Joint:
    name: str
    pivot: tuple
    parent: str | None = None


def vec(value):
    if len(value) != 3 or any(type(x) not in (int, float) or not math.isfinite(x) for x in value):
        raise ValueError("Expected three finite numbers")
    return tuple(value)


class Rig:
    def __init__(self, joints, bindings, *, skin_chains=None):
        self.joints = {}
        for joint in joints:
            if not isinstance(joint.name, str) or not joint.name or joint.name in self.joints:
                raise ValueError("Invalid or duplicate joint")
            self.joints[joint.name] = Joint(joint.name, vec(joint.pivot), joint.parent)
        if not self.joints:
            raise ValueError("Empty rig")
        self.bindings = dict(bindings)
        self.chains = {}
        for name in self.joints:
            chain = []
            current = name
            while current is not None:
                if current in chain or current not in self.joints:
                    raise ValueError("Cyclic or unknown joint parent")
                chain.append(current)
                current = self.joints[current].parent
            self.chains[name] = tuple(chain)
        if any(j not in self.joints for j in self.bindings.values()):
            raise ValueError("Unknown binding joint")
        self.skin_chains = {}
        for part, names in (skin_chains or {}).items():
            if part not in self.bindings:
                raise ValueError("Unknown skin part")
            self.skin_chains[part] = SkinChain(names, self.joints, self.bindings[part])

    def pose(self, triangles, rotations=None, translation=(0, 0, 0)):
        """Return new triangles; retain part/material identity and mesh topology."""
        rotations = dict(rotations or {})
        if rotations.keys() - self.joints.keys():
            raise ValueError("Unknown animated joint")
        rotations = {name: vec(v) for name, v in rotations.items()}
        # An explicit zero rotation must be exactly the same as omission.
        # Avoid subtracting and re-adding a pivot, which introduces roundoff.
        rotations = {name: v for name, v in rotations.items() if any(v)}
        offset = vec(translation)
        triangles = list(triangles)
        if {name for name, _, _ in triangles} != self.bindings.keys():
            raise ValueError("Every mesh part must have exactly one binding")
        cache = {}

        def joint_transform(joint, point):
            p = point
            for name in self.chains[joint]:
                if name not in rotations:
                    continue
                pivot = self.joints[name].pivot
                local = tuple(x-y for x, y in zip(p, pivot))
                p = tuple(x+y for x, y in zip(rotate_xyz(local, rotations[name]), pivot))
            return p

        def transform(part, point):
            key = (part, point)
            if key in cache:
                return cache[key]
            skin = self.skin_chains.get(part)
            if skin is None or not rotations:
                p = joint_transform(self.bindings[part], point)
            else:
                weighted = [(joint_transform(joint, point), weight)
                            for joint, weight in skin.weights(point)]
                first = weighted[0][0]
                # Preserve exact rigid/neutral poses, including shared parent motion.
                p = first if all(v == first for v, _ in weighted) else tuple(
                    sum(v[i]*w for v, w in weighted) for i in range(3))
            p = tuple(x+y for x, y in zip(p, offset))
            cache[key] = p
            return p

        return [(part, material, tuple(transform(part, p) for p in vertices))
                for part, material, vertices in triangles]
