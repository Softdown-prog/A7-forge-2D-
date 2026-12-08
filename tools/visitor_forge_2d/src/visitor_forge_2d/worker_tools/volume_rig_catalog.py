"""Shared recipe rig selection for animation consumers."""
from .volume_abyssal_rig import abyssal_rig
from .volume_pirate_walk import pirate_rig
from .volume_rig_spec import compile_rig

RIG_FACTORIES = {"volumetric_abyssal_pirate_04": abyssal_rig}


def rig_for_recipe(recipe, triangles):
    if "rig" in recipe:
        return compile_rig(recipe["rig"], {name for name, _, _ in triangles})
    factory = RIG_FACTORIES.get(recipe.get("assetId"))
    return factory(recipe, triangles) if factory else pirate_rig(triangles)
