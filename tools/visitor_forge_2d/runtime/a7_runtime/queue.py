"""Durable local queue shared by the operator CLI and one leased worker."""

from contextlib import closing, contextmanager
import os
from pathlib import Path
import shutil
import sqlite3
import time
import uuid

from .contract import JOB_ID, KEY, Rejected, dumps, load, validate

SCHEMA_VERSION = 1
MAX_ATTEMPTS = 2
MAX_RESULT_BYTES = 8 * 1024 * 1024
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    key TEXT NOT NULL UNIQUE,
    request TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
    attempts INTEGER NOT NULL DEFAULT 0,
    created INTEGER NOT NULL,
    updated INTEGER NOT NULL,
    result TEXT
);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, created, id);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    time INTEGER NOT NULL,
    message TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS events_job ON events(job_id, id);
CREATE TABLE IF NOT EXISTS controls (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    paused INTEGER NOT NULL DEFAULT 0,
    maintenance INTEGER NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO controls(id) VALUES (1);
"""


class Busy(Rejected):
    pass


def count_env(name, default, low, high):
    value = int(os.environ.get(name, default))
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value


class Queue:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.results = self.root / "results"
        self.results.mkdir(mode=0o700, exist_ok=True)
        self.staging = self.root / "staging"
        self.staging.mkdir(mode=0o700, exist_ok=True)
        self.db = self.root / "queue.sqlite3"
        self.max_queued = count_env("A7_RUNTIME_MAX_PENDING", 24, 1, 100)
        self.max_jobs = count_env("A7_RUNTIME_MAX_RECORDS", 128, 1, 500)

    def connect(self):
        conn = sqlite3.connect(self.db, timeout=5, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    def initialize(self):
        with closing(self.connect()) as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                conn.execute("PRAGMA journal_mode=WAL")
                conn.executescript(f"BEGIN IMMEDIATE; {SCHEMA} PRAGMA user_version={SCHEMA_VERSION}; COMMIT;")
            elif version != SCHEMA_VERSION:
                raise Rejected("incompatible queue schema")

    @contextmanager
    def transaction(self):
        with closing(self.connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
                conn.commit()
            except BaseException:
                conn.rollback()
                raise

    @staticmethod
    def event(conn, job_id, message):
        conn.execute("INSERT INTO events(job_id,time,message) VALUES (?,?,?)",
                     (job_id, int(time.time()), message))

    @staticmethod
    def controls(conn):
        settings = conn.execute("SELECT paused,maintenance FROM controls WHERE id=1").fetchone()
        return {name: bool(settings[name]) for name in settings.keys()}

    def submit(self, request):
        request = validate(request)
        payload = dumps(request)
        key = request["key"]
        with self.transaction() as conn:
            row = conn.execute("SELECT id,request,status FROM jobs WHERE key=?", (key,)).fetchone()
            if row:
                if row["request"] != payload:
                    raise Rejected("idempotency key already used with a different request")
                return {"id": row["id"], "status": row["status"], "duplicate": True}
            if any(self.controls(conn).values()):
                raise Busy("admissions paused")
            if conn.execute("SELECT count(*) FROM jobs WHERE status IN ('queued','running')").fetchone()[0] >= self.max_queued:
                raise Busy("pending task limit reached")
            if conn.execute("SELECT count(*) FROM jobs").fetchone()[0] >= self.max_jobs:
                raise Busy("task history limit reached")
            job_id = uuid.uuid4().hex
            now = int(time.time())
            conn.execute("INSERT INTO jobs(id,key,request,status,created,updated) VALUES (?,?,?,'queued',?,?)",
                         (job_id, key, payload, now, now))
            self.event(conn, job_id, "queued")
            return {"id": job_id, "status": "queued", "duplicate": False}

    def claim(self):
        with self.transaction() as conn:
            if any(self.controls(conn).values()):
                return None
            row = conn.execute("SELECT id,request FROM jobs WHERE status='queued' ORDER BY created,rowid LIMIT 1").fetchone()
            if row is None:
                return None
            conn.execute("UPDATE jobs SET status='running',attempts=attempts+1,updated=? WHERE id=?",
                         (int(time.time()), row["id"]))
            self.event(conn, row["id"], "started")
            return row["id"], load(row["request"])

    def finish(self, job_id, result, message):
        status = "succeeded" if result is not None else "failed"
        with self.transaction() as conn:
            updated = conn.execute("UPDATE jobs SET status=?,updated=?,result=? WHERE id=? AND status='running'",
                                   (status, int(time.time()), dumps(result) if result is not None else None, job_id))
            if updated.rowcount != 1:
                raise RuntimeError("job is not running")
            self.event(conn, job_id, message)

    def recover(self):
        # Called only under the exclusive worker lock, after the old process tree is gone.
        with self.transaction() as conn:
            for row in conn.execute("SELECT id,attempts FROM jobs WHERE status='running'").fetchall():
                job_id = row["id"]
                self.clean(job_id)
                retry = row["attempts"] < MAX_ATTEMPTS
                conn.execute("UPDATE jobs SET status=?,updated=? WHERE id=?",
                             ("queued" if retry else "failed", int(time.time()), job_id))
                self.event(conn, job_id, "interrupted; queued again" if retry else "interrupted; retry limit reached")
            if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='organic_schedule'").fetchone():
                conn.execute("UPDATE organic_schedule SET running=0,result='interrupted' WHERE running=1")
            # A crash after pruning SQL can leave unreferenced results.
            for path in list(self.results.iterdir()):
                if JOB_ID.fullmatch(path.name) and not conn.execute("SELECT 1 FROM jobs WHERE id=?", (path.name,)).fetchone():
                    shutil.rmtree(path)

    def clean(self, job_id):
        for path in (self.staging / job_id, self.results / job_id):
            if path.exists():
                shutil.rmtree(path)

    def status(self, identity, *, by_key=False):
        pattern, field = (KEY, "key") if by_key else (JOB_ID, "id")
        if not pattern.fullmatch(identity):
            raise Rejected("invalid task identifier")
        with closing(self.connect()) as conn:
            conn.execute("BEGIN")
            row = conn.execute(f"SELECT id,key,status,attempts,created,updated,result FROM jobs WHERE {field}=?",
                               (identity,)).fetchone()
            if row is None:
                raise Rejected("unknown task")
            job = dict(row)
            job["result"] = json_result = row["result"]
            if json_result is not None:
                job["result"] = load(json_result, 65536)
            job["logs"] = [dict(event) for event in conn.execute(
                "SELECT time,message FROM events WHERE job_id=? ORDER BY id", (row["id"],))]
            return job

    def summary(self):
        with closing(self.connect()) as conn:
            conn.execute("BEGIN")
            counts = dict(conn.execute("SELECT status,count(*) FROM jobs GROUP BY status"))
            if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='drive_active'").fetchone():
                # One internal lease counts as running for the updater's existing drain contract.
                counts["running"] = counts.get("running", 0) + conn.execute(
                    "SELECT count(*) FROM drive_active").fetchone()[0]
            if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='neural_schedule'").fetchone():
                counts["running"] = counts.get("running",0) + conn.execute(
                    "SELECT running FROM neural_schedule WHERE id=1").fetchone()[0]
            if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='organic_schedule'").fetchone():
                row=conn.execute("SELECT running FROM organic_schedule WHERE id=1").fetchone()
                counts["running"]=counts.get("running",0)+(row[0] if row else 0)
            return {**self.controls(conn), **{state: counts.get(state, 0) for state in
                    ("queued", "running", "succeeded", "failed")}}

    def set_control(self, control, enabled):
        # Callers select one of two fixed fields; no user-provided SQL.
        columns = {"paused": "paused", "maintenance": "maintenance"}
        with self.transaction() as conn:
            conn.execute(f"UPDATE controls SET {columns[control]}=? WHERE id=1", (int(enabled),))
            return self.controls(conn)

    def prune(self):
        cutoff = int(time.time()) - 30 * 86400
        with self.transaction() as conn:
            rows = conn.execute("DELETE FROM jobs WHERE status IN ('succeeded','failed') AND updated<? RETURNING id",
                                (cutoff,)).fetchall()
        for row in rows:
            self.clean(row["id"])
        return len(rows)
