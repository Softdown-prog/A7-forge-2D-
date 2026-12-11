"""A7 test selection: conservative fallback, opt-in development scope."""
import argparse
import os
from pathlib import Path
import re
import subprocess

PREFIX = "tools/visitor_forge_2d/"
EFFECTS = "src/visitor_forge_2d/effects/"
GROUPS = {
    "projectiles": (
        "tests/test_effect_projectiles.py",
        "tests_browser/test_effect_projectiles.py",
    ),
    "area": (
        "tests/test_effect_area_spells.py",
        "tests_browser/test_effect_area_spells_review.py",
    ),
    "sword": (
        "tests/test_effect_sword_trails.py",
        "tests_browser/test_effect_sword_trails_review.py",
    ),
    "canvas": (
        "tests/test_effect_canvas_detail_contract.py",
        "tests_browser/test_canvas_effect_detail_review.py",
    ),
    "game_scale": (
        "tests/test_volume_game_scale.py",
        "tests_browser/test_volume_game_scale_review.py",
    ),
    # All direct consumers of the V4 clip JSON (including rig parity).
    "abyssal_clips": (
        "tests/test_volume_abyssal_animation.py",
        "tests/test_volume_abyssal_skin.py",
        "tests/test_volume_foot_contact.py",
        "tests/test_volume_rig_spec.py",
        "tests_browser/test_volume_abyssal_actions_review.py",
        "tests_browser/test_volume_abyssal_skin_review.py",
        "tests_browser/test_volume_abyssal_walk_review.py",
    ),
}
SELECTOR_TEST = "tests/test_ci_selection.py"

LEAVES = {
    EFFECTS + "projectiles.py": "projectiles",
    EFFECTS + "area_spells.py": "area",
    EFFECTS + "sword_trails.py": "sword",
    "docs/A7_PROJECTILES.md": "projectiles",
    "docs/A7_AREA_SPELLS.md": "area",
    "docs/A7_SWORD_TRAILS.md": "sword",
    "docs/A7_CANVAS_DETAIL.md": "canvas",
    "examples/volumetric_abyssal_pirate_04.clips.json": "abyssal_clips",
    "src/visitor_forge_2d/volume_game_scale.py": "game_scale",  # historical path
    "src/visitor_forge_2d/geometry_volume/volume_game_scale.py": "game_scale",
}
for group, paths in GROUPS.items():
    for path in paths:
        LEAVES[path] = group
for group, prefix, kinds in (
    ("projectiles", "projectile_", ("arrow", "shot", "orb")),
    ("area", "area_spell_", ("fire", "frost", "arcane")),
    ("sword", "sword_trail_", ("steel", "fire", "energy")),
):
    for kind in kinds:
        LEAVES["examples/" + prefix + kind + ".json"] = group
for name in ("canvas_detail.py", "canvas_common.js", "canvas_arrow.js",
             "canvas_frost.js", "canvas_shot.js", "canvas_orb.js"):
    LEAVES[EFFECTS + name] = "canvas"


def full(reason):
    return {"mode": "full", "unit": PREFIX + "tests",
            "browser": PREFIX + "tests_browser", "reason": reason}


def select(paths, root):
    """Only explicitly mapped leaf files may narrow the suite."""
    if not paths:
        return full("empty or unavailable diff")
    selected = set()
    for path in paths:
        if not path.startswith(PREFIX):
            return full("change outside explicit A7 leaf map")
        group = LEAVES.get(path[len(PREFIX):])
        if group is None or not (root / path).is_file():
            return full("shared, unknown or removed file")
        selected.add(group)

    # Canvas authoring consumes projectile/area recipes and validators.
    # When present, exercise it for upstream changes as well.
    canvas_module = root / (PREFIX + EFFECTS + "canvas_detail.py")
    canvas_tests = [root / (PREFIX + p) for p in GROUPS["canvas"]]
    if canvas_module.is_file() and selected & {"projectiles", "area"}:
        selected.add("canvas")
    if "canvas" in selected and (not canvas_module.is_file() or
                                 not all(p.is_file() for p in canvas_tests)):
        return full("Canvas dependency or tests incomplete")
    # Native-scale review consumes every V4 clip.
    if "abyssal_clips" in selected:
        selected.add("game_scale")
    unit = [PREFIX + SELECTOR_TEST]
    browser = []
    for group in sorted(selected):
        for path in GROUPS[group]:
            if path.startswith("tests_browser/"):
                browser.append(PREFIX + path)
            elif path.startswith("tests/"):
                unit.append(PREFIX + path)
            else:
                return full("invalid test group")
    if not browser or not all((root / p).is_file() for p in unit + browser):
        return full("selected test missing")
    return {"mode": "focused", "unit": " ".join(unit),
            "browser": " ".join(browser), "reason": ",".join(sorted(selected))}


# This policy deliberately excludes browser and packaging jobs from routine
# 2D development. The original selector remains available unchanged.
DRAWING = "src/visitor_forge_2d/drawing_2d/"
REFERENCE = "src/visitor_forge_2d/reference_analysis/"
LEARNING = "src/visitor_forge_2d/learning/"
INFERENCE = "src/visitor_forge_2d/inference/"
COMPOSITION_MODULES = (
    "knowledge_component_review", "knowledge_composition", "knowledge_correction",
    "semantic_composition", "semantic_critique", "semantic_attachments",
    "primitive_authoring", "correction_learning", "material_learning",
    "autonomous_composition", "composition_benchmark", "component_recovery",
    "primitive_optimization", "experimental_composition", "dataset_bridge", "dataset_inference", "dataset_planner", "dataset_object_inference", "dataset_self_critique", "dataset_character_rig", "dataset_anatomy_inference", "dataset_character_appearance", "dataset_character_views", "dataset_character_animation", "dataset_character_motion_review", "terrania_character_preflight", "dataset_character_models", "dataset_character_benchmark", "dataset_character_pilot", "dataset_character_visual_review", "dataset_character_refinement", "dataset_character_qualification", "dataset_directional_review", "dataset_directional_source", "dataset_directional_depth", "dataset_directional_detail", "dataset_directional_finish",
)
COMPOSITION_TESTS = (
    "test_knowledge_component_review", "test_knowledge_composition",
    "test_knowledge_correction", "test_semantic_composition",
    "test_primitive_authoring", "test_correction_learning", "test_material_learning",
    "test_autonomous_composition", "test_composition_benchmark",
    "test_component_recovery", "test_primitive_optimization",
    "test_experimental_composition", "test_dataset_bridge", "test_dataset_inference", "test_dataset_planner", "test_dataset_object_inference", "test_dataset_self_critique", "test_dataset_character_rig", "test_dataset_anatomy_inference", "test_dataset_character_appearance", "test_dataset_character_views", "test_dataset_character_animation", "test_dataset_character_motion_review", "test_terrania_character_preflight", "test_dataset_character_models", "test_dataset_character_benchmark", "test_dataset_character_pilot", "test_dataset_character_visual_review", "test_dataset_character_refinement", "test_dataset_character_qualification", "test_dataset_directional_review", "test_dataset_directional_source", "test_dataset_directional_depth", "test_dataset_directional_detail", "test_dataset_directional_finish",
)
POLICY_FILES = {
    ".github/workflows/draw_engine_v1.yml",
    ".github/workflows/a7-volumetric-browser.yml",
    ".github/workflows/a7-runtime-validation.yml",
    PREFIX + "ci/select_tests.py",
    PREFIX + SELECTOR_TEST,
}


def documentation(path):
    return (path in {"AGENTS.md", "docs/INDEX.md", "docs/FILE_INDEX.md",
                     ".github/workflows/README.md"}
            or (path.startswith(PREFIX) and path.endswith(".md")
                and (path.startswith(PREFIX + "docs/") or path.endswith("/README.md")
                     or path == PREFIX + "README.md")))


def select_development(paths, root):
    """Select direct tests and the related composition contracts on push/PR.

    Unknown, deleted, shared or untested source files still fall back to
    the complete unit suite. Full manual runs are selected by main().
    """
    if not paths:
        return full("empty or unavailable diff")
    code = [path for path in paths if not documentation(path)]
    tests = {PREFIX + SELECTOR_TEST}
    composition = False
    for path in code:
        if not (root / path).is_file():
            return full("removed or missing file")
        if path in POLICY_FILES:
            continue
        if not path.startswith(PREFIX):
            return full("change outside development scope")
        relative = path[len(PREFIX):]
        # Neural and cross-domain adapters can affect shared composition,
        # packaging and validation. Do not narrow by filename alone.
        if relative.startswith((LEARNING, INFERENCE)):
            return full("learning or inference change requires full suite")
        if relative.startswith("asset_catalog/"):
            return full("asset catalog contract requires full suite")
        if re.fullmatch(r"tests/test_[a-zA-Z0-9_]+\.py", relative):
            tests.add(path)
            if Path(relative).stem in COMPOSITION_TESTS:
                composition = True
            continue
        if relative.startswith((DRAWING, REFERENCE)) and re.fullmatch(
                r"[a-zA-Z0-9_]+\.py", Path(relative).name):
            module = Path(relative).stem
            if module in COMPOSITION_MODULES and relative == DRAWING + module + ".py":
                composition = True
                continue
            direct = PREFIX + "tests/test_" + module + ".py"
            # Future modules can join development scope only with real tests.
            # Nested/shared reference modules require full validation.
            if relative == DRAWING + module + ".py" and (root / direct).is_file():
                tests.add(direct)
                composition = True
                continue
        # Retain the original conservative leaf map for effects and other
        # known paths. Never claim focus for unrecognized dependencies.
        legacy = select([p for p in code if p not in POLICY_FILES], root)
        return legacy
    if composition:
        tests.update(PREFIX + "tests/" + name + ".py" for name in COMPOSITION_TESTS)
    if not all((root / path).is_file() for path in tests):
        return full("development contract test missing")
    return {"mode": "focused", "unit": " ".join(sorted(tests)),
            "browser": "", "reason": "development composition contracts" if composition
            else "development direct or policy tests"}


def changed_paths(root, base):
    if not re.fullmatch(r"[0-9a-f]{40}", base or "") or base == "0" * 40:
        return None
    try:
        raw = subprocess.check_output(
            ["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--"],
            cwd=root, stderr=subprocess.PIPE)
        return [p.decode("utf-8") for p in raw.split(b"\0") if p]
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", required=True)
    parser.add_argument("--base", default="")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--development", action="store_true")
    args = parser.parse_args()
    choose = select_development if args.development else select
    result = (choose(changed_paths(args.root, args.base), args.root)
              if args.event in ("push", "pull_request") else full("manual or scheduled full suite"))
    with args.output.open("a", encoding="utf-8") as out:
        for key, value in result.items():
            print(f"{key}={value}", file=out)
    print("A7 selection:", result)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as out:
            print("## A7 test selection", file=out)
            for key, value in result.items():
                print(f"- **{key}:** {value}", file=out)


if __name__ == "__main__":
    main()
