"""A7 entry point: frame packaging and LHS-only 2D compatibility."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core.shape_recipe import export_palette_family, export_shape_recipe
from .animation import package_animation


def command_draw_recipe(args: argparse.Namespace) -> int:
    if args.all_variants:
        if not args.palette:
            raise ValueError("--all-variants requires --palette")
        result = export_palette_family(Path(args.recipe), Path(args.output), Path(args.palette))
    else:
        result = export_shape_recipe(Path(args.recipe), Path(args.output),
                                     palette_path=Path(args.palette) if args.palette else None,
                                     variant=args.variant, seed=args.seed)
    print(json.dumps({"status": "ok", **result}, indent=2))
    return 0


def command_pack_animation(args: argparse.Namespace) -> int:
    result = package_animation(Path(args.recipe), Path(args.output))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="A7 Asset Forge: use volume_worker, volumetric, volume_design_form, "
                    "volume_recipe_catalog and volume_walk_preview for volumetric authorship. "
                    "The draw-recipe command is retained for Lan House Simulator compatibility."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    draw = subparsers.add_parser("draw-recipe", help="draw a layered 2D prop from a JSON shape recipe")
    draw.add_argument("--recipe", required=True, help="CH_2D_SHAPE_RECIPE_V1 JSON file")
    draw.add_argument("--output", required=True, help="Output directory for PNG and metadata")
    draw.add_argument("--palette", help="Optional CH_2D_PALETTE_V1 colors shared across recipes")
    draw_variant = draw.add_mutually_exclusive_group()
    draw_variant.add_argument("--variant", help="Named palette variant")
    draw_variant.add_argument("--seed", type=int, help="Deterministically select a palette variant")
    draw_variant.add_argument("--all-variants", action="store_true", help="Render all colorways and one gameplay-size board")
    draw.set_defaults(func=command_draw_recipe)

    animation = subparsers.add_parser(
        "pack-animation",
        help="validate Forge 2D frames and export spritesheet, manifest and GIF preview",
    )
    animation.add_argument("--recipe", required=True, help="A7_FORGE_2D_ANIMATION_V1 JSON file")
    animation.add_argument("--output", required=True, help="Output directory")
    animation.set_defaults(func=command_pack_animation)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
