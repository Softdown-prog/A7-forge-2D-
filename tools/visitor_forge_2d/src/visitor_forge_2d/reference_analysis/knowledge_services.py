"""Explicit PostgreSQL/R2 integration; no service calls on import."""
import argparse
from contextlib import closing
import hashlib
from importlib.util import find_spec
import json
import os
from pathlib import Path
import re
import uuid

from . import semantic_knowledge as semantic

MAX_BYTES = 32 * 1024 * 1024
KINDS = {"original", "spritesheet", "mask", "crop", "texture", "svg", "geometry", "report"}
SHA = re.compile(r"[0-9a-f]{64}")
PROJECT = re.compile(r"[a-z][a-z0-9_-]{0,79}")
ENDPOINT = re.compile(r"https://[0-9a-f]{32}(?:\.(?:eu|fedramp))?\.r2\.cloudflarestorage\.com/?")
BUCKET = re.compile(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]")


def required(env, name):
    value = env.get(name)
    if not value or not value.strip():
        raise ValueError("Missing configuration: " + name)
    return value


def r2_config(env):
    endpoint = required(env, "A7_R2_ENDPOINT")
    bucket = env.get("A7_R2_BUCKET", "a7-forge-knowledge")
    if not ENDPOINT.fullmatch(endpoint) or not BUCKET.fullmatch(bucket):
        raise ValueError("Invalid R2 endpoint or bucket")
    return endpoint.rstrip("/"), bucket, required(env, "A7_R2_ACCESS_KEY_ID"), required(env, "A7_R2_SECRET_ACCESS_KEY")


def r2_client(env=os.environ):
    endpoint, bucket, access, secret = r2_config(env)
    import boto3
    from botocore.config import Config
    client = boto3.client("s3", endpoint_url=endpoint, region_name="auto",
                          aws_access_key_id=access, aws_secret_access_key=secret,
                          config=Config(signature_version="s3v4", connect_timeout=5,
                                        read_timeout=30, retries={"total_max_attempts":3,"mode":"standard"},
                                        request_checksum_calculation="when_required",
                                        response_checksum_validation="when_required",
                                        s3={"addressing_style":"path"}))
    return client, bucket


def database(migration=False):
    import psycopg
    name = "A7_KNOWLEDGE_MIGRATION_DSN" if migration and os.environ.get("A7_KNOWLEDGE_MIGRATION_DSN") else "A7_KNOWLEDGE_DSN"
    conn = psycopg.connect(required(os.environ,name), connect_timeout=5)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database()")
            if cur.fetchone() != ("a7_forge",):
                raise ValueError("Connection must target the dedicated a7_forge database")
        return conn
    except Exception:
        conn.close()
        raise


def initialize(conn):
    semantic.initialize(conn)
    # #194 is complementary; initialization is explicit and never installs an extension.
    reference = find_spec("visitor_forge_2d.reference_knowledge") is not None
    if reference:
        from . import reference_knowledge
        with conn.cursor() as cur:
            cur.execute("SET LOCAL search_path TO pg_catalog, public")
        reference_knowledge.initialize(conn)
    with conn.cursor() as cur:
        cur.execute(Path(__file__).with_name("knowledge_services.sql").read_text(encoding="utf-8"))
    return {"initialized":True,"referenceGeometrySchema":reference}


def check_db(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT extversion FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='vector' AND n.nspname='public'")
        row = cur.fetchone()
        if not row:
            raise ValueError("pgvector is not installed in public")
        cur.execute("SELECT public.vector_dims(%s::public.vector)", (semantic.canonical(semantic.vector("hat")),))
        if cur.fetchone() != (256,):
            raise ValueError("Unexpected vector dimensions")
        for table in ("visual_evidence","object_refs"):
            cur.execute("SELECT has_table_privilege(%s,'SELECT'),has_table_privilege(%s,'INSERT')",
                        ("a7_knowledge."+table,"a7_knowledge."+table))
            if cur.fetchone() != (True, True):
                raise ValueError("Missing SELECT/INSERT permission: "+table)
        return {"pgvector":row[0],"dimensions":256,"database":"a7_forge"}


def validate(project, source, kind, sha):
    if not PROJECT.fullmatch(project) or not SHA.fullmatch(source) or kind not in KINDS or not SHA.fullmatch(sha):
        raise ValueError("Invalid object identity")
    if kind == "original" and source != sha:
        raise ValueError("Original must match source SHA256")


def object_key(project, sha):
    if not PROJECT.fullmatch(project) or not SHA.fullmatch(sha):
        raise ValueError("Invalid object key")
    return f"v1/{project}/sha256/{sha[:2]}/{sha}"


def read_file(path):
    with Path(path).open("rb") as stream:
        data=stream.read(MAX_BYTES+1)
    if not 0<len(data)<=MAX_BYTES:
        raise ValueError("Object must be between 1 byte and 32 MiB")
    return data


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def download(client, bucket, key, sha, size):
    if type(size) is not int or not 0<size<=MAX_BYTES:
        raise ValueError("Invalid object size")
    response=client.get_object(Bucket=bucket,Key=key)
    with closing(response["Body"]) as body:
        if response.get("ContentLength") != size:
            raise ValueError("R2 object length mismatch")
        data=body.read(size+1)
    if len(data)!=size or sha256(data)!=sha:
        raise ValueError("R2 object integrity mismatch")
    return data


def upload(client,bucket,key,data):
    sha=sha256(data)
    if not 0<len(data)<=MAX_BYTES:
        raise ValueError("Invalid object size")
    created=True
    try:
        client.put_object(Bucket=bucket,Key=key,Body=data,
                          ContentType="application/octet-stream",
                          Metadata={"sha256":sha},IfNoneMatch="*")
    except Exception as exc:
        # R2 condition failure means another object exists. Never overwrite it.
        if getattr(exc,"response",{}).get("ResponseMetadata",{}).get("HTTPStatusCode") != 412:
            raise
        created=False
    download(client,bucket,key,sha,len(data))
    return created


def register(conn, project, source, kind, sha, size, bucket):
    validate(project,source,kind,sha)
    if type(size) is not int or not 0<size<=MAX_BYTES or not BUCKET.fullmatch(bucket):
        raise ValueError("Invalid object metadata")
    key=object_key(project,sha)
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO a7_knowledge.object_refs
            (project_id,source_sha256,kind,object_sha256,byte_size,bucket,object_key)
            VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (project,source,kind,sha,size,bucket,key))
        cur.execute("""SELECT byte_size,bucket,object_key FROM a7_knowledge.object_refs
            WHERE project_id=%s AND source_sha256=%s AND kind=%s AND object_sha256=%s""",
            (project,source,kind,sha))
        if cur.fetchone()!=(size,bucket,key):
            raise ValueError("Object reference conflicts with existing immutable record")
    return key


def put(conn,client,bucket,project,source,kind,path):
    data=read_file(path)
    sha=sha256(data)
    source=sha if kind=="original" and source is None else source
    if source is None:
        raise ValueError("Derived object requires original --source SHA256")
    validate(project,source,kind,sha)
    key=object_key(project,sha)
    created=upload(client,bucket,key,data)
    register(conn,project,source,kind,sha,len(data),bucket)
    return {"project":project,"sourceSha256":source,"kind":kind,"objectSha256":sha,
            "size":len(data),"objectKey":key,"created":created}


def get(conn,client,bucket,project,source,kind,sha,path):
    validate(project,source,kind,sha)
    with conn.cursor() as cur:
        cur.execute("""SELECT byte_size,bucket,object_key FROM a7_knowledge.object_refs
            WHERE project_id=%s AND source_sha256=%s AND kind=%s AND object_sha256=%s""",
            (project,source,kind,sha))
        row=cur.fetchone()
    if row is None or row[1]!=bucket or row[2]!=object_key(project,sha):
        raise ValueError("No compatible object reference")
    data=download(client,bucket,row[2],sha,row[0])
    # Write only after verification. Never overwrite local files.
    with Path(path).open("xb") as stream:
        stream.write(data)
    return {"objectSha256":sha,"size":len(data),"verified":True}


def smoke(conn,client,bucket):
    """Explicit tiny live write/read/delete probe. Database changes roll back."""
    status=check_db(conn)
    project="probe_"+uuid.uuid4().hex
    data=("A7 service probe "+project).encode("ascii")
    sha=sha256(data)
    # Probe-only key is separate from every production content-addressed object.
    key="v1/probes/"+project
    created=False
    try:
        client.put_object(Bucket=bucket,Key=key,Body=data,
                          ContentType="application/octet-stream",IfNoneMatch="*")
        created=True
        if download(client,bucket,key,sha,len(data)) != data:
            raise ValueError("R2 probe roundtrip failed")
        payload={"contract":semantic.CONTRACT,"projectId":project,"knowledgeId":"probe",
                 "category":"objects","label":"probe hat","tags":["hat"],
                 "sourceSha256":sha,"evidence":{"probe":True},"geometry":None,"reviewStatus":"observed"}
        revision=semantic.store(conn,payload)
        matches=semantic.search_db(conn,project,"hat")
        if len(matches)!=1 or matches[0]["revision"]!=revision:
            raise ValueError("Vector roundtrip failed")
        # Register a synthetic metadata row only; rollback means no dangling reference.
        register(conn,project,sha,"original",sha,len(data),bucket)
    finally:
        try:
            conn.rollback()
        finally:
            if created:
                client.delete_object(Bucket=bucket,Key=key)
                try:
                    client.head_object(Bucket=bucket,Key=key)
                except Exception as exc:
                    if getattr(exc,"response",{}).get("ResponseMetadata",{}).get("HTTPStatusCode") != 404:
                        raise
                else:
                    raise ValueError("Probe object still exists after deletion")
    return {**status,"r2Roundtrip":True,"databaseRoundtrip":True,"probeCleanupVerified":True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for command in ("init","check","smoke"):
        sub.add_parser(command)
    for command in ("put","get"):
        p=sub.add_parser(command)
        p.add_argument("--project",required=True)
        p.add_argument("--source",required=command=="get")
        p.add_argument("--kind",choices=sorted(KINDS),required=True)
        p.add_argument("--file",type=Path,required=True)
        if command=="get":
            p.add_argument("--sha256",required=True)
    args=parser.parse_args()
    try:
        with database(migration=args.command=="init") as conn:
            if args.command=="init":
                result=initialize(conn)
            else:
                client,bucket=r2_client()
                if args.command=="check":
                    result=check_db(conn)
                    client.head_bucket(Bucket=bucket)
                    result["r2Reachable"]=True
                elif args.command=="smoke":
                    result=smoke(conn,client,bucket)
                elif args.command=="put":
                    result=put(conn,client,bucket,args.project,args.source,args.kind,args.file)
                else:
                    result=get(conn,client,bucket,args.project,args.source,args.kind,args.sha256,args.file)
        print(json.dumps(result,sort_keys=True))
        return 0
    except Exception as exc:
        # No exception messages from SDKs or database drivers in shared logs.
        parser.exit(2,"A7 service operation failed ("+type(exc).__name__+"); verify configuration, permissions and service availability.\n")


if __name__=="__main__":
    raise SystemExit(main())
