import json
import pytest

from visitor_forge_2d.volume_worker import capabilities, execute, CONTRACT, main


def request(operation="inspect"):
    return {"contract": CONTRACT, "operation": operation, "size": 48,
            "recipe": {"contract": "A7_VOLUMETRIC_V1",
                       "materials": {"wood": [100, 80, 50]},
                       "camera": {"elevation": 28, "span": 5, "target": [0, 0, 1]},
                       "parts": [{"id": "box", "kind": "box", "material": "wood",
                                  "center": [0, 0, 1], "radii": [.5, .5, .5]}]}}


def test_capabilities_and_inspect(tmp_path):
    assert set(capabilities()["operations"]) == {"inspect", "render"}
    job = request()
    result = execute(job, tmp_path)
    assert result == execute(job)
    assert result["triangles"] == 12 and result["parts"] == 1
    assert result["materials"] == ["wood"]
    assert not result["artApproved"] and not result["runtimePromotion"]
    assert list(tmp_path.iterdir()) == []


def test_render_reproducibility(tmp_path):
    job = request("render")
    first = execute(job, tmp_path / "a")
    second = execute(job, tmp_path / "b")
    assert first == second
    assert set(first["views"]) == {"south", "east", "north", "west"}
    assert all(height > 0 for height in first["views"].values())
    assert set(first["files"]) == {"south.png", "east.png", "north.png", "west.png",
                                   "manifest.json", "model.obj", "model.mtl"}
    with pytest.raises(ValueError):
        execute(job, tmp_path / "a")


@pytest.mark.parametrize("changes", [{"operation": "shell"}, {"size": 9999},
                                    {"supersample": True}, {"command": "echo"},
                                    {"recipe": "../secret"}, {"contract": "unknown"}])
def test_reject_invalid(changes):
    with pytest.raises(ValueError):
        execute({**request(), **changes})


def test_cli_discovery(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["volume_worker", "capabilities"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out) == capabilities()


def test_discover_generic_authoring_and_declarative_rig():
    caps = capabilities()
    assert set(caps["designForm"]["contracts"]) == {
        "A7_HUMANOID_FORM_V1", "A7_REGION_FORM_V1"}
    assert caps["designForm"]["genericTemplateOption"] == "--regions"
    assert "declarative" in caps["animationPreview"]["rigAdapters"]
    assert "declarative" in caps["animatedMaskExport"]["rigAdapters"]
