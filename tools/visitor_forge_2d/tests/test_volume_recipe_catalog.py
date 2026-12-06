import json

import pytest

from visitor_forge_2d.volume_recipe_catalog import load, main, save, search
from visitor_forge_2d.volume_worker import CONTRACT, execute


def recipe():
    return {"contract": "A7_VOLUMETRIC_V1",
            "materials": {"wood": [100, 80, 50]},
            "camera": {"elevation": 28, "span": 5, "target": [0, 0, 1]},
            "parts": [{"id": "box", "kind": "box", "material": "wood",
                       "center": [0, 0, 1], "radii": [.5, .5, .5]}]}


def store(root, value=None, **changes):
    options = {"title": "Árvore piloto", "engine_ref": "engine-commit",
               "tags": ["natureza", "madeira"]}
    return save(root, "tree-01", recipe() if value is None else value, **{**options, **changes})


def test_history_search_and_reuse(tmp_path):
    first = store(tmp_path)
    assert first == store(tmp_path)
    original = recipe()
    modified = recipe()
    modified["parts"][0]["radii"][0] = .75
    second = store(tmp_path, modified, parent=first["version"])
    assert first["version"] != second["version"]
    assert second["parent"] == first["version"]
    assert load(tmp_path, "tree-01", first["version"])["recipe"] == original
    assert len(search(tmp_path, "ÁRVORE madeira")) == 2
    assert search(tmp_path, "pirata") == []
    assert len(search(tmp_path, asset_id="tree-01")) == 2
    loaded = load(tmp_path, "tree-01", second["version"])
    job = {"contract": CONTRACT, "operation": "inspect", "recipe": loaded["recipe"]}
    assert execute(job) == loaded["validation"]
    assert loaded["validation"]["artApproved"] is False


def test_reject_invalid_and_unrelated_revisions(tmp_path):
    with pytest.raises(ValueError):
        save(tmp_path, "../escape", recipe(), title="bad", engine_ref="ref")
    with pytest.raises((ValueError, KeyError)):
        store(tmp_path, {})
    assert search(tmp_path) == []
    first = store(tmp_path)
    modified = recipe()
    modified["parts"][0]["radii"][0] = .9
    with pytest.raises(ValueError):
        store(tmp_path, modified)
    with pytest.raises(FileNotFoundError):
        store(tmp_path, modified, parent="0" * 64)
    assert len(search(tmp_path)) == 1
    path = tmp_path / "tree-01" / (first["version"] + ".json")
    data = json.loads(path.read_text(encoding="utf-8"))
    data["title"] = "tampered"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="integrity"):
        load(tmp_path, "tree-01", first["version"])


def test_cli_roundtrip(tmp_path, monkeypatch, capsys):
    source = tmp_path / "source.json"
    source.write_text(json.dumps(recipe()), encoding="utf-8")
    base = ["volume_recipe_catalog", "--catalog", str(tmp_path / "catalog")]
    monkeypatch.setattr("sys.argv", base + ["save", "--asset", "tree-01",
                        "--recipe", str(source), "--title", "Tree", "--engine-ref", "ref"])
    assert main() == 0
    first = json.loads(capsys.readouterr().out)
    monkeypatch.setattr("sys.argv", base + ["show", "--asset", "tree-01",
                        "--version", first["version"], "--recipe-only"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out) == recipe()
    monkeypatch.setattr("sys.argv", base + ["history", "--asset", "tree-01"])
    assert main() == 0
    assert len(json.loads(capsys.readouterr().out)) == 1
