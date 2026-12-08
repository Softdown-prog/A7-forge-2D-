"""Conservative A7 test selection. Unknown/shared changes always run everything."""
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
    args = parser.parse_args()
    result = (select(changed_paths(args.root, args.base), args.root)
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
