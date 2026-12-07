"""Animation batch preserves exact mask ownership and source recipe."""
import copy
import json

from PIL import Image
import pytest

from visitor_forge_2d.volume_color_batch import run_animated
from visitor_forge_2d.volume_color_qa import run
from test_volume_masks import simple


def fixture():
    recipe, spec = simple()
    recipe["assetId"] = "small"
    spec["assetId"] = "small"
    spec["regions"] = {"front_region":["front"],"back_region":["back"]}
    spec["equipmentSlots"] = {"front_item":["front"],"back_item":["back"]}
    clips = [{"contract":"A7_VOLUME_CLIP_V1","id":"idle","loop":True,
              "frameCount":4,"frameDurationMs":100,"groundParts":["front","back"],
              "keyframes":[{"time":0,"rotations":{}},{"time":1,"rotations":{}}]}]
    batch = {"contract":"A7_VOLUME_COLOR_BATCH_V1",
             "variants":{"original":{},"green":{"red":[0,255,0]}}}
    return recipe, spec, clips, batch


def test_animated_batch(tmp_path):
    recipe,spec,clips,batch = fixture()
    original = copy.deepcopy(recipe)
    result = run_animated(recipe,clips,spec,batch,tmp_path/"batch",32)
    assert recipe == original
    assert not result["artApproved"] and not result["runtimePromotion"]
    root = tmp_path/"batch"
    manifests = {name:json.loads((root/entry["manifest"]).read_text())
                 for name,entry in result["variants"].items()}
    for name,manifest in manifests.items():
        assert set(manifest["actions"]) == {"idle","walk"}
        assert manifest["rowOrder"] == ["south","east","north","west"]
        for action,entry in manifest["actions"].items():
            folder = root/name
            assert set(entry["maskFamilies"]) == {"slots","regions","equipmentSlots","materials"}
            assert entry["masks"] == entry["maskFamilies"]["slots"]
            assert set(entry["formats"]) == {"rgba8888","rgb565"}
            with Image.open(folder/entry["partIds"]) as ids, Image.open(folder/entry["formats"]["rgba8888"]["file"]) as rgba, Image.open(folder/entry["formats"]["rgb565"]["file"]) as preview:
                assert ids.size == rgba.size == preview.size == (32*entry["frameCount"],128)
                assert rgba.getchannel("A").tobytes() == preview.getchannel("A").tobytes()
                owners = [r+256*g for r,g,b in ids.getdata()]
                assert [255 if i else 0 for i in owners] == list(rgba.getchannel("A").getdata())
                codes = {o["part"]:o["code"] for o in manifest["objects"]}
                for family,entries in entry["maskFamilies"].items():
                    for group,path in entries.items():
                        selected = {codes[p] for p in manifest["groups"][family][group]}
                        with Image.open(folder/path) as mask:
                            assert list(mask.getdata()) == [255 if i in selected else 0 for i in owners]
                        assert (folder/path).read_bytes() == (root/"original"/path).read_bytes()
            assert (folder/entry["partIds"]).read_bytes() == (root/"original"/entry["partIds"]).read_bytes()
    p = manifests["original"]["actions"]["idle"]["formats"]["rgba8888"]["file"]
    assert (root/"original"/p).read_bytes() != (root/"green"/p).read_bytes()


def test_duplicate_clips_rejected_before_output(tmp_path):
    recipe,spec,clips,_ = fixture()
    output = tmp_path/"invalid"
    with pytest.raises(ValueError,match="Duplicate"):
        run(recipe,clips*2,spec,output,32)
    assert not output.exists()
