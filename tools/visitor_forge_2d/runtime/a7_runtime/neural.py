"""CPU-only A7 micro-training, with durable SQLite checkpoints and an idle lease."""
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

from .queue import Queue, count_env

MODEL = "a7-neural-shape-v1"
SEED = 729
LR = .05
BATCH = 8
MIN_MEMORY = 1280 * 1024**2


def enabled():
    return os.environ.get("A7_NEURAL_ENABLED", "0") == "1"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def dataset(rows):
    unique, seen = {}, set()
    for sha, values in rows:
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            raise ValueError("Invalid source hash")
        if len(values) != 36 or any(type(v) not in (float, int) or not math.isfinite(v)
                                    or not 0 <= v <= 1 for v in values):
            raise ValueError("Invalid shape descriptor")
        if not .99 <= sum(v*v for v in values) <= 1.01:
            raise ValueError("Expected normalized descriptor")
        identity = digest(values)
        if sha not in unique and identity not in seen:
            unique[sha] = values
            seen.add(identity)
    ordered = sorted(unique.items())
    if len(ordered) < 15:
        return None
    hold = max(3, len(ordered)//5)
    # Source-separated, but not proven family-separated.
    return {"model": MODEL, "train": ordered[hold:], "validation": ordered[:hold]}


def capture_dataset(existing=None):
    from .tasks import configure_services, APP_DSN
    from visitor_forge_2d import knowledge_services as svc, reference_recognition as rec
    from visitor_forge_2d.visual_observation import VERSION
    configure_services((APP_DSN,))
    with svc.database() as conn:
        conn.rollback()
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '10s'")
        with conn.cursor() as cur:
            if existing is not None and (existing.get("extractorVersion")!=VERSION
                    or existing.get("descriptorModel")!=rec.MODEL):
                raise ValueError("Extractor changed; preserve existing campaign")
            excluded=[sha for sha,_ in existing["train"]+existing["validation"]] if existing else []
            cur.execute("""SELECT DISTINCT ON (source_sha256) source_sha256, embedding::text
                FROM a7_knowledge.drive_descriptors WHERE extractor_version=%s AND model=%s
                AND NOT (source_sha256=ANY(%s::text[]))
                ORDER BY source_sha256, region LIMIT 512""", (VERSION, rec.MODEL, excluded))
            rows = [(sha, json.loads(vector)) for sha, vector in cur.fetchall()]
    if existing is not None:
        from .neural_incremental import extend
        return extend(existing,rows)
    data = dataset(rows)
    if data is not None:
        data.update(extractorVersion=VERSION, descriptorModel=rec.MODEL)
    return data


class Schedule:
    def __init__(self, queue, recover=False):
        self.queue = queue
        self.interval = count_env("A7_NEURAL_INTERVAL", 3600, 60, 86400)
        self.steps = count_env("A7_NEURAL_STEPS", 10, 1, 10)
        self.total = count_env("A7_NEURAL_MAX_STEPS", 480, 10, 100000)
        with queue.transaction() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS neural_schedule (
                id INTEGER PRIMARY KEY CHECK(id=1), running INTEGER NOT NULL DEFAULT 0,
                next_at INTEGER NOT NULL DEFAULT 0, result TEXT NOT NULL DEFAULT 'waiting',
                data TEXT, checkpoint TEXT, steps INTEGER NOT NULL DEFAULT 0)""")
            columns={row["name"] for row in conn.execute("PRAGMA table_info(neural_schedule)")}
            if "backup_step" not in columns:
                conn.execute("ALTER TABLE neural_schedule ADD COLUMN backup_step INTEGER NOT NULL DEFAULT 0")
            if "backup_sha" not in columns:
                conn.execute("ALTER TABLE neural_schedule ADD COLUMN backup_sha TEXT")
            if "rejected_dataset" not in columns:
                conn.execute("ALTER TABLE neural_schedule ADD COLUMN rejected_dataset TEXT")
            conn.execute("INSERT OR IGNORE INTO neural_schedule(id) VALUES(1)")
            if recover:
                conn.execute("""UPDATE neural_schedule SET running=0,result='interrupted'
                    WHERE id=1 AND running=1""")

    def claim(self):
        from .neural_backup import enabled as backup_enabled
        # Refuse training at the current 640 MiB limit. No live resource changes.
        try:
            limit = int(Path("/sys/fs/cgroup/memory.max").read_text().strip())
            used = int(Path("/sys/fs/cgroup/memory.current").read_text().strip())
        except (OSError, ValueError):
            return False
        if limit < MIN_MEMORY or limit-used < 1024**3:
            return False
        now = int(time.time())
        with self.queue.transaction() as conn:
            if any(self.queue.controls(conn).values()):
                return False
            return conn.execute("""UPDATE neural_schedule SET running=1,result='running',next_at=?
                WHERE id=1 AND running=0 AND next_at<=?
                  AND (steps<? OR (? AND backup_step<steps))""",
                (now+self.interval, now, self.total, int(backup_enabled()))).rowcount == 1

    def finish(self, result):
        with self.queue.transaction() as conn:
            conn.execute("""UPDATE neural_schedule SET running=0,result=?
                WHERE id=1 AND running=1""", (result,))

    def snapshot(self):
        with self.queue.transaction() as conn:
            row = conn.execute("SELECT data,checkpoint,running FROM neural_schedule WHERE id=1").fetchone()
        if not row["running"]:
            raise ValueError("Training requires scheduler lease")
        return tuple(json.loads(row[k]) if row[k] is not None else None for k in ("data", "checkpoint"))

    def checkpoint(self, data, previous, result):
        # One WAL transaction: dataset, weights, step and metrics commit together.
        # No partial checkpoint can advance the cursor.
        with self.queue.transaction() as conn:
            row = conn.execute("SELECT running,steps,data,checkpoint FROM neural_schedule WHERE id=1").fetchone()
            if not row["running"] or row["steps"] != (previous["step"] if previous else 0):
                raise ValueError("Stale training lease")
            if row["data"] is not None:
                from .neural_incremental import check_extension
                old=json.loads(row["data"])
                if previous is None or digest(json.loads(row["checkpoint"]))!=digest(previous):
                    raise ValueError("Stale previous checkpoint")
                check_extension(old,data)
                if result["datasetSha256"]!=digest(data) or result["step"]<=previous["step"]:
                    raise ValueError("Invalid successor checkpoint")
            conn.execute("""UPDATE neural_schedule SET data=?,checkpoint=?,steps=? WHERE id=1""",
                         (json.dumps(data,allow_nan=False), json.dumps(result,allow_nan=False), result["step"]))

    def rejected_dataset(self):
        with self.queue.transaction() as conn:
            return conn.execute("SELECT rejected_dataset FROM neural_schedule WHERE id=1").fetchone()[0]

    def reject_extension(self,data):
        with self.queue.transaction() as conn:
            conn.execute("UPDATE neural_schedule SET rejected_dataset=? WHERE id=1 AND running=1",
                         (digest(data),))

    def mark_backup(self,data,cp,sha):
        with self.queue.transaction() as conn:
            row=conn.execute("SELECT running,steps,data,checkpoint FROM neural_schedule WHERE id=1").fetchone()
            if (not row["running"] or row["steps"]!=cp["step"]
                    or digest(json.loads(row["data"]))!=digest(data)
                    or digest(json.loads(row["checkpoint"]))!=digest(cp)):
                raise ValueError("Backup acknowledgement does not match checkpoint")
            conn.execute("UPDATE neural_schedule SET backup_step=?,backup_sha=? WHERE id=1",
                         (cp["step"],sha))

    def status(self):
        with self.queue.transaction() as conn:
            row = conn.execute("SELECT running,next_at,result,steps,checkpoint,backup_step,backup_sha,data FROM neural_schedule WHERE id=1").fetchone()
        cp = json.loads(row["checkpoint"]) if row["checkpoint"] else {}
        return {"version":1, "enabled":True, "state":row["result"], "running":bool(row["running"]),
                "nextAt":row["next_at"], "steps":row["steps"], "maxSteps":self.total,
                "validationMSE":cp.get("validationMSE"), "trainSources":cp.get("trainSources",0),
                "validationSources":cp.get("validationSources",0),
                "backupStep":row["backup_step"], "backupSha256":row["backup_sha"],
                "datasetGeneration":(json.loads(row["data"]).get("incremental",{}).get("generation",0)
                                     if row["data"] else 0),
                "retentionBaselineMSE":cp.get("retentionBaselineMSE")}


def train(data, previous, steps, total, previous_data=None):
    # No TensorFlow import in the idle parent or normal render/Drive jobs.
    import tensorflow as tf
    import numpy as np
    tf.keras.utils.set_random_seed(SEED)
    model = tf.keras.Sequential([tf.keras.Input(shape=(36,)),
        tf.keras.layers.Dense(24,activation="relu"),
        tf.keras.layers.Dense(12,activation="relu",name="latent"),
        tf.keras.layers.Dense(24,activation="relu"),
        tf.keras.layers.Dense(36,activation="sigmoid")])
    from . import neural_incremental as inc
    inc.validate(data)
    identity = digest(data)
    expanded = previous is not None and previous["datasetSha256"]!=identity
    if expanded:
        if previous_data is None or digest(previous_data)!=previous["datasetSha256"]:
            raise ValueError("Missing predecessor dataset")
        inc.check_extension(previous_data,data)
    start = 0
    if previous is not None:
        if (previous["model"] != MODEL or (not expanded and previous["datasetSha256"] != identity)
                or previous["tensorflow"] != tf.__version__ or previous["learningRate"] != LR
                or previous["seed"] != SEED):
            raise ValueError("Incompatible checkpoint; preserve old campaign")
        start = previous["step"]
        weights = [np.asarray(v,dtype=np.float32) for v in previous["weights"]]
        if any(not np.isfinite(v).all() for v in weights):
            raise ValueError("Nonfinite weights")
        model.set_weights(weights)
    if type(start) is not int or not 0 <= start <= total or not 1 <= steps <= 10:
        raise ValueError("Invalid training budget")
    train_x = tf.constant([x for _,x in data["train"]],dtype=tf.float32)
    valid_x = tf.constant([x for _,x in data["validation"]],dtype=tf.float32)
    def loss(x):
        return tf.reduce_mean(tf.square(model(x,training=False)-x))
    initial = float(loss(valid_x).numpy())
    retention = previous.get("retentionBaselineMSE",initial) if previous and data.get("incremental") else None
    new_x = train_x[len(previous_data["train"]):] if expanded else None
    new_initial = float(loss(new_x).numpy()) if expanded else None
    end = min(start+steps,total)
    # Plain SGD, no momentum or hidden optimizer state. Cursor selects next batch.
    for step in range(start,end):
        indices = inc.indices(data,step,BATCH)
        x = tf.gather(train_x,indices)
        with tf.GradientTape() as tape:
            value = tf.reduce_mean(tf.square(model(x,training=True)-x))
        gradients = tape.gradient(value,model.trainable_variables)
        for variable,gradient in zip(model.trainable_variables,gradients,strict=True):
            tf.debugging.assert_all_finite(gradient,"nonfinite gradient")
            variable.assign_sub(LR*gradient)
    final = float(loss(valid_x).numpy())
    if not math.isfinite(initial) or not math.isfinite(final):
        raise ValueError("Nonfinite validation loss")
    result = {"model":MODEL, "tensorflow":tf.__version__, "datasetSha256":identity,
            "step":end, "seed":SEED, "learningRate":LR,
            "trainSources":len(data["train"]), "validationSources":len(data["validation"]),
            "initialValidationMSE":previous["initialValidationMSE"] if previous else initial,
            "previousValidationMSE":initial, "validationMSE":final,
            "weights":[v.tolist() for v in model.get_weights()],
            "artApproved":False, "runtimePromotion":False}
    if retention is not None:
        result["retentionBaselineMSE"]=retention
    if expanded:
        result.update(previousNewTrainingMSE=new_initial,newTrainingMSE=float(loss(new_x).numpy()))
    return result


def main():
    if not enabled():
        return 2
    try:
        queue = Queue(Path(os.environ["A7_RUNTIME_STATE"]))
        schedule = Schedule(queue)
        from . import neural_backup
        data, previous = schedule.snapshot()
        # Retry a committed but unarchived checkpoint before advancing.
        if previous is not None and neural_backup.enabled() and schedule.status()["backupStep"]<previous["step"]:
            neural_backup.backup(schedule,data,previous)
            return 4 if previous["step"]>=schedule.total else 0
        if data is None:
            data = capture_dataset()
        if data is None:
            return 3
        from . import neural_incremental as inc
        old=data
        if previous is not None and inc.enabled() and previous["step"]<schedule.total:
            if len(data["train"])+len(data["validation"])<=inc.MAX_SOURCES-inc.MIN_NEW:
                candidate=capture_dataset(data)
                if candidate is not None and digest(candidate)!=schedule.rejected_dataset():
                    data=candidate
        expanded=digest(data)!=digest(old)
        result = train(data,previous,schedule.steps,schedule.total,previous_data=old)
        if not inc.acceptable(result,previous,expanded):
            if expanded:
                schedule.reject_extension(data)
            return 5  # Old weights and cursor remain untouched.
        schedule.checkpoint(data,previous,result)
        if neural_backup.enabled():
            neural_backup.backup(schedule,data,result)
        return 4 if result["step"] == schedule.total else 0
    except Exception as exc:
        print("A7 neural micro-job failed ("+type(exc).__name__+")",file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
