"""V4-specific rigid-part rig, isolated from the existing skeleton pilot."""
from .volume_pirate_walk import pirate_rig
from .volume_rig import Joint, Rig


def abyssal_rig(recipe, triangles):
    if recipe.get("assetId") != "volumetric_abyssal_pirate_04":
        raise ValueError("Expected abyssal V4 recipe")
    parts={part["id"]:part for part in recipe["parts"]}
    base=pirate_rig(triangles)
    if parts.keys()!=base.bindings.keys():
        raise ValueError("Recipe and mesh part IDs differ")
    joints=list(base.joints.values())
    bindings=dict(base.bindings)
    for i in range(6):
        name=f"tentacle_{i}"
        part=parts[name]
        if part["kind"]!="tube":
            raise ValueError("Expected tubular tentacle")
        joints.append(Joint(name, tuple(part["points"][0]), "head"))
        bindings[name]=name
    for name in parts:
        if name.startswith(("brow_", "cheek_", "hat_back_")) or name=="hat_badge":
            bindings[name]="head"
        elif name.startswith(("scale_r_", "abyss_spot_")):
            bindings[name]="elbow_r"
        elif name=="blade_patina":
            bindings[name]="wrist_r"
        elif name.startswith(("front_tail_", "coat_wear_", "hem_wear_")):
            bindings[name]="tail_"+name[-1]
    return Rig(joints, bindings)
