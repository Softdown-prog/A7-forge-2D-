"""Shared alpha-safe image post-processing."""
from __future__ import annotations

from PIL import Image


def alpha_safe_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize RGBA through Pillow's premultiplied-alpha mode when available.

    The Visitor Forge treats halo prevention as part of the export contract, not
    as a cleanup step to perform after assets have already been produced.
    """
    rgba = image.convert("RGBA")
    try:
        premultiplied = rgba.convert("RGBa")
        resized = premultiplied.resize(size, Image.Resampling.LANCZOS)
        return resized.convert("RGBA")
    except (ValueError, OSError):
        return rgba.resize(size, Image.Resampling.LANCZOS)
