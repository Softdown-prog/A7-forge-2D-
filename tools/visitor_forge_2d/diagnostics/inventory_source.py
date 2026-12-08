"""Capture the pinned Terrania inventory builders as declarative operations.

Only trusted, pinned source files are used by this offline diagnostic adapter.
The Forge worker receives JSON, not executable source or Python callbacks.
No bpy import, geometry render, or image generation occurs.
"""
import argparse
import ast
import hashlib
import inspect
import json
import math
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

REVISION = "e203f2700075f1686ee5f3e3a37659b94cccb364"
FILES = {"item_icons.py": "8055acd3cf05e9f6daf2d9f0ffe7744172515edb",
         "kit.py": "d3d4b8c13aee6d78fdd1da26c82211b808fa9100",
         "loot_icons.py": "fcc4b7e386d6225490b5264c2222534638c2b46f",
         "items/palettes.json": "d64bc9b2c06dcef210d03bb7ce55a11367476466",
         "studio/terrania_creature_studio_v1.json": "1f31b396a86cdcdf6b8d3815ffe469fa441709b5"}


def read_source(root, path):
    data = (root / path).read_bytes()
    if path in FILES:
        sha = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if sha != FILES[path]:
            raise ValueError(f"Source changed: {path}")
    return data.decode("utf-8")


def compile_nodes(nodes, filename, env):
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    exec(compile(module, filename, "exec"), env)


def capture(root):
    root = Path(root) / "scripts/sprites3d"
    kit = ast.parse(read_source(root, "kit.py"))
    loot = ast.parse(read_source(root, "loot_icons.py"))
    items = ast.parse(read_source(root, "item_icons.py"))
    palette = json.loads(read_source(root, "items/palettes.json"))
    studio = json.loads(read_source(root, "studio/terrania_creature_studio_v1.json"))
    if len(palette) != 82:
        raise ValueError("Expected the complete pinned set of 82 inventory icons")
    env = {"math": math, "D": math.radians, "PAL": palette}
    operations, materials = [], {}
    active = SimpleNamespace()

    def recorder(node, kind):
        # Preserve defaults from the actual original function declaration.
        signature_node = ast.FunctionDef(name=node.name, args=node.args,
                                         body=[ast.Pass()], decorator_list=[])
        ns = {}
        compile_nodes([signature_node], "<signature>", ns)
        signature = inspect.signature(ns[node.name])

        def record(*args, **kwargs):
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            values = dict(bound.arguments)
            if kind == "mat":
                name = values["name"]
                if name in materials:
                    raise ValueError(f"Duplicate material: {name}")
                materials[name] = values
                return name
            if kind == "grid":
                # Evaluate the original callback at every original grid vertex.
                fz = values.pop("fz")
                nx, ny, w, h = (values[k] for k in ("nx", "ny", "w", "h"))
                values["vertices"] = [[(i / nx - .5) * w, (j / ny - .5) * h,
                    fz((i / nx - .5) * w, (j / ny - .5) * h)]
                    for j in range(ny + 1) for i in range(nx + 1)]
                values["faces"] = [[a, a + 1, a + nx + 2, a + nx + 1]
                    for j in range(ny) for i in range(nx) for a in [j * (nx + 1) + i]]
                values["subdivisionLevels"] = [1, 2]
            if kind == "tube":
                values.update({"handleType": "AUTO", "bevelResolution": 4, "fillCaps": True})
            if kind in ("poly", "grid"):
                values.update({"solidifyOffset": 0, "smooth": True})
            operations.append({"kind": kind, "parameters": values})
        return record

    for node in kit.body:
        if isinstance(node, ast.FunctionDef) and node.name in ("mat", "sphere", "cyl", "cone", "tube"):
            env[node.name] = recorder(node, node.name)
    compile_nodes([n for n in kit.body if isinstance(n, ast.FunctionDef)
                   and n.name in ("glow_mat", "crystal_mat")], "kit.py", env)
    for node in loot.body:
        if isinstance(node, ast.FunctionDef) and node.name in ("poly", "grid"):
            env[node.name] = recorder(node, node.name)
    compile_nodes([n for n in loot.body if isinstance(n, ast.FunctionDef)
                   and n.name in ("lin", "paint", "arc", "tt")], "loot_icons.py", env)
    env["LI"] = SimpleNamespace(**{k: env[k] for k in ("paint", "grid")})

    def torus_add(**kwargs):
        active.active_object = SimpleNamespace(parameters=kwargs)

    def finish(ob, m, smooth=True, subsurf=0, bevel=0, flat=False):
        operations.append({"kind": "torus", "parameters": {
            **ob.parameters, "name": ob.name, "m": m, "smooth": smooth,
            "subsurf": subsurf, "bevel": bevel, "flat": flat}})
        return ob

    env.update({"bpy": SimpleNamespace(context=active,
        ops=SimpleNamespace(mesh=SimpleNamespace(primitive_torus_add=torus_add))),
        "finish": finish})
    constants = {"HEADS", "FAMILY", "SW", "POTION", "COIN", "SIMPLE", "RARE", "IDS", "LONG"}
    nodes = [n for n in items.body if (
        isinstance(n, ast.FunctionDef) and n.name != "main") or (
        isinstance(n, ast.Assign) and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name) and n.targets[0].id in constants)]
    compile_nodes(nodes, "item_icons.py", env)
    # Read the default yaw from the original source rather than invent it.
    yaw_node = next(n for n in loot.body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "YAW" for t in n.targets))
    yaw = ast.literal_eval(yaw_node.value)
    jobs = []
    for iid in env["IDS"]:
        operations.clear()
        materials.clear()
        env["builder"](iid)(env["mats"](iid))
        if not operations:
            raise ValueError(f"No captured operations: {iid}")
        recipe = {"contract": "A7_SOURCE_OPERATIONS_V1", "assetId": iid,
                  "source": {"repo": "Softdown-prog/Terrania", "revision": REVISION, "blobs": FILES},
                  "palette": palette[iid], "materials": dict(materials),
                  "operations": list(operations), "studio": studio,
                  "orientationDegrees": env["orient"](iid) or (0, 0, yaw),
                  "framing": {"span": 2.0, "targetExtent": 1.55,
                              "method": "loot_icons.build_icon", "evaluated": False}}
        jobs.append({"id": iid, "request": {"contract": "A7_WORKER_REQUEST_V1",
                     "operation": "inspect", "recipe": recipe}})
    return jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    from visitor_forge_2d.volume_worker import execute
    jobs = capture(args.source)
    batch = {"contract": "A7_WORKER_BATCH_V1", "workers": args.workers, "jobs": jobs}
    args.output.mkdir(parents=True, exist_ok=False)
    batch_path = args.output / "source-batch.json"
    batch_path.write_text(json.dumps(batch, indent=2, allow_nan=False), encoding="utf-8")
    # The actual ingress is JSON: round-trip tuples into arrays before validation.
    result = execute(json.loads(batch_path.read_text(encoding="utf-8")), args.output / "worker")
    inspected = [item["result"] for item in result["items"] if item["status"] == "ok"]
    gaps = Counter(gap for item in inspected for gap in item["gaps"])
    summary = {"submitted": result["submitted"], "inspected": len(inspected),
               "workerErrors": result["failed"],
               "compatible": sum(item["compatible"] for item in inspected),
               "blocked": sum(not item["compatible"] for item in inspected),
               "operations": sum(item["operationCount"] for item in inspected),
               "affectedItemsPerGap": dict(sorted(gaps.items())),
               "rendered": 0, "sourceRevision": REVISION}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    if len(inspected) != 82 or result["failed"] or list(args.output.rglob("*.png")):
        raise SystemExit("Incomplete inspect-only inventory batch")


if __name__ == "__main__":
    main()
