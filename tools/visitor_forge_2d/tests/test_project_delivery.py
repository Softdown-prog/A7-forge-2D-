import hashlib
import json

from PIL import Image
import pytest

from visitor_forge_2d.project_contract import fingerprint
from visitor_forge_2d.project_delivery import package


def fixture(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    directions = ["south", "east", "north", "west"]
    profile = {"id": "test", "export": {"directions": directions}}
    request = {"contract": "A7_PROJECT_RENDER_V1", "projectId": "test",
               "jobId": "job", "profileSha256": fingerprint(profile),
               "recipe": {"assetId": "house"}, "format": "rgba8888"}
    views = {}
    for direction in directions:
        p = run / (direction + ".png")
        Image.new("RGBA", (32, 32), (20, 30, 40, 255)).save(p)
        views[direction] = {"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    report = {"contract": "A7_PROJECT_RENDER_RESULT_V1", "projectId": "test",
              "jobId": "job", "profileSha256": fingerprint(profile),
              "requestSha256": fingerprint(request), "format": "rgba8888",
              "effectiveRecipeSha256": fingerprint(request["recipe"]),
              "rowOrder": directions, "views": views, "scale": {"size": 32},
              "budgetAccepted": True, "budgetBytes": 1000000,
              "totalBytes": sum((run / v["file"]).stat().st_size for v in views.values())}
    (run / "project-render.json").write_text(json.dumps(report))
    return run, request, profile


def test_static_delivery_preserves_bytes(tmp_path):
    run, request, profile = fixture(tmp_path)
    output = tmp_path / "delivery"
    result = package(run, output, request, profile)
    assert not result["artApproved"] and not result["runtimePromotion"]
    assert (output / "sprites/house_south.png").read_bytes() == (run / "south.png").read_bytes()
    with Image.open(output / "review/house_4view.png") as im:
        assert im.size == (128, 32)
    for file in result["files"]:
        assert hashlib.sha256((output / file["file"]).read_bytes()).hexdigest() == file["sha256"]
    with pytest.raises(FileExistsError):
        package(run, output, request, profile)


def test_corrupted_png_rolls_back(tmp_path):
    run, request, profile = fixture(tmp_path)
    (run / "west.png").write_bytes(b"tampered")
    output = tmp_path / "delivery"
    with pytest.raises(ValueError, match="hash mismatch"):
        package(run, output, request, profile)
    assert not output.exists()


def test_stale_request_rejected(tmp_path):
    run, request, profile = fixture(tmp_path)
    request["jobId"] = "other"
    with pytest.raises(ValueError, match="does not match"):
        package(run, tmp_path / "delivery", request, profile)
