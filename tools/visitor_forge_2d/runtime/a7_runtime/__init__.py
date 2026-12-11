"""A7 runtime; preserve public module names across physical source groups."""

from pathlib import Path as _Path

# Like the Forge package, this is a physical source root, not a new public
# namespace. Keep imports and subprocess commands a7_runtime.<module> stable.
__path__.append(str(_Path(__file__).resolve().parent / "neural_core"))
