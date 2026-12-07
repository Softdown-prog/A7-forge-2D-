"""Pirate pilot: bind the existing volumetric mesh to a procedural walk."""
import math

from .volume_rig import Joint, Rig
from .volumetric import mesh


def pirate_rig(triangles):
    joints = [Joint("root", (0, 0, 1.26)), Joint("torso", (0, 0, 1.26), "root"),
              Joint("head", (0, 0, 2.35), "torso")]
    bindings = {}
    head = {"skull", "jaw", "nose", "crown", "brim", "hat_trim", "bandana"}
    names = {name for name, _, _ in triangles}
    articulated = any(name.startswith("shin_") for name in names)
    if articulated and not {"shin_r", "shin_l", "knee_r", "knee_l", "sole_r", "sole_l"} <= names:
        raise ValueError("Articulated pirate requires both knees, shins and soles")
    for side, x in (("r", -1), ("l", 1)):
        joints.extend([
            Joint("shoulder_"+side, (x*.49, 0, 2.24), "torso"),
            Joint("elbow_"+side, (x*.60, 0, 1.80), "shoulder_"+side),
            Joint("wrist_"+side, (x*.65, -.03, 1.30), "elbow_"+side),
            Joint("hip_"+side, (x*.23, 0, 1.23), "root"),
            Joint("ankle_"+side, (x*.23, 0, .34), ("knee_" if articulated else "hip_")+side),
            Joint("tail_"+side, (x*.26, .27, 1.40), "root"),
        ])
        if articulated:
            joints.append(Joint("knee_"+side, (x*.23, 0, .79), "hip_"+side))
    for name in names:
        joint = "torso"
        if name in head or name.startswith(("socket_", "eye_", "hat_wing_", "hat_edge_", "tooth")):
            joint = "head"
        elif name in {"blade", "guard", "hilt", "sabre_edge"}:
            joint = "wrist_r"
        elif name in {"sash", "belt", "buckle", "pelvis"}:
            joint = "root"
        else:
            for side in ("r", "l"):
                mapping = {"sleeve": "shoulder", "arm": "elbow", "hand": "wrist",
                           "leg": "hip", "boot": "ankle", "tail": "tail",
                           "elbow": "elbow", "wrist_cuff": "wrist",
                           "sole": "ankle", "boot_cuff": "ankle", "boot_buckle": "ankle"}
                if articulated:
                    mapping.update({"knee": "knee", "shin": "knee"})
                if name.startswith("finger_"+side+"_"):
                    joint = "wrist_"+side
                for part, target in mapping.items():
                    if name == part+"_"+side:
                        joint = target+"_"+side
        bindings[name] = joint
    return Rig(joints, bindings)


def walk_pose(phase):
    """Normalized phase; a full turn repeats exactly at phase 1."""
    if type(phase) not in (int, float) or not math.isfinite(phase):
        raise ValueError("Expected finite animation phase")
    angle = math.tau*(phase % 1)
    swing = math.sin(angle)
    rotations = {"torso": (0, 0, 3*swing), "head": (0, 0, -2*swing)}
    for side, sign in (("r", 1), ("l", -1)):
        s = swing*sign
        rotations.update({
            "hip_"+side: (20*s, 0, 0),
            "ankle_"+side: (-8*s, 0, 0),
            "shoulder_"+side: (-12*s, 0, 0),
            "elbow_"+side: (7*max(0, -s), 0, 0),
            "tail_"+side: (5*s, 0, 0),
        })
    return rotations, (0, 0, .035*(1-math.cos(2*angle)))


def walk_frames(recipe, count=8):
    """Generate one in-place cycle from one mesh; no repeated end frame."""
    if type(count) is not int or not 4 <= count <= 32:
        raise ValueError("Expected 4..32 frames")
    triangles = mesh(recipe)
    rig = pirate_rig(triangles)
    for index in range(count):
        rotations, offset = walk_pose(index/count)
        if "knee_r" not in rig.joints:
            yield rig.pose(triangles, rotations, offset)
            continue
        # Flex the advancing leg; compensate the ankle so the boot does not
        # inherit the whole knee angle. The other leg supports the body.
        for side in ("r", "l"):
            hip = rotations["hip_"+side][0]
            knee = 26*max(0, -hip/20)
            rotations["knee_"+side] = (knee, 0, 0)
            ankle = rotations["ankle_"+side][0]
            rotations["ankle_"+side] = (ankle-knee, 0, 0)
        posed = rig.pose(triangles, rotations, offset)
        ground = min(p[2] for name, _, vertices in posed
                     if name.startswith(("sole_", "boot_")) for p in vertices)
        # Ground height only, not horizontal foot locking or full IK.
        yield [(name, material, tuple((x, y, z-ground) for x, y, z in vertices))
               for name, material, vertices in posed]
