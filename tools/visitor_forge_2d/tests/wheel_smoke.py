"""Smoke the installed wheel outside the checkout, with real volume and LHS recipes."""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--wheel-dir", type=Path, required=True)
    parser.add_argument("--recipe", type=Path, required=True)
    parser.add_argument("--lhs-recipe", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    wheels = list(args.wheel_dir.glob("*.whl"))
    assert len(wheels) == 1
    with ZipFile(wheels[0]) as archive:
        names = archive.namelist()
        assert not any("/brush_library/" in n or "/component_library/" in n for n in names)
        assert any(n.endswith("third_party/libmypaint/NOTICE.txt") for n in names)
        assert any(n.endswith("reference_analysis/semantic_knowledge.sql") for n in names)
        assert any(n.endswith("reference_analysis/knowledge_services.sql") for n in names)
        for path in ("learning/arch_composition_training.py", "learning/correction_learning.py", "learning/material_learning.py", "learning/foundation_geometry_training.py", "learning/organic_geometry_training.py", "learning/organic_surface_training.py", "learning/primitive_geometry_training.py", "learning/organic_training_campaign.py", "inference/dataset_inference.py", "inference/dataset_anatomy_inference.py", "inference/dataset_object_inference.py", "inference/dataset_character_models.py", "inference/dataset_bridge.py", "inference/dataset_planner.py", "inference/dataset_self_critique.py"):
            assert "visitor_forge_2d/" + path in names, path
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "installed"
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps", "--target",
                        str(target), str(wheels[0].resolve())], check=True)
        code = r"""import json,sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import visitor_forge_2d
import importlib.util
for group in visitor_forge_2d._TOOL_DIRECTORIES:
    modules = sorted((Path(visitor_forge_2d.__file__).parent/group).glob("*.py"))
    assert modules, group
    for module in modules:
        spec = importlib.util.find_spec("visitor_forge_2d." + module.stem)
        assert spec and Path(spec.origin).resolve() == module.resolve(), module
from visitor_forge_2d.knowledge_correction import CONTRACT as CORRECTION_CONTRACT
assert CORRECTION_CONTRACT == 'A7_CORRECTION_V1'
from visitor_forge_2d.knowledge_composition import REQUEST as COMPOSITION_REQUEST
assert COMPOSITION_REQUEST == 'A7_COMPOSITION_REQUEST_V1'
from visitor_forge_2d.reference_recognition import DIM as SHAPE_DIM
assert SHAPE_DIM == 36
from visitor_forge_2d.knowledge_import import CONTRACT as IMPORT_CONTRACT
assert IMPORT_CONTRACT == 'A7_KNOWLEDGE_IMPORT_V1'
from visitor_forge_2d.knowledge_services import object_key
assert object_key('terrania','a'*64).endswith('/aa/'+'a'*64)
from visitor_forge_2d.semantic_knowledge import vector, DIM
assert len(vector('chapéu dourado')) == DIM
from visitor_forge_2d.volume_worker import CONTRACT, execute
from visitor_forge_2d.core.shape_recipe import export_shape_recipe
from PIL import Image
assert Path(visitor_forge_2d.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve())
recipe = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out = Path(sys.argv[4])
result = execute({"contract": CONTRACT, "operation": "render", "recipe": recipe, "size": 48}, out/"volume")
assert set(result["views"]) == {"south", "east", "north", "west"}
assert all(v > 0 for v in result["views"].values())
assert not result["artApproved"]
legacy = export_shape_recipe(Path(sys.argv[3]), out/"lhs")
with Image.open(legacy["png"]) as image:
    assert image.size == (128,160) and image.mode == "RGBA"
    assert image.getchannel("A").getbbox()
assert json.loads(Path(legacy["metadata"]).read_text())["runtimePromotion"] is False
"""
        subprocess.run([sys.executable, "-I", "-c", code, str(target), str(args.recipe.resolve()),
                        str(args.lhs_recipe.resolve()), str(args.output.resolve())],
                       cwd=directory, check=True)


if __name__ == "__main__":
    main()
