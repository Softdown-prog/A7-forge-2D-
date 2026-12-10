"""Export original analytic 2D supervision maps from a pinned Dataset checkout."""
import argparse
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from . import dataset_bridge as bridge
from . import organic_surface_training as training
from . import organic_surface_application as application

WORKER = r"""
import base64,json,sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__,organic,organic_wood,organic_foliage,organic_rock
from a7_dataset.maps import encode
if __version__ != "0.7.8":
    raise ValueError("unexpected Dataset version")
recipe=json.load(sys.stdin)
modules={m.SCHEMA:m for m in (organic,organic_wood,organic_foliage,organic_rock)}
arrays=modules[recipe["schema"]].render(recipe)
print(json.dumps({k:base64.b64encode(encode(v)).decode("ascii")
                  for k,v in arrays.items() if k!="image"},allow_nan=False))
"""


def export(recipe, checkout, output):
    profile = training.profile_for(recipe)
    family = recipe["family"]
    size = recipe["size"]
    training.require(type(size) is int and 64 <= size <= 256, "invalid canvas")
    training.require(training.PROFILES[profile][3][family] != "test",
                     "reserved test family unavailable for development")
    raw = training.canonical(recipe)
    training.require(len(raw) <= 65536, "recipe too large")
    root = bridge.checked_checkout(checkout, bridge.ORGANIC_UPSTREAM_SHA)
    completed = subprocess.run([sys.executable, "-I", "-B", "-c", WORKER, str(root)],
                               input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               cwd=root, check=True, timeout=60)
    bridge.checked_checkout(root, bridge.ORGANIC_UPSTREAM_SHA)
    training.require(len(completed.stdout) <= 16 * training.MAX_FILE, "response too large")
    result = bridge.strict_json(completed.stdout)
    expected = {k:v for k,v in training.maps_for(profile).items() if k != "image"}
    training.require(set(result) == set(expected), "unexpected map set")
    files, arrays = {}, {}
    for kind, mode in expected.items():
        data = base64.b64decode(result[kind], validate=True)
        training.require(len(data) <= training.MAX_FILE, "map too large")
        arrays[kind] = training.png(data, mode, size)
        files[kind] = data
    training.features(recipe, arrays)
    output = Path(output)
    training.require(not output.exists(), "output exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".a7-organic-maps-", dir=output.parent))
    try:
        maps = {}
        for kind,data in files.items():
            name = kind + ".png"
            (stage / name).write_bytes(data)
            maps[kind] = {"path":name, "sha256":training.digest(data)}
        manifest = {"schema":application.INPUT, "recipe":recipe,
                    "recipeSha256":training.digest(raw), "maps":maps}
        data = training.canonical(manifest) + b"\n"
        (stage / "input.json").write_bytes(data)
        receipt = {"schema":"A7_ORGANIC_MAP_HANDOFF_V1",
                   "upstreamCommit":bridge.ORGANIC_UPSTREAM_SHA,
                   "inputSha256":training.digest(data), "recipeSha256":training.digest(raw),
                   "targetExported":False, "artApproved":False, "runtimePromotion":False}
        (stage / "receipt.json").write_bytes(training.canonical(receipt) + b"\n")
        training.require(not output.exists(), "output exists")
        stage.rename(output)
        return receipt
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--recipe-sha",required=True)
    args = parser.parse_args()
    try:
        recipe = bridge.strict_json(args.recipe.read_bytes())
        training.require(training.digest(training.canonical(recipe)) == args.recipe_sha,
                         "recipe hash mismatch")
        print(json.dumps(export(recipe,args.dataset_checkout,args.output)))
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"organic maps rejected: {exc}\n")


if __name__ == "__main__":
    main()
