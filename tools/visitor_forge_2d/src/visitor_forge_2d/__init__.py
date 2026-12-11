"""City Horizon Visitor Forge 2D.

The package is intentionally independent from the game runtime.  It produces
RGBA sprites plus metadata; runtime promotion happens only after visual gates.
"""

FORGE_CONTRACT_VERSION = "CH_VISITOR_FORGE_2D_V1"

__all__ = ["FORGE_CONTRACT_VERSION"]

# Physical tool folders are source-search roots, not separate public packages.
# Preserve the historical visitor_forge_2d.<module> imports and python -m
# entrypoints, including relative imports, without duplicating implementations.
from pathlib import Path as _Path

_TOOL_DIRECTORIES = ["drawing_2d","learning","inference","geometry_volume","materials_masks","motion_rig","reference_analysis","project_tools","worker_tools"]
_package_root = _Path(__file__).resolve().parent
for _directory in _TOOL_DIRECTORIES:
    __path__.append(str(_package_root / _directory))
