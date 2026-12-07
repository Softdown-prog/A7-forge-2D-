"""Declarative rigid rigs embedded in a volumetric recipe; no asset naming rules."""
from .volume_rig import Joint, Rig
from .volume_validation import array, fields, identifier, obj, vector, fail

CONTRACT = "A7_VOLUME_RIG_V1"


def compile_rig(spec, part_ids=None):
    data = fields(spec, "rig", {"contract", "joints", "bindings"}, {"skinChains"})
    if data["contract"] != CONTRACT:
        fail("rig.contract", "Unsupported rig contract")
    joints = []
    for i, item in enumerate(array(data["joints"], "rig.joints", 1, 256)):
        path = f"rig.joints[{i}]"
        item = fields(item, path, {"name", "pivot", "parent"}, set())
        identifier(item["name"], path+".name")
        vector(item["pivot"], path+".pivot", -20, 20)
        if item["parent"] is not None:
            identifier(item["parent"], path+".parent")
        joints.append(Joint(item["name"], tuple(item["pivot"]), item["parent"]))
    bindings = obj(data["bindings"], "rig.bindings")
    if not 1 <= len(bindings) <= 256:
        fail("rig.bindings", "Expected 1..256 part bindings")
    for part, joint in bindings.items():
        identifier(part, "rig.bindings.part")
        identifier(joint, "rig.bindings."+part)
    if part_ids is not None and set(bindings) != set(part_ids):
        fail("rig.bindings", "Every recipe part must have exactly one binding")
    skins = obj(data.get("skinChains", {}), "rig.skinChains")
    if len(skins) > len(bindings):
        fail("rig.skinChains", "Too many skin chains")
    for part, chain in skins.items():
        identifier(part, "rig.skinChains.part")
        for i, joint in enumerate(array(chain, "rig.skinChains."+part, 2, 64)):
            identifier(joint, f"rig.skinChains.{part}[{i}]")
    try:
        return Rig(joints, bindings, skin_chains=skins)
    except ValueError as error:
        fail("rig", str(error))
