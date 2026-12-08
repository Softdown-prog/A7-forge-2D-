"""Versioned visual evidence retrieval. Lexical vectors, not learned embeddings."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import unicodedata

from .reference_catalog import load_catalog

CONTRACT = "A7_VISUAL_KNOWLEDGE_V1"
MODEL = "a7-lexical-hash-v1"
DIM = 256
ID = re.compile(r"[a-z][a-z0-9_/-]{0,119}")
SHA = re.compile(r"[0-9a-f]{64}")
# Deliberately small, authored bilingual vocabulary, not inferred semantics.
ALIASES = {
    "chapeu": "hat", "hat": "hat", "cajado": "staff", "staff": "staff",
    "mago": "wizard", "wizard": "wizard", "cavaleiro": "knight",
    "espada": "sword", "escudo": "shield", "couro": "leather",
    "madeira": "wood", "metal": "metal", "ouro": "gold", "dourado": "gold",
    "pena": "feather", "penas": "feather", "feathers": "feather",
    "grifo": "griffin", "gryphon": "griffin", "cavalo": "horse",
    "montaria": "mount", "mounts": "mount", "terreno": "terrain",
    "terrenos": "terrain", "arvore": "tree", "arvores": "tree",
    "bau": "chest", "baus": "chest", "fogo": "fire", "magia": "magic",
    "roupa": "cloth", "tecido": "cloth", "verde": "green", "vermelho": "red",
}
CATEGORIES = {"characters", "creatures", "mounts", "objects", "terrain",
              "vegetation", "effects", "scenes", "other"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def tokens(text):
    if not isinstance(text, str) or not text.strip() or len(text) > 8000:
        raise ValueError("Expected nonempty text of at most 8000 characters")
    folded = unicodedata.normalize("NFKD", text.casefold())
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    return sorted({ALIASES.get(t, t) for t in re.findall(r"[a-z0-9]+", folded)})


def vector(text):
    words = tokens(text)
    if not words:
        raise ValueError("No supported search tokens")
    out = [0.0] * DIM
    for word in words:
        h = hashlib.sha256(word.encode("ascii")).digest()
        slot = int.from_bytes(h[:4], "big") % DIM
        out[slot] += 1.0 if h[4] & 1 else -1.0
    norm = math.sqrt(sum(x*x for x in out))
    if not norm:
        raise ValueError("Zero lexical vector")
    return [x/norm for x in out]


def safe_id(value):
    if (not isinstance(value, str) or not ID.fullmatch(value)
            or any(not part or part in (".", "..") for part in value.split("/"))):
        raise ValueError("Invalid knowledge identifier")
    return value


def record(payload):
    """Immutable evidence record; no invented geometry or approval."""
    required = {"contract", "projectId", "knowledgeId", "category", "label",
                "tags", "sourceSha256", "evidence", "geometry", "reviewStatus"}
    if not isinstance(payload, dict) or set(payload) != required or payload["contract"] != CONTRACT:
        raise ValueError("Invalid visual knowledge contract")
    for key in ("projectId", "knowledgeId"):
        safe_id(payload[key])
    if "/" in payload["projectId"] or payload["category"] not in CATEGORIES:
        raise ValueError("Invalid project or category")
    if not isinstance(payload["sourceSha256"], str) or not SHA.fullmatch(payload["sourceSha256"]):
        raise ValueError("Invalid source hash")
    tags = payload["tags"]
    if (not isinstance(tags,list) or len(tags)>64
            or any(not isinstance(t,str) or not t.strip() or len(t)>100 for t in tags)):
        raise ValueError("Invalid tags")
    if not isinstance(payload["label"],str) or not payload["label"].strip() or len(payload["label"])>2000:
        raise ValueError("Invalid label")
    if not isinstance(payload["evidence"],dict) or not payload["evidence"]:
        raise ValueError("Missing evidence")
    if payload["geometry"] is not None and not isinstance(payload["geometry"],dict):
        raise ValueError("Invalid geometry evidence")
    if payload["reviewStatus"] not in ("observed", "reviewed"):
        raise ValueError("Invalid review status")
    if len(canonical(payload).encode("utf-8")) > 256_000:
        raise ValueError("Knowledge record too large")
    clean = json.loads(canonical(payload))
    clean["tags"] = sorted(set(clean["tags"]))
    return {**clean, "revision": digest(clean), "vectorModel": MODEL,
            "embedding": vector(" ".join([clean["label"], clean["category"], *clean["tags"]]))}


def legacy_records(directory):
    """Index the existing catalog, one record per source; never clone recipes."""
    catalog, entries = load_catalog(directory)
    groups = {"mounts":"mounts","terrain":"terrain","terrains":"terrain",
              "vegetation":"vegetation","objects":"objects","creatures":"creatures",
              "characters":"characters","scenes":"scenes","effects":"effects"}
    result = []
    for entry, regions in entries:
        prefix, name = entry["id"].split("/")
        result.append({
            "contract": CONTRACT, "projectId": catalog["projectId"],
            "knowledgeId": "legacy/"+entry["id"], "category": groups.get(prefix,"other"),
            "label": name.replace("_"," "), "tags": [prefix,entry["kind"],*tokens(entry["notes"])[:60]],
            "sourceSha256": entry["sourceSha256"],
            "evidence": {"catalog":"legacy", "sourcePath":entry["sourcePath"],
                         "evidencePath":entry["evidencePath"], "regionCount":len(regions),
                         "cropPolicy":entry["cropPolicy"], "notes":entry["notes"],
                         "archiveVerificationRequired":True},
            "geometry": None, "reviewStatus":"observed"})
    return result


def search_local(records, project, query, category=None, limit=10, reviewed_only=False):
    safe_id(project)
    if type(limit) is not int or not 1<=limit<=100 or (category is not None and category not in CATEGORIES):
        raise ValueError("Invalid search filter")
    q=vector(query)
    wanted=set(tokens(query))
    matches=[]
    for item in records:
        r=record(item)
        if r["projectId"]!=project or (category and r["category"]!=category):
            continue
        if reviewed_only and r["reviewStatus"]!="reviewed":
            continue
        score=sum(a*b for a,b in zip(q,r["embedding"],strict=True))
        overlap=len(wanted & set(tokens(" ".join([r["label"],r["category"],*r["tags"]]))))
        # Hash collisions alone are not evidence of a matching concept.
        if overlap:
            matches.append({k:v for k,v in r.items() if k!="embedding"} | {"score":score})
    return sorted(matches,key=lambda r:(-r["score"],r["knowledgeId"],r["revision"]))[:limit]


def connect():
    """Explicit DSN; never print credentials or connect on import."""
    dsn=os.environ.get("A7_KNOWLEDGE_DSN")
    if not dsn:
        raise ValueError("A7_KNOWLEDGE_DSN is required")
    try:
        import psycopg
    except ImportError as exc:
        raise ValueError("Install the optional knowledge dependency") from exc
    return psycopg.connect(dsn, connect_timeout=5)


def initialize(conn):
    # Extension installation belongs to the operator, not application credentials.
    with conn.cursor() as cur:
        cur.execute("SELECT n.nspname FROM pg_extension e JOIN pg_namespace n "
                    "ON n.oid=e.extnamespace WHERE e.extname='vector'")
        extension=cur.fetchone()
        if not extension or extension[0]!="public":
            raise ValueError("pgvector must already exist in the public schema of this database")
        cur.execute((Path(__file__).with_name("semantic_knowledge.sql")).read_text(encoding="utf-8"))


def store(conn, payload):
    r=record(payload)
    lexical=tokens(" ".join([r["label"],r["category"],*r["tags"]]))
    # pgvector accepts a bound textual vector cast; no dynamic SQL or identifiers.
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO a7_knowledge.visual_evidence
            (project_id,knowledge_id,revision,category,review_status,source_sha256,
             vector_model,lexical_tokens,embedding,payload)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::public.vector,%s::jsonb)
            ON CONFLICT (project_id,knowledge_id,revision,vector_model) DO NOTHING""",
            (r["projectId"],r["knowledgeId"],r["revision"],r["category"],r["reviewStatus"],
             r["sourceSha256"],MODEL,lexical,canonical(r["embedding"]),canonical(payload if payload["tags"]==r["tags"] else {**payload,"tags":r["tags"]})))
    return r["revision"]


def search_db(conn, project, query, category=None, limit=10, reviewed_only=False):
    safe_id(project)
    if type(limit) is not int or not 1<=limit<=100 or (category is not None and category not in CATEGORIES):
        raise ValueError("Invalid search filter")
    q=canonical(vector(query))
    with conn.cursor() as cur:
        cur.execute("""SELECT payload,revision,1-(embedding OPERATOR(public.<=>) %s::public.vector) AS score
            FROM a7_knowledge.visual_evidence
            WHERE project_id=%s AND vector_model=%s AND lexical_tokens && %s::text[]
              AND (%s::text IS NULL OR category=%s)
              AND (NOT %s OR review_status='reviewed')
            ORDER BY score DESC, knowledge_id, revision LIMIT %s""",
            (q,project,MODEL,tokens(query),category,category,reviewed_only,limit))
        return [{**payload,"revision":revision,"vectorModel":MODEL,"score":float(score)}
                for payload,revision,score in cur.fetchall()]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("init")
    ingest=sub.add_parser("ingest-legacy")
    ingest.add_argument("catalog",type=Path)
    put=sub.add_parser("ingest")
    put.add_argument("json_file",type=Path)
    search=sub.add_parser("search")
    search.add_argument("query")
    search.add_argument("--project",required=True)
    search.add_argument("--category",choices=sorted(CATEGORIES))
    search.add_argument("--limit",type=int,default=10)
    search.add_argument("--reviewed-only",action="store_true")
    search.add_argument("--local-catalog",type=Path)
    args=parser.parse_args()
    try:
        if args.command=="search" and args.local_catalog:
            result=search_local(legacy_records(args.local_catalog),args.project,args.query,
                                args.category,args.limit,args.reviewed_only)
        else:
            with connect() as conn:
                if args.command=="init":
                    initialize(conn)
                    result={"initialized":True,"model":MODEL,"dimensions":DIM}
                elif args.command in ("ingest","ingest-legacy"):
                    records=legacy_records(args.catalog) if args.command=="ingest-legacy" else [
                        json.loads(args.json_file.read_text(encoding="utf-8"))]
                    result={"indexed":len(records),"revisions":[store(conn,r) for r in records]}
                else:
                    result=search_db(conn,args.project,args.query,args.category,args.limit,args.reviewed_only)
        print(canonical(result))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,"Invalid request or local configuration: "+str(exc)[:200]+"\n")
    except Exception as exc:
        # Driver exceptions may include connection details; never echo them.
        parser.exit(2,"Knowledge database operation failed: "+type(exc).__name__+"\n")


if __name__=="__main__":
    raise SystemExit(main())
