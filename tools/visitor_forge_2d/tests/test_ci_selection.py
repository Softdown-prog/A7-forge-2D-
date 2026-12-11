"""Selection policy regression tests, including fail-closed behavior."""
from pathlib import Path
import runpy

import pytest

P = "tools/visitor_forge_2d/"
selector = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ci/select_tests.py"))
select = selector["select"]
groups = selector["GROUPS"]


def touch(root, path):
    p = root / (P + path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.touch()


@pytest.fixture
def repo(tmp_path):
    for group, paths in groups.items():
        if group != "canvas":
            for path in paths:
                touch(tmp_path, path)
    for path in (selector["SELECTOR_TEST"], "src/visitor_forge_2d/effects/projectiles.py",
                 "src/visitor_forge_2d/effects/area_spells.py",
                 "src/visitor_forge_2d/effects/sword_trails.py",
                 "examples/projectile_arrow.json",
                 "examples/volumetric_abyssal_pirate_04.clips.json",
                 "src/visitor_forge_2d/volume_game_scale.py"):
        touch(tmp_path, path)
    return tmp_path


def test_projectile_only(repo):
    result = select([P+"examples/projectile_arrow.json"], repo)
    assert result["mode"] == "focused"
    assert result["browser"] == P+groups["projectiles"][1]
    assert result["unit"].split() == [P+selector["SELECTOR_TEST"], P+groups["projectiles"][0]]


def test_union(repo):
    result = select([P+"src/visitor_forge_2d/effects/area_spells.py",
                     P+"src/visitor_forge_2d/effects/sword_trails.py"], repo)
    assert result["mode"] == "focused"
    assert set(result["browser"].split()) == {P+groups[g][1] for g in ("area", "sword")}


def test_canvas_upstream_and_incomplete_tests(repo):
    touch(repo, "src/visitor_forge_2d/effects/canvas_detail.py")
    path = P+"src/visitor_forge_2d/effects/projectiles.py"
    assert select([path], repo)["mode"] == "full"
    for file in groups["canvas"]:
        touch(repo, file)
    result = select([path], repo)
    assert result["mode"] == "focused"
    assert set(result["browser"].split()) == {P+groups[g][1] for g in ("canvas", "projectiles")}
    assert select([P+"src/visitor_forge_2d/effects/canvas_detail.py"], repo)["browser"] == P+groups["canvas"][1]


@pytest.mark.parametrize("path", [
    "src/visitor_forge_2d/effects/export.py",
    "src/visitor_forge_2d/volume_color_depth.py",
    "src/visitor_forge_2d/volumetric.py",
    "src/visitor_forge_2d/effects/future.py",
    "pyproject.toml",
    "ci/select_tests.py",
    "tests/conftest.py",
])
def test_unknown_and_shared_full(repo, path):
    assert select([P+path], repo)["mode"] == "full"
    assert select([P+"examples/projectile_arrow.json", P+path], repo)["mode"] == "full"


def test_deleted_missing_empty_and_external(repo):
    assert select([], repo)["mode"] == "full"
    assert select(None, repo)["mode"] == "full"
    assert select([".github/workflows/draw_engine_v1.yml"], repo)["mode"] == "full"
    assert select([P+"examples/projectile_shot.json"], repo)["mode"] == "full"
    (repo/(P+groups["projectiles"][1])).unlink()
    assert select([P+"examples/projectile_arrow.json"], repo)["mode"] == "full"
    assert selector["changed_paths"](repo, "0"*40) is None
    assert selector["changed_paths"](repo, "a"*40) is None


def test_v4_clip_recipe_and_regressions(repo):
    recipe = P+"examples/volumetric_abyssal_pirate_04.clips.json"
    result = select([recipe], repo)
    assert result["mode"] == "focused"
    assert result["reason"] == "abyssal_clips,game_scale"
    # Explicit expectations: changing the group cannot silently drop a consumer.
    assert set(result["unit"].split()) == {P+path for path in (
        "tests/test_ci_selection.py",
        "tests/test_volume_abyssal_animation.py",
        "tests/test_volume_abyssal_skin.py",
        "tests/test_volume_foot_contact.py",
        "tests/test_volume_rig_spec.py",
        "tests/test_volume_game_scale.py",
    )}
    assert set(result["browser"].split()) == {P+path for path in (
        "tests_browser/test_volume_abyssal_actions_review.py",
        "tests_browser/test_volume_abyssal_skin_review.py",
        "tests_browser/test_volume_abyssal_walk_review.py",
        "tests_browser/test_volume_game_scale_review.py",
    )}
    for path in groups["abyssal_clips"]:
        assert select([recipe, P+path], repo) == result


def test_v4_clip_union_and_missing_consumer(repo):
    recipe = P+"examples/volumetric_abyssal_pirate_04.clips.json"
    result = select([recipe, P+"examples/projectile_arrow.json"], repo)
    assert result["mode"] == "focused"
    assert set(result["reason"].split(",")) == {"abyssal_clips", "game_scale", "projectiles"}
    assert P+groups["projectiles"][1] in result["browser"].split()
    assert P+"tests_browser/test_volume_abyssal_actions_review.py" in result["browser"].split()
    for path in groups["abyssal_clips"]:
        (repo/(P+path)).unlink()
        assert select([recipe], repo)["mode"] == "full"
        touch(repo, path)
    for path in ("src/visitor_forge_2d/volume_animation.py",
                 "src/visitor_forge_2d/volume_air_phase.py",
                 "examples/volumetric_abyssal_pirate_04.json"):
        touch(repo, path)
        assert select([recipe, P+path], repo)["mode"] == "full"


def test_game_scale_only_and_clip_dependency(repo):
    source=P+"src/visitor_forge_2d/volume_game_scale.py"
    result=select([source],repo)
    assert result["mode"]=="focused"
    assert result["unit"].split()==[P+selector["SELECTOR_TEST"],P+groups["game_scale"][0]]
    assert result["browser"]==P+groups["game_scale"][1]
    (repo/(P+groups["game_scale"][1])).unlink()
    assert select([source],repo)["mode"]=="full"
    assert select([P+"examples/volumetric_abyssal_pirate_04.clips.json"],repo)["mode"]=="full"


@pytest.fixture
def development_repo(repo):
    for module in selector["COMPOSITION_MODULES"]:
        touch(repo, selector["DRAWING"] + module + ".py")
    for name in selector["COMPOSITION_TESTS"]:
        touch(repo, "tests/" + name + ".py")
    return repo


def test_development_composition_with_documentation(development_repo):
    choose = selector["select_development"]
    path = P + selector["DRAWING"] + "experimental_composition.py"
    result = choose([path, "docs/INDEX.md", "docs/FILE_INDEX.md",
                     P + "docs/A7_EXPERIMENTAL_COMPOSITION.md"], development_repo)
    assert result["mode"] == "focused"
    assert result["browser"] == ""
    assert set(result["unit"].split()) == {
        P + selector["SELECTOR_TEST"],
        *(P + "tests/" + name + ".py" for name in selector["COMPOSITION_TESTS"]),
    }


def test_development_new_module_requires_matching_test(development_repo):
    choose = selector["select_development"]
    source = selector["DRAWING"] + "future_adapter.py"
    touch(development_repo, source)
    assert choose([P + source], development_repo)["mode"] == "full"
    touch(development_repo, "tests/test_future_adapter.py")
    result = choose([P + source], development_repo)
    assert result["mode"] == "focused"
    assert P + "tests/test_future_adapter.py" in result["unit"].split()
    (development_repo / (P + "tests/test_primitive_authoring.py")).unlink()
    assert choose([P + source], development_repo)["mode"] == "full"


def test_development_shared_and_deleted_fail_closed(development_repo):
    choose = selector["select_development"]
    assert choose(None, development_repo)["mode"] == "full"
    source = P + selector["DRAWING"] + "component_recovery.py"
    assert choose([source, P + "pyproject.toml"], development_repo)["mode"] == "full"
    touch(development_repo, "src/visitor_forge_2d/core/shape_recipe.py")
    assert choose([source, P + "src/visitor_forge_2d/core/shape_recipe.py"],
                  development_repo)["mode"] == "full"
    (development_repo / source).unlink()
    assert choose([source], development_repo)["mode"] == "full"


def test_development_documentation_and_policy(development_repo):
    choose = selector["select_development"]
    touch(development_repo, "ci/select_tests.py")
    result = choose([P + "ci/select_tests.py", "AGENTS.md"], development_repo)
    assert result["mode"] == "focused"
    assert result["unit"] == P + selector["SELECTOR_TEST"]
    assert choose(["docs/INDEX.md"], development_repo) == result


@pytest.mark.parametrize('relative', [
    'src/visitor_forge_2d/learning/primitive_geometry_training.py',
    'src/visitor_forge_2d/inference/dataset_inference.py',
])
def test_relocated_learning_sources_conservatively_select_full_suite(development_repo, relative):
    touch(development_repo, relative)
    assert selector['select_development']([P + relative], development_repo)['mode'] == 'full'


@pytest.mark.parametrize("relative", [
    "src/visitor_forge_2d/learning/material_learning.py",
    "src/visitor_forge_2d/inference/dataset_bridge.py",
    "asset_catalog/inventory.tsv",
    "asset_catalog/check_inventory.py",
])
def test_cross_domain_changes_keep_full_with_effect_leaf(development_repo, relative):
    touch(development_repo, relative)
    leaf = P + "examples/projectile_arrow.json"
    for paths in ([P + relative], [leaf, P + relative], [P + relative, leaf]):
        result = selector["select_development"](paths, development_repo)
        assert result["mode"] == "full"
        assert result["unit"] == P + "tests"
        assert result["browser"] == P + "tests_browser"
