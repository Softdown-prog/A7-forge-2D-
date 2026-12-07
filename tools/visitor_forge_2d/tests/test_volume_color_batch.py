import copy

import pytest
from PIL import Image

from visitor_forge_2d.volume_color_batch import CONTRACT, prepare_variants, rgb565_preview, run
from test_volume_masks import simple


def test_rgb565_keeps_alpha_and_endpoints():
    original = Image.new("RGBA", (4, 1))
    pixels = [(0, 0, 0, 0), (255, 255, 255, 255), (128, 128, 128, 77), (13, 44, 219, 128)]
    original.putdata(pixels)
    preview = rgb565_preview(original)
    assert preview.mode == "RGBA"
    assert list(preview.getchannel("A").getdata()) == [0, 255, 77, 128]
    assert preview.getpixel((0, 0)) == pixels[0]
    assert preview.getpixel((1, 0)) == pixels[1]
    assert preview.getpixel((2, 0)) == (132, 130, 132, 77)
    assert list(original.getdata()) == pixels
    with pytest.raises(ValueError):
        rgb565_preview(original.convert("RGB"))


def test_batch_variants_do_not_modify_recipe():
    recipe, _ = simple()
    original = copy.deepcopy(recipe)
    batch = {"contract": CONTRACT, "variants": {"base": {}, "green": {"red": [0, 255, 0]}}}
    variants = prepare_variants(recipe, batch)
    assert recipe == original == variants["base"]
    assert variants["green"]["materials"]["red"] == [0, 255, 0]
    assert variants["green"]["parts"] == recipe["parts"]
    assert variants["green"]["materials"]["blue"] == recipe["materials"]["blue"]


@pytest.mark.parametrize("variants", [
    {}, {"../escape": {}}, {"con": {}}, {"bad": {"missing": [0, 0, 0]}},
    {"bad": {"red": [256, 0, 0]}}, {"bad": {"red": [True, 0, 0]}},
])
def test_invalid_batch(variants):
    recipe, _ = simple()
    with pytest.raises(ValueError):
        prepare_variants(recipe, {"contract": CONTRACT, "variants": variants})


def test_batch_exports_unchanged_masks_and_alpha(tmp_path):
    recipe, spec = simple()
    batch = {"contract": CONTRACT, "variants": {"base": {}, "green": {"red": [0, 255, 0]}}}
    result = run(recipe, spec, batch, tmp_path / "batch", 48)
    root = tmp_path / "batch"
    assert set(result["variants"]) == {"base", "green"}
    assert not result["runtimePromotion"]
    for direction in ("south", "east", "north", "west"):
        base = result["variants"]["base"]["directions"][direction]
        green = result["variants"]["green"]["directions"][direction]
        with Image.open(root / base["rgba"]) as original, Image.open(root / base["rgb565"]) as preview:
            assert original.getchannel("A").tobytes() == preview.getchannel("A").tobytes()
        for variant in (base, green):
            assert variant["rgbaBytes"] <= result["pngLimitBytes"]
            assert variant["rgb565Bytes"] <= result["pngLimitBytes"]
        for path in ("part_ids.png", "slots/coat.png", "materials/red.png"):
            assert (root / "base" / direction / path).read_bytes() == (root / "green" / direction / path).read_bytes()
    with Image.open(root / result["variants"]["base"]["directions"]["south"]["rgba"]) as original, Image.open(root / result["variants"]["green"]["directions"]["south"]["rgba"]) as green:
        assert original.tobytes() != green.tobytes()
