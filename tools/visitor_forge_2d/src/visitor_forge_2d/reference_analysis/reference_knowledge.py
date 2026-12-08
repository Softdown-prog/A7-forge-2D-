"""Reviewable 2D reference evidence and optional PostgreSQL knowledge storage.

No semantic inference, embedding generation, or runtime promotion is implied.
"""
import argparse
import json
import math
import os
import re
from pathlib import Path

from visitor_forge_2d.reference_shape import decode, SIZE

SCHEMA = """
CREATE SCHEMA IF NOT EXISTS a7_knowledge;
CREATE TABLE IF NOT EXISTS a7_knowledge.evidence (
    source_sha256 text NOT NULL CHECK (source_sha256 ~ '^[0-9a-f]{64}$'),
    region_id text NOT NULL,
    revision integer NOT NULL CHECK (revision > 0),
    category text NOT NULL CHECK (length(category) > 0),
    tags text[] NOT NULL DEFAULT '{}',
    geometry jsonb NOT NULL CHECK (jsonb_typeof(geometry) = 'object'),
    review_state text NOT NULL DEFAULT 'candidate'
        CHECK (review_state IN ('candidate','approved','rejected')),
    PRIMARY KEY (source_sha256, region_id, revision)
);
CREATE TABLE IF NOT EXISTS a7_knowledge.embeddings (
    source_sha256 text NOT NULL,
    region_id text NOT NULL,
    revision integer NOT NULL,
    model text NOT NULL CHECK (length(model) > 0),
    embedding vector NOT NULL CHECK (vector_norm(embedding) > 0),
    PRIMARY KEY (source_sha256, region_id, revision, model),
    FOREIGN KEY (source_sha256, region_id, revision)
        REFERENCES a7_knowledge.evidence (source_sha256, region_id, revision)
);
"""

def mask_geometry(signature):
    """Lossless run-based paths at the existing 24x24 evidence resolution."""
    points = decode(signature)
    paths = []
    for y in range(SIZE):
        x = 0
        while x < SIZE:
            if (x, y) not in points:
                x += 1
                continue
            start = x
            while x < SIZE and (x, y) in points:
                x += 1
            width = x - start
            paths.append(f"M{start} {y}h{width}v1h-{width}z")
    return {"contract": "A7_MASK_PATHS_V1", "viewBox": [0, 0, SIZE, SIZE],
            "path": " ".join(paths), "mask24Hex": signature,
            "occupiedCells": len(points), "coordinateSpace": "cell-relative-grid",
            "semanticPartsInferred": False, "artApproved": False}

def evidence_from_report(report, category, tags=(), revision=1):
    if report.get("contract") not in ("A7_REFERENCE_REPORT_V1", "A7_REFERENCE_SUMMARY_V1"):
        raise ValueError("Unsupported reference report")
    sha = report["sourceSha256"]
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha):
        raise ValueError("Invalid source hash")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Explicit category required")
    if type(revision) is not int or revision < 1:
        raise ValueError("Invalid revision")
    if isinstance(tags, str) or any(not isinstance(t, str) or not t.strip() for t in tags):
        raise ValueError("Invalid tags")
    frames = report["frames"]
    if not isinstance(frames, list) or not 1 <= len(frames) <= 256:
        raise ValueError("Expected 1..256 frames")
    records, seen = [], set()
    for frame in frames:
        action, index = frame["action"], frame["index"]
        if not isinstance(action, str) or not action.isascii() or not action.isidentifier():
            raise ValueError("Invalid action")
        if type(index) is not int or not 0 <= index < 256 or (action, index) in seen:
            raise ValueError("Invalid or duplicate frame index")
        seen.add((action, index))
        records.append((sha, f"{action}:{index}", revision, category.strip(),
                        sorted(set(t.strip() for t in tags)), mask_geometry(frame["mask24Hex"])))
    return records

def vector_literal(values):
    if not isinstance(values, (list, tuple)) or not 1 <= len(values) <= 16000:
        raise ValueError("Invalid vector dimensions")
    if any(type(v) not in (int, float) or not math.isfinite(v) or abs(v) > 3.4e38 for v in values):
        raise ValueError("Invalid vector component")
    if not any(abs(v) >= 1e-38 for v in values):
        raise ValueError("Zero or underflowing vector")
    return "[" + ",".join(str(float(v)) for v in values) + "]"

def connect():
    import psycopg
    dsn = os.environ.get("A7_KNOWLEDGE_DSN")
    if not dsn:
        raise ValueError("Set A7_KNOWLEDGE_DSN for the dedicated A7 database")
    return psycopg.connect(dsn, connect_timeout=5)

def initialize(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        if cur.fetchone() is None:
            raise ValueError("Enable pgvector in this database before initialization")
        cur.execute(SCHEMA)

def store(conn, records):
    from psycopg.types.json import Jsonb
    with conn.cursor() as cur:
        for sha, region, revision, category, tags, geom in records:
            cur.execute("""INSERT INTO a7_knowledge.evidence
                (source_sha256,region_id,revision,category,tags,geometry)
                VALUES (%s,%s,%s,%s,%s,%s)
                ON CONFLICT DO NOTHING""",
                (sha, region, revision, category, tags, Jsonb(geom)))
            cur.execute("""SELECT category,tags,geometry FROM a7_knowledge.evidence
                WHERE source_sha256=%s AND region_id=%s AND revision=%s""",
                (sha, region, revision))
            if cur.fetchone() != (category, tags, geom):
                raise ValueError("Evidence revision conflict; use a new revision")

def put_embedding(conn, sha, region, revision, model, values):
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Explicit embedding model/version required")
    literal = vector_literal(values)
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO a7_knowledge.embeddings
            (source_sha256,region_id,revision,model,embedding)
            VALUES (%s,%s,%s,%s,%s::vector)
            ON CONFLICT DO NOTHING""", (sha,region,revision,model,literal))
        cur.execute("""SELECT embedding = %s::vector FROM a7_knowledge.embeddings
            WHERE source_sha256=%s AND region_id=%s AND revision=%s AND model=%s""",
            (literal,sha,region,revision,model))
        if cur.fetchone() != (True,):
            raise ValueError("Embedding conflict; use a new model/version or evidence revision")

def search(conn, model, values, limit=10):
    literal = vector_literal(values)
    if not isinstance(model, str) or not model.strip() or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Invalid model or limit")
    with conn.cursor() as cur:
        cur.execute("""WITH compatible AS MATERIALIZED (
            SELECT e.source_sha256,e.region_id,e.revision,e.category,e.tags,e.geometry,v.embedding
            FROM a7_knowledge.evidence e JOIN a7_knowledge.embeddings v
            USING (source_sha256,region_id,revision)
            WHERE e.review_state='approved' AND v.model=%s
            AND vector_dims(v.embedding)=%s
        )
        SELECT source_sha256,region_id,revision,category,tags,geometry,
            embedding <=> %s::vector AS distance
        FROM compatible ORDER BY distance,source_sha256,region_id,revision LIMIT %s""",
        (model,len(values),literal,limit))
        return cur.fetchall()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    for command in ("extract", "ingest"):
        p = sub.add_parser(command)
        p.add_argument("report", type=Path)
        p.add_argument("--category", required=True)
        p.add_argument("--tag", action="append", default=[])
        p.add_argument("--revision", type=int, default=1)
    args = parser.parse_args()
    if args.command == "init":
        with connect() as conn:
            initialize(conn)
    else:
        records = evidence_from_report(json.loads(args.report.read_text(encoding="utf-8")),
                                       args.category,args.tag,args.revision)
        if args.command == "extract":
            print(json.dumps(records, ensure_ascii=False))
        else:
            with connect() as conn:
                store(conn, records)
            print(json.dumps({"candidateRecords": len(records), "artApproved": False}))

if __name__ == "__main__":
    main()
