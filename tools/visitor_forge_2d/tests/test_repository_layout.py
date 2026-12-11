"""Physical grouping must preserve stable imports and the portable package."""
from importlib.util import find_spec
from pathlib import Path
import runpy

import visitor_forge_2d


def test_all_grouped_modules_resolve_at_their_canonical_public_names():
    root = Path(visitor_forge_2d.__file__).resolve().parent
    seen = set()
    for group in visitor_forge_2d._TOOL_DIRECTORIES:
        directory = root / group
        assert (directory / "README.md").is_file()
        modules = list(directory.glob("*.py"))
        assert modules
        for path in modules:
            assert path.stem not in seen
            seen.add(path.stem)
            assert not (root / path.name).exists()
            spec = find_spec("visitor_forge_2d." + path.stem)
            assert spec is not None
            assert Path(spec.origin).resolve() == path.resolve()
    assert set(p.name for p in root.glob("*.py")) == {"__init__.py","__main__.py","cli.py"}


def test_relocated_game_scale_remains_selectable():
    forge = Path(__file__).resolve().parents[1]
    repo = forge.parents[1]
    selector = runpy.run_path(str(forge / "ci/select_tests.py"))
    path = "tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_game_scale.py"
    result = selector["select"]([path],repo)
    assert result["mode"] == "focused"
    assert result["reason"] == "game_scale"


def test_learning_and_inference_have_separate_physical_roots():
    root = Path(visitor_forge_2d.__file__).resolve().parent
    expected = {
        "learning": {"arch_composition_training", "correction_learning", "material_learning", "foundation_geometry_training", "organic_geometry_training", "organic_surface_training", "primitive_geometry_training", "organic_training_campaign"},
        "inference": {"dataset_inference", "dataset_anatomy_inference", "dataset_object_inference", "dataset_character_models", "dataset_bridge", "dataset_planner", "dataset_self_critique"},
    }
    for group, modules in expected.items():
        assert group in visitor_forge_2d._TOOL_DIRECTORIES
        assert modules <= {path.stem for path in (root / group).glob('*.py')}
        for module in modules:
            assert not (root / 'drawing_2d' / (module + '.py')).exists()
            assert Path(find_spec('visitor_forge_2d.' + module).origin).resolve() == (root / group / (module + '.py')).resolve()
