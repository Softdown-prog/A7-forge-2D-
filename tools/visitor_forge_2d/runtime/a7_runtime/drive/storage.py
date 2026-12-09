"""Verify private content-addressed blobs, then commit one observation and origin."""

from contextlib import closing
from importlib.resources import files
import json
import os

from visitor_forge_2d import knowledge_services as objects
from visitor_forge_2d import reference_recognition, semantic_knowledge
from visitor_forge_2d.visual_observation import InvalidImage, VERSION

from ..tasks import APP_DSN, MIGRATION_DSN, R2, configure_services

PROJECT = "drive_observations"
BUCKET = "a7-forge-knowledge"
OBSERVATIONS = "a7_knowledge.drive_observations"
PROVENANCE = "a7_knowledge.drive_provenance"
DESCRIPTORS = "a7_knowledge.drive_descriptors"


def migrate():
    configure_services((MIGRATION_DSN,))
    if not os.environ.get(MIGRATION_DSN):
        raise ValueError("Migration credential required")
    with objects.database(migration=True) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_setting('server_version_num')::integer / 10000")
            if cursor.fetchone() != (18,):
                raise ValueError("PostgreSQL 18 required")
            cursor.execute(files("visitor_forge_2d").joinpath("reference_analysis/drive_observations.sql").read_text())
    return {"initialized": True, "driveObservationsSchema": 1}


def open_services():
    configure_services((APP_DSN, *R2))
    client, bucket = objects.r2_client()
    if bucket != BUCKET:
        client.close()
        raise ValueError("Unexpected knowledge bucket")
    return client, bucket


def lookup(conn, sha):
    with conn.cursor() as cursor:
        cursor.execute(f"SELECT metadata, geometry, manifest FROM {OBSERVATIONS} "
                       "WHERE source_sha256=%s AND extractor_version=%s", (sha, VERSION))
        row = cursor.fetchone()
    if row is not None:
        metadata, geometry, manifest = row
        return {"report": metadata, "regions": geometry, "manifest": manifest}
    return None


def verify_blobs(client, bucket, manifest, directory=None):
    """Directory is present for a prepared observation, absent for a duplicate."""
    seen = set()
    for asset in manifest:
        digest, size = asset["sha256"], asset["size"]
        key = objects.object_key(PROJECT, digest)
        if digest in seen:
            continue
        if directory is None:
            objects.download(client, bucket, key, digest, size)
        else:
            with (directory / digest).open("rb") as stream:
                raw = stream.read(size + 1)
            if len(raw) != size or objects.sha256(raw) != digest:
                raise ValueError("Local evidence checkpoint failed verification")
            objects.upload(client, bucket, key, raw)
        seen.add(digest)


def commit(conn, bucket, sha, origin, source, observation, vectors):
    """Commit only after all manifest objects were read back and hashed."""
    import psycopg.types.json as adapter
    report = observation["report"]
    regions = observation["regions"]
    manifest = observation["manifest"]

    with conn.transaction(), conn.cursor() as cursor:
        cursor.execute(f"""INSERT INTO {OBSERVATIONS}
            (source_sha256,extractor_version,metadata,geometry,manifest)
            VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (sha, VERSION, adapter.Jsonb(report), adapter.Jsonb(regions), adapter.Jsonb(manifest)))
        duplicate = cursor.rowcount == 0
        if lookup(conn, sha) != observation:
            raise ValueError("Conflicting observation for this extractor version")
        for asset in manifest:
            objects.register(conn, PROJECT, sha, asset["kind"], asset["sha256"], asset["size"], bucket)
        if vectors is not None:
            for region, values in vectors:
                cursor.execute(f"""INSERT INTO {DESCRIPTORS}
                    (source_sha256,extractor_version,region,model,embedding)
                    VALUES (%s,%s,%s,%s,%s::public.vector) ON CONFLICT DO NOTHING""",
                    (sha, VERSION, region, reference_recognition.MODEL, json.dumps(values)))
        cursor.execute(f"SELECT region FROM {DESCRIPTORS} WHERE source_sha256=%s AND extractor_version=%s AND model=%s",
                       (sha, VERSION, reference_recognition.MODEL))
        if sorted(row[0] for row in cursor.fetchall()) != report["descriptorRegions"]:
            raise ValueError("Visual descriptors could not be verified")
        # This vector indexes literal metadata. The model carries no visual semantics.
        lexical = semantic_knowledge.vector("drive image " + source["name"] + " " + source["mimeType"])
        cursor.execute(f"""INSERT INTO {PROVENANCE}
            (scope,file_id,drive_version,extractor_version,source_sha256,metadata,duplicate_content,lexical_model,lexical_embedding)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::public.vector) ON CONFLICT DO NOTHING""",
            (origin, source["id"], source["version"], VERSION, sha, adapter.Jsonb(source),
             duplicate, "a7-lexical-v1", json.dumps(lexical)))
        cursor.execute(f"""SELECT source_sha256,metadata,public.vector_dims(lexical_embedding) FROM {PROVENANCE}
            WHERE scope=%s AND file_id=%s AND drive_version=%s AND extractor_version=%s""",
            (origin, source["id"], source["version"], VERSION))
        if cursor.fetchone() != (sha, source, 256):
            raise ValueError("Drive provenance could not be verified")
    conn.commit()
    # Observe the committed record through a new transaction before acknowledging.
    with conn.cursor() as cursor:
        cursor.execute(f"""SELECT duplicate_content FROM {PROVENANCE}
            WHERE scope=%s AND file_id=%s AND drive_version=%s AND extractor_version=%s AND source_sha256=%s""",
            (origin, source["id"], source["version"], VERSION, sha))
        classification = cursor.fetchone()
        if classification is None:
            raise ValueError("Committed Drive provenance is missing")
    return classification[0]


def persist(sha, origin, source, prepare, max_pixels):
    client, bucket = open_services()
    with closing(client), objects.database() as conn:
        observation = lookup(conn, sha)
        conn.rollback()  # No open PostgreSQL transaction during extraction or object transfers.
        vectors = directory = None
        if observation is None:
            observation, vectors, directory = prepare()
        elif any(w * h > max_pixels for w, h in (frame["size"] for frame in observation["report"]["frames"])):
            raise InvalidImage("pixel_limit")
        try:
            verify_blobs(client, bucket, observation["manifest"], directory)
        except Exception as exc:
            # A missing object can be recovered from the checked original. A hash
            # mismatch remains a failure: the immutable key is never overwritten.
            response = getattr(exc, "response", {})
            if directory is not None or response.get("ResponseMetadata", {}).get("HTTPStatusCode") != 404:
                raise
            prepared, vectors, directory = prepare()
            if prepared != observation:
                raise ValueError("Cannot recreate persisted manifest") from None
            verify_blobs(client, bucket, observation["manifest"], directory)
        duplicate = commit(conn, bucket, sha, origin, source, observation, vectors)
    return duplicate, len(observation["regions"]), observation["report"]["coverage"]
