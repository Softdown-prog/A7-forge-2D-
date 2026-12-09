"""Immutable backup/explicit restore of A7-owned CPU training checkpoints."""
import argparse
from contextlib import closing
import hashlib
import json
import math
import os
from pathlib import Path

from .neural import MODEL, SEED, LR, Schedule, digest
from .queue import Queue
from .tasks import APP_DSN, R2, configure_services

PROJECT = "neural_checkpoints"
BUCKET = "a7-forge-knowledge"
CONTRACT = "A7_NEURAL_BACKUP_V1"
MAX_BYTES = 2 * 1024**2
WEIGHT_SHAPES = ((36,24),(24,),(24,12),(12,),(12,24),(24,),(24,36),(36,))


def enabled():
    return os.environ.get("A7_NEURAL_R2_BACKUP","1") == "1"


def valid_number(value):
    return type(value) in (int,float) and math.isfinite(value)


def validate(data,cp):
    if not isinstance(data,dict) or not isinstance(cp,dict):
        raise ValueError("Missing checkpoint or data")
    if data.get("model")!=MODEL or cp.get("model")!=MODEL or cp.get("datasetSha256")!=digest(data):
        raise ValueError("Invalid checkpoint identity")
    if cp.get("seed")!=SEED or cp.get("learningRate")!=LR or cp.get("tensorflow")!="2.21.0":
        raise ValueError("Incompatible checkpoint configuration")
    if type(cp.get("step")) is not int or not 1<=cp["step"]<=100000:
        raise ValueError("Invalid training cursor")
    if cp.get("artApproved") is not False or cp.get("runtimePromotion") is not False:
        raise ValueError("Checkpoint cannot approve art")
    train,valid=data["train"],data["validation"]
    if not isinstance(train,list) or not isinstance(valid,list) or len(train)+len(valid)>512:
        raise ValueError("Invalid dataset size")
    from .neural_incremental import validate as validate_dataset
    validate_dataset(data)
    if data.get("incremental"):
        if not valid_number(cp.get("retentionBaselineMSE")) or not 0<=cp["retentionBaselineMSE"]<=1:
            raise ValueError("Missing retention baseline")
    for key in ("newTrainingMSE","previousNewTrainingMSE"):
        if key in cp and (not valid_number(cp[key]) or not 0<=cp[key]<=1):
            raise ValueError("Invalid new-source training metric")
    if cp.get("trainSources")!=len(train) or cp.get("validationSources")!=len(valid):
        raise ValueError("Invalid source counts")
    for key in ("initialValidationMSE","previousValidationMSE","validationMSE"):
        if not valid_number(cp.get(key)) or not 0<=cp[key]<=1:
            raise ValueError("Invalid loss metric")
    def shape(values,dims):
        if not dims:
            return valid_number(values) and abs(values)<=1e6
        return isinstance(values,list) and len(values)==dims[0] and all(shape(v,dims[1:]) for v in values)
    weights=cp.get("weights")
    if not isinstance(weights,list) or len(weights)!=len(WEIGHT_SHAPES) or not all(
            shape(w,dims) for w,dims in zip(weights,WEIGHT_SHAPES,strict=True)):
        raise ValueError("Invalid neural weights")


def pack(data,cp):
    validate(data,cp)
    raw=json.dumps({"contract":CONTRACT,"dataset":data,"checkpoint":cp},
                   sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if not 0<len(raw)<=MAX_BYTES:
        raise ValueError("Backup exceeds budget")
    return raw


def unpack(raw,source,sha):
    if not 0<len(raw)<=MAX_BYTES or hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError("Backup checksum mismatch")
    payload=json.loads(raw)
    if set(payload)!={"contract","dataset","checkpoint"} or payload["contract"]!=CONTRACT:
        raise ValueError("Unsupported backup contract")
    data,cp=payload["dataset"],payload["checkpoint"]
    validate(data,cp)
    if digest(data)!=source:
        raise ValueError("Dataset identity mismatch")
    return data,cp


def archive(conn,client,bucket,data,cp):
    from visitor_forge_2d import knowledge_services as svc
    if bucket!=BUCKET:
        raise ValueError("Unexpected bucket")
    raw=pack(data,cp)
    source=digest(data)
    sha=svc.sha256(raw)
    key=svc.object_key(PROJECT,sha)
    # Reuse existing immutable object_refs contract: a JSON checkpoint is a report,
    # never an original visual reference or a searchable component.
    svc.upload(client,bucket,key,raw)
    svc.register(conn,PROJECT,source,"report",sha,len(raw),bucket)
    conn.commit()
    return sha


def backup(schedule,data,cp):
    from visitor_forge_2d import knowledge_services as svc
    configure_services((APP_DSN,*R2))
    client,bucket=svc.r2_client()
    with closing(client),svc.database() as conn:
        sha=archive(conn,client,bucket,data,cp)
    schedule.mark_backup(data,cp,sha)
    return sha


def retrieve(conn,client,bucket,source,sha):
    from visitor_forge_2d import knowledge_services as svc
    if bucket!=BUCKET:
        raise ValueError("Unexpected bucket")
    svc.validate(PROJECT,source,"report",sha)
    key=svc.object_key(PROJECT,sha)
    with conn.cursor() as cur:
        cur.execute("""SELECT byte_size,bucket,object_key FROM a7_knowledge.object_refs
            WHERE project_id=%s AND source_sha256=%s AND kind='report' AND object_sha256=%s""",
            (PROJECT,source,sha))
        row=cur.fetchone()
    if row is None or row[1:]!=(bucket,key) or not 0<row[0]<=MAX_BYTES:
        raise ValueError("No compatible registered backup")
    conn.rollback()
    return unpack(svc.download(client,bucket,key,sha,row[0]),source,sha)


def restore(schedule,data,cp,sha):
    # Never replace an existing campaign. Operator must stop worker first.
    validate(data,cp)
    if hashlib.sha256(pack(data,cp)).hexdigest()!=sha:
        raise ValueError("Restore hash mismatch")
    if cp["step"]>schedule.total:
        raise ValueError("Configure campaign limit at least as large as restored step")
    with schedule.queue.transaction() as conn:
        row=conn.execute("SELECT running,data,checkpoint,steps FROM neural_schedule WHERE id=1").fetchone()
        if row["running"] or row["data"] is not None or row["checkpoint"] is not None or row["steps"]:
            raise ValueError("Refusing to overwrite existing campaign")
        conn.execute("""UPDATE neural_schedule SET data=?,checkpoint=?,steps=?,backup_step=?,
            backup_sha=?,result='restored',next_at=0 WHERE id=1""",
            (json.dumps(data,allow_nan=False),json.dumps(cp,allow_nan=False),
             cp["step"],cp["step"],sha))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("restore",))
    parser.add_argument("--dataset-sha",required=True)
    parser.add_argument("--backup-sha",required=True)
    args=parser.parse_args()
    try:
        from .worker import lock
        from visitor_forge_2d import knowledge_services as svc
        queue=Queue(Path(os.environ.get("A7_RUNTIME_STATE","/var/lib/a7-runtime")))
        with lock(queue.root/"worker.lock"):
            queue.initialize()
            schedule=Schedule(queue)
            configure_services((APP_DSN,*R2))
            client,bucket=svc.r2_client()
            with closing(client),svc.database() as conn:
                data,cp=retrieve(conn,client,bucket,args.dataset_sha,args.backup_sha)
            restore(schedule,data,cp,args.backup_sha)
        print(json.dumps({"restored":True,"step":cp["step"],"backupSha256":args.backup_sha}))
        return 0
    except Exception as exc:
        parser.exit(2,"A7 neural restore failed ("+type(exc).__name__+"); check worker, hashes and services.\n")


if __name__=="__main__":
    raise SystemExit(main())
