"""Fixed adapters for the installed Forge package and release-owned inputs."""

import json
import os
from pathlib import Path
import resource
import sys

from .contract import MAX_REQUEST, load, validate
from .queue import MAX_RESULT_BYTES


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def configure_services(names):
    for name in names:
        path = Path("/run/secrets") / name
        if path.is_file():
            os.environ[name] = path.read_text(encoding="utf-8").strip()


APP_DSN = "A7_KNOWLEDGE_DSN"
MIGRATION_DSN = "A7_KNOWLEDGE_MIGRATION_DSN"
R2 = ("A7_R2_ENDPOINT", "A7_R2_ACCESS_KEY_ID", "A7_R2_SECRET_ACCESS_KEY")


def knowledge(command):
    from visitor_forge_2d import knowledge_services as svc

    if command == "migrate":
        configure_services((MIGRATION_DSN,))
        if not os.environ.get(MIGRATION_DSN):
            raise ValueError("migration credential required")
        with svc.database(migration=True) as conn:
            return svc.initialize(conn)

    configure_services((APP_DSN, *R2))
    with svc.database() as conn:
        status = svc.check_db(conn)
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_setting('server_version_num')::integer / 10000, "
                           "to_regclass('a7_knowledge.evidence') IS NOT NULL, "
                           "to_regclass('a7_knowledge.embeddings') IS NOT NULL")
            if cursor.fetchone() != (18, True, True):
                raise ValueError("PostgreSQL 18 and geometry schema required")
        client, bucket = svc.r2_client()
        if bucket != "a7-forge-knowledge":
            raise ValueError("unexpected R2 bucket")
        if command == "smoke":
            return svc.smoke(conn, client, bucket)
        client.head_bucket(Bucket=bucket)
        return {**status, "geometrySchema": True, "r2Reachable": True}


def procedural(preset, assets, output):
    if preset == "lhs-vending":
        from visitor_forge_2d.core.shape_recipe import export_shape_recipe
        export_shape_recipe(assets / "examples/legacy_vending_machine_study.json", output)
    else:
        from visitor_forge_2d.effects import projectiles
        projectiles.run(read_json(assets / "examples/projectile_orb.json"), output)


def spritesheet(assets, output):
    from visitor_forge_2d.animation import ANIMATION_CONTRACT, package_animation
    from visitor_forge_2d.effects import projectiles

    recipe = read_json(assets / "examples/projectile_orb.json")
    frames = []
    for frame in range(recipe["frameCount"]):
        name = f"frame-{frame}.png"
        projectiles.render(recipe, "east", frame).save(output / name)
        frames.append(name)
    animation = output / "frames.json"
    write_json(animation, {"contract": ANIMATION_CONTRACT, "id": recipe["assetId"], "frames": frames,
                           "frameDurationMs": recipe["frameDurationMs"]})
    package_animation(animation, output)


def masks(assets, output):
    from visitor_forge_2d import volume_masks

    examples = assets / "examples"
    volume_masks.run(read_json(examples / "volumetric_skeleton_pirate_03.json"),
                     read_json(examples / "volumetric_skeleton_pirate_03.masks.json"), output, size=64)


def vectorize(terrania, output):
    from visitor_forge_2d.reference_knowledge import evidence_from_report

    report = read_json(terrania / "knight/reference.summary.json")
    records = evidence_from_report(report, "characters")
    write_json(output / "geometry.json", [
        {"sourceSha256": sha, "regionId": region, "revision": revision, "category": category,
         "tags": tags, "geometry": geometry}
        for sha, region, revision, category, tags, geometry in records
    ])


def import_plan(terrania, output):
    from visitor_forge_2d import knowledge_import

    report = knowledge_import.describe(knowledge_import.plan(terrania, None, None))
    write_json(output / "import-plan.json", {**report, "mode": "plan"})


def search(request, terrania, output):
    from visitor_forge_2d import knowledge_services, semantic_knowledge

    if request["preset"] == "terrania-db":
        configure_services((APP_DSN,))
        with knowledge_services.database() as conn:
            conn.rollback()
            conn.execute("SET TRANSACTION READ ONLY")
            conn.execute("SET LOCAL statement_timeout = '10s'")
            results = semantic_knowledge.search_db(conn, "terrania", request["query"], limit=request["limit"])
    else:
        records = semantic_knowledge.legacy_records(terrania / "references/legacy")
        results = semantic_knowledge.search_local(records, "terrania", request["query"], limit=request["limit"])
    write_json(output / "matches.json", results)


def execute(request, output):
    assets = Path(os.environ.get("A7_RUNTIME_ASSETS", "/opt/a7/inputs")).resolve()
    terrania = assets / "projects/terrania"
    handlers = {
        "generate": lambda: procedural(request["preset"], assets, output),
        "spritesheet": lambda: spritesheet(assets, output),
        "masks": lambda: masks(assets, output),
        "vectorize": lambda: vectorize(terrania, output),
        "import-plan": lambda: import_plan(terrania, output),
        "search": lambda: search(request, terrania, output),
    }
    handlers[request["operation"]]()


def main():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_RESULT_BYTES, MAX_RESULT_BYTES))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        request = validate(load(sys.stdin.buffer.read(MAX_REQUEST + 1)))
        execute(request, Path.cwd())
    except Exception:
        # Task stderr/stdout are discarded by the worker. Shared logs only contain fixed events.
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
