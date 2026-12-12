"""One transaction per checkpoint. No SQL transaction spans a tool invocation."""
from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3
import stat
import time

from ..a7_execution_environment.workspace import _directory, require
from .protocol import identifier, positive

DDL = """
CREATE TABLE job(
 singleton INTEGER PRIMARY KEY CHECK(singleton=1), task_id TEXT, plan_sha256 TEXT,
 project TEXT, revision TEXT, image_id TEXT, state TEXT, reason TEXT,
 created REAL, updated REAL, cancel_requested INTEGER DEFAULT 0
);
CREATE TABLE steps(id TEXT PRIMARY KEY, state TEXT, attempts INTEGER DEFAULT 0, reason TEXT);
CREATE TABLE runs(
 seq INTEGER PRIMARY KEY, token TEXT UNIQUE, step TEXT REFERENCES steps(id),
 number INTEGER, tool TEXT, started REAL, finished REAL, elapsed_ms INTEGER,
 receipt_sha256 TEXT, outcome TEXT, classification TEXT, experience_sha256 TEXT,
 review TEXT DEFAULT 'quarantined', reviewer TEXT, reviewed_at REAL,
 UNIQUE(step, number)
);
CREATE TABLE events(
 seq INTEGER PRIMARY KEY, at REAL, step TEXT, previous TEXT, state TEXT, reason TEXT
);
CREATE INDEX recall ON runs(tool,classification,review);
CREATE TABLE reviews(
 seq INTEGER PRIMARY KEY, at REAL, run INTEGER REFERENCES runs(seq), reviewer TEXT, decision TEXT
);
CREATE INDEX steps_state ON steps(state);
"""


@contextmanager
def connect(root, task_id, *, create=False, readonly=False):
    identifier(task_id)
    path = Path(root) / task_id / "operator.sqlite3"
    require(path.is_absolute() and Path(root).resolve() == Path(root), "unsafe root")
    with _directory(root) as parent, _directory(task_id, parent) as task:
        if create:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            os.fsync(task)
        st = path.lstat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == os.geteuid()
                and not st.st_mode & 0o077, "unsafe database")
        db = sqlite3.connect(path.as_uri() + ("?mode=ro" if readonly else "?mode=rw"), uri=True)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            if not readonly:
                db.execute("PRAGMA synchronous=FULL")
            if create:
                db.executescript(DDL)
            yield db
        finally:
            db.close()


def job(db):
    row = db.execute("SELECT * FROM job").fetchone()
    require(row is not None, "incomplete admission")
    return row


def transition(db, state, reason, step=None):
    now = time.time()
    if step is None:
        previous = job(db)["state"]
        db.execute("UPDATE job SET state=?, reason=?, updated=?", (state, reason, now))
    else:
        previous = db.execute("SELECT state FROM steps WHERE id=?", (step,)).fetchone()[0]
        db.execute("UPDATE steps SET state=?, reason=? WHERE id=?", (state, reason, step))
    db.execute("INSERT INTO events(at,step,previous,state,reason) VALUES(?,?,?,?,?)",
               (now, step, previous, state, reason))


def initialize(db, plan, grant):
    now = time.time()
    with db:
        db.execute("""INSERT INTO job(singleton,task_id,plan_sha256,project,revision,image_id,
                   state,created,updated) VALUES(1,?,?,?,?,?,'pending',?,?)""",
                   (plan["task_id"], grant["plan_sha256"], plan["project"], plan["revision"],
                    grant["image_id"], now, now))
        db.executemany("INSERT INTO steps(id,state) VALUES(?,'pending')",
                       [(s["id"],) for s in plan["steps"]])
        transition(db, "ready", "admitted")


def report(db):
    data = dict(job(db))
    del data["singleton"]
    counts = dict(db.execute("SELECT state, count(*) FROM steps GROUP BY state"))
    runs = db.execute("""SELECT count(*),sum(elapsed_ms),count(elapsed_ms),
                       sum(receipt_sha256 IS NOT NULL) FROM runs""").fetchone()
    active = db.execute("SELECT id FROM steps WHERE state IN ('running','validating')").fetchone()
    checkpoint = db.execute("SELECT max(seq) FROM events").fetchone()[0]
    return dict(data, schema="A7_OPERATOR_STATUS_V1", steps=counts,
                completed=counts.get("completed", 0), total=sum(counts.values()),
                active_step=active[0] if active else None, attempts=runs[0],
                measured_ms=runs[1], measured_attempts=runs[2], receipts=runs[3] or 0,
                checkpoint=checkpoint, project_tests_verified=False, training_verified=False,
                cpu_ms=None, peak_memory_bytes=None, sandbox_verified=False)


def status(root, task_id):
    with connect(root, task_id, readonly=True) as db:
        db.execute("BEGIN")
        return report(db)


def page(root, task_id, table="events", after=0, limit=50):
    require(table in ("events", "runs", "steps", "reviews") and type(after) is int and after >= 0
            and positive(limit) <= 500, "invalid page")
    with connect(root, task_id, readonly=True) as db:
        rows = db.execute(f"SELECT rowid AS cursor,* FROM {table} WHERE rowid>? ORDER BY rowid LIMIT ?",
                          (after, limit))
        return [dict(row) for row in rows]


def cancel(root, task_id):
    """Cooperative stop after current receipt, even from a second process."""
    with connect(root, task_id) as db, db:
        db.execute("BEGIN IMMEDIATE")
        state = job(db)["state"]
        if state in ("completed", "failed", "cancelled", "reconciliation_required"):
            return report(db)
        db.execute("UPDATE job SET cancel_requested=1")
        if state in ("ready", "paused", "decision_required"):
            transition(db, "cancelled", "operator_cancel")
        else:
            transition(db, state, "cancel_requested")
        return report(db)
