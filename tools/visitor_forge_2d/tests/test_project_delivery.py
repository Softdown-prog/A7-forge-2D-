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


def test_real_static_cli_delivery_includes_original_form(tmp_path, capsys):
    from test_project_workspace import profile
    from test_project_render import job
    from visitor_forge_2d.project_store import create
    from visitor_forge_2d.project_workspace import main

    ctx = create(tmp_path, profile())
    req = job(ctx)
    recipe = req["recipe"]
    recipe["assetId"] = "test_house"
    recipe["camera"].update(ctx["profile"]["camera"])
    form = {"contract": "A7_REGION_FORM_V1", "regionSchema": ["body"],
            "recipe": {k: v for k, v in recipe.items() if k != "parts"},
            "regions": {"body": {"state": "present", "description": "Test body",
                                 "parts": recipe["parts"]}}, "reviewGoals": []}
    request_path, form_path = tmp_path / "request.json", tmp_path / "form.json"
    request_path.write_text(json.dumps(req))
    form_path.write_text(json.dumps(form))
    output = tmp_path / "delivery"
    args = ["--root", str(tmp_path), "render", "alpha", "--request", str(request_path),
            "--delivery", str(output), "--form", str(form_path)]
    background = tmp_path / "capture.png"
    Image.new("RGBA", (160, 160), (40, 50, 60, 255)).save(background)
    args += ["--context-background", str(background), "--context-origin", "80", "110",
             "--context-source", "Synthetic test fixture; not gameplay"]
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["delivery"]["authoringFormIncluded"]
    assert json.loads((output / "source/ficha.json").read_text()) == form
    original = tmp_path / "alpha/renders/preview/south.png"
    assert (output / "sprites/test_house_south.png").read_bytes() == original.read_bytes()
    context = result["delivery"]["contextReview"]
    assert not context["runtimeCapture"] and context["scaleFactor"] == 1
    x, y = context["placements"][0]["frameTopLeftPx"]
    with Image.open(original) as sprite, Image.open(background) as bg, Image.open(output / context["board"]) as board:
        expected = bg.convert("RGBA")
        expected.alpha_composite(sprite.convert("RGBA"), (x, y))
        assert board.tobytes() == expected.tobytes()
    assert (output / context["background"]).read_bytes() == background.read_bytes()
    assert main(args) == 2


def test_real_animation_cli_delivery(tmp_path, capsys):
    from test_project_animation import fixture as animated_fixture
    from visitor_forge_2d.project_workspace import main

    req = animated_fixture(tmp_path)
    req["recipe"]["assetId"] = "test_creature"
    req["budgetException"] = "Fixture deliberately has a one-byte budget"
    request_path = tmp_path / "request.json"
    request_path.write_text(json.dumps(req))
    output = tmp_path / "delivery"
    background = tmp_path / "capture.png"
    Image.new("RGBA", (160, 160), (40, 50, 60, 255)).save(background)
    assert main(["--root", str(tmp_path), "animate", "alpha", "--request",
                 str(request_path), "--delivery", str(output), "--context-background", str(background),
                 "--context-origin", "80", "110", "--context-source", "Synthetic test fixture"]) == 0
    result = json.loads(capsys.readouterr().out)
    delivery = result["delivery"]
    assert delivery["directionOrder"] == ["west", "south"]
    assert set(delivery["actions"]) == {"idle", "attack"}
    assert not delivery["artApproved"] and not delivery["runtimePromotion"]
    run = tmp_path / "alpha/renders/preview"
    for action, entry in delivery["actions"].items():
        assert entry["frameCount"] == 4 and entry["frameDurationMs"] == 100
        assert (output / entry["atlas"]).read_bytes() == (run / action / "rgb565.png").read_bytes()
        assert (output / entry["masks"]["slots/body"]).read_bytes() == (run / action / "mask_body.png").read_bytes()
        assert (output / ("review/test_creature_" + action + "_4view.png")).is_file()
    assert delivery["actions"]["idle"]["loop"] and not delivery["actions"]["attack"]["loop"]
    context = delivery["contextReview"]
    assert context["clip"] == "idle" and context["frame"] == 0
    assert [p["direction"] for p in context["placements"]] == ["west", "south"]
    with Image.open(output / context["board"]) as board:
        assert board.size == (320, 160)
    # Repackage without rerendering: clipped placement must roll back only the package.
    profile = json.loads((tmp_path / "alpha/project.json").read_text())
    bad = tmp_path / "clipped"
    with pytest.raises(ValueError, match="clip visible sprite"):
        package(run, bad, req, profile, context=(background, (0, 0), "Test fixture"))
    assert not bad.exists() and (run / "idle/rgb565.png").is_file()


def test_budget_rejection_preserves_render_for_diagnosis(tmp_path, capsys):
    from test_project_animation import fixture as animated_fixture
    from visitor_forge_2d.project_workspace import main

    req = animated_fixture(tmp_path)
    req["recipe"]["assetId"] = "test_creature"
    req["clips"] = req["clips"][:1]
    request_path = tmp_path / "request.json"
    request_path.write_text(json.dumps(req))
    output = tmp_path / "delivery"
    assert main(["--root", str(tmp_path), "animate", "alpha", "--request",
                 str(request_path), "--delivery", str(output)]) == 2
    result = json.loads(capsys.readouterr().out)
    assert not result["render"]["budgetAccepted"]
    assert (tmp_path / "alpha/renders/preview/project-animation.json").is_file()
    assert not output.exists()
