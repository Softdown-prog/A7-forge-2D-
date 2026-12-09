"""Durable internal work and traversal checkpoints in the runtime's SQLite WAL."""

from contextlib import closing
from hashlib import sha256
import shutil
import time

from ..contract import Rejected, dumps, load
from ..queue import Busy, count_env
from .client import FOLDER, ID, MAX_DEPTH, PAGE_SIZE, file_metadata, root_id

SCHEMA = """
CREATE TABLE IF NOT EXISTS drive_scans (
    scope TEXT PRIMARY KEY,
    next_scan INTEGER NOT NULL DEFAULT 0,
    manual INTEGER NOT NULL DEFAULT 0,
    last_sync INTEGER,
    outcome TEXT,
    limited INTEGER NOT NULL DEFAULT 0,
    failures INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS drive_folders (
    scope TEXT NOT NULL REFERENCES drive_scans(scope),
    folder TEXT NOT NULL,
    chain TEXT NOT NULL,
    token TEXT,
    pages INTEGER NOT NULL DEFAULT 0,
    done INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(scope,folder)
);
CREATE INDEX IF NOT EXISTS drive_frontier ON drive_folders(scope,done);
CREATE TABLE IF NOT EXISTS drive_files (
    scope TEXT NOT NULL REFERENCES drive_scans(scope),
    job TEXT NOT NULL,
    metadata TEXT NOT NULL,
    state TEXT NOT NULL DEFAULT 'pending',
    attempts INTEGER NOT NULL DEFAULT 0,
    ready_at INTEGER NOT NULL DEFAULT 0,
    started INTEGER,
    duration INTEGER,
    evidence INTEGER NOT NULL DEFAULT 0,
    coverage TEXT,
    reason TEXT,
    PRIMARY KEY(scope,job)
);
CREATE INDEX IF NOT EXISTS drive_file_pending ON drive_files(scope,state,ready_at);
CREATE TABLE IF NOT EXISTS drive_active (
    id INTEGER PRIMARY KEY CHECK(id=1),
    scope TEXT NOT NULL REFERENCES drive_scans(scope),
    kind TEXT NOT NULL CHECK(kind IN ('scan','process')),
    job TEXT
);
"""
MAX_ATTEMPTS = 4
MAX_FOLDERS = 512
MAX_PAGES_PER_FOLDER = 128
MAX_PENDING = 128
PAGES_PER_SLICE = 6


def finish_lease(queue, reason, interval=300):
    """Called by the parent after the isolated process is gone, also on recovery."""
    terminal = None
    with queue.transaction() as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='drive_active'").fetchone():
            return
        active = conn.execute("SELECT * FROM drive_active WHERE id=1").fetchone()
        if not active:
            return
        scope, job = active["scope"], active["job"]
        if active["kind"] == "process":
            row = conn.execute("SELECT state,attempts FROM drive_files WHERE scope=? AND job=?",
                               (scope, job)).fetchone()
            if row["state"] == "running":
                attempts = row["attempts"]
                state = "pending" if attempts < MAX_ATTEMPTS else "failed"
                conn.execute("""UPDATE drive_files SET state=?,ready_at=?,duration=max(0,?-started),reason=?
                                WHERE scope=? AND job=?""",
                             (state, int(time.time()) + 5 * 2 ** (attempts - 1),
                              int(time.time()), reason, scope, job))
            else:
                state = row["state"]
            if state != "pending":
                terminal = (queue.root / "drive-staging") / scope / job
        elif conn.execute("SELECT outcome FROM drive_scans WHERE scope=?", (scope,)).fetchone()[0] == "scanning":
            scan = conn.execute("SELECT failures FROM drive_scans WHERE scope=?", (scope,)).fetchone()
            failures = min(MAX_ATTEMPTS, scan["failures"] + 1)
            delay = interval if failures == MAX_ATTEMPTS else 5 * 2 ** (failures - 1)
            conn.execute("UPDATE drive_scans SET outcome='retrying',failures=?,next_scan=? WHERE scope=?",
                         (failures, int(time.time()) + delay, scope))
        conn.execute("DELETE FROM drive_active WHERE id=1")
    if terminal and terminal.exists():
        shutil.rmtree(terminal)


class DriveQueue:
    def __init__(self, queue):
        from visitor_forge_2d.visual_observation import VERSION

        self.queue = queue
        self.root = root_id()
        self.scope = sha256(f"{self.root}/{VERSION}".encode("ascii")).hexdigest()
        self.interval = count_env("A7_GOOGLE_DRIVE_INTERVAL", 300, 10, 86400)
        self.directory = queue.root / "drive-staging"

    def initialize(self):
        with closing(self.queue.connect()) as conn:
            conn.executescript(SCHEMA)
            conn.execute("INSERT OR IGNORE INTO drive_scans(scope) VALUES (?)", (self.scope,))
        self.directory.mkdir(mode=0o700, exist_ok=True)

    def schedule(self):
        with self.queue.transaction() as conn:
            if any(self.queue.controls(conn).values()):
                raise Busy("runtime admissions paused")
            conn.execute("UPDATE drive_scans SET manual=1 WHERE scope=?", (self.scope,))
        return {"scheduled": True}

    def claim(self):
        now = int(time.time())
        with self.queue.transaction() as conn:
            if any(self.queue.controls(conn).values()):
                return None
            scan = conn.execute("SELECT * FROM drive_scans WHERE scope=?", (self.scope,)).fetchone()
            pending = conn.execute("SELECT count(*) FROM drive_files WHERE scope=? AND state='pending'",
                                   (self.scope,)).fetchone()[0]
            if pending <= MAX_PENDING - PAGE_SIZE and (scan["manual"] or now >= scan["next_scan"]):
                conn.execute("UPDATE drive_scans SET manual=0,next_scan=?,outcome='scanning' WHERE scope=?",
                             (now + self.interval, self.scope))
                conn.execute("INSERT INTO drive_active(id,scope,kind) VALUES (1,?,'scan')", (self.scope,))
                return "scan"
            row = conn.execute("""SELECT job FROM drive_files WHERE scope=? AND state='pending'
                                  AND ready_at<=? ORDER BY ready_at,rowid LIMIT 1""",
                               (self.scope, now)).fetchone()
            if row is None:
                return None
            job = row["job"]
            conn.execute("UPDATE drive_files SET state='running',attempts=attempts+1,started=? WHERE scope=? AND job=?",
                         (now, self.scope, job))
            conn.execute("INSERT INTO drive_active VALUES (1,?,'process',?)", (self.scope, job))
            return "process"

    def active_job(self):
        with closing(self.queue.connect()) as conn:
            row = conn.execute("""SELECT f.job,f.metadata FROM drive_active a JOIN drive_files f
                                  ON (a.scope,a.job)=(f.scope,f.job) WHERE a.scope=? AND f.state='running'""",
                               (self.scope,)).fetchone()
        if row is None:
            raise Rejected("no internal Drive job")
        return row["job"], load(row["metadata"], 8192)

    def next_folder(self):
        with self.queue.transaction() as conn:
            pending = conn.execute("SELECT count(*) FROM drive_files WHERE scope=? AND state='pending'",
                                   (self.scope,)).fetchone()[0]
            if any(self.queue.controls(conn).values()) or pending > MAX_PENDING - PAGE_SIZE:
                return None
            row = conn.execute("""SELECT chain,token,pages FROM drive_folders WHERE scope=? AND done=0
                                  ORDER BY rowid LIMIT 1""", (self.scope,)).fetchone()
            if row:
                return load(row["chain"]), row["token"], row["pages"]
            # Completed frontiers are cleared in save_page. Empty means a new sweep.
            conn.execute("INSERT INTO drive_folders(scope,folder,chain) VALUES (?,?,?)",
                         (self.scope, self.root, dumps([self.root])))
            return [self.root], None, 0

    def save_page(self, chain, files, token, pages, limited, supported):
        """Atomically persist a page's admissions and the next page/folder pointer."""
        folder = chain[-1]
        with self.queue.transaction() as conn:
            if token and pages + 1 >= MAX_PAGES_PER_FOLDER:
                token, limited = None, True
            folders = conn.execute("SELECT count(*) FROM drive_folders WHERE scope=?",
                                   (self.scope,)).fetchone()[0]
            for raw in files:
                if not isinstance(raw, dict) or raw.get("trashed") is not False or raw.get("parents") != [folder]:
                    limited = True
                    continue
                mime = raw.get("mimeType")
                file_id = raw.get("id")
                if mime == FOLDER and isinstance(file_id, str) and ID.fullmatch(file_id):
                    if file_id in chain or len(chain) > MAX_DEPTH or folders >= MAX_FOLDERS:
                        limited = True
                        continue
                    inserted = conn.execute("INSERT OR IGNORE INTO drive_folders(scope,folder,chain) VALUES (?,?,?)",
                                            (self.scope, file_id, dumps([*chain, file_id])))
                    folders += inserted.rowcount
                elif isinstance(mime, str) and mime in supported:
                    metadata = file_metadata(raw, chain)
                    if metadata is None:
                        limited = True
                        continue
                    key = sha256(f'{metadata["id"]}/{metadata["version"]}'.encode("ascii")).hexdigest()
                    conn.execute("INSERT OR IGNORE INTO drive_files(scope,job,metadata) VALUES (?,?,?)",
                                 (self.scope, key, dumps(metadata)))
                elif isinstance(mime, str) and mime.startswith("image/"):
                    limited = True
            conn.execute("UPDATE drive_folders SET token=?,pages=pages+1,done=? WHERE scope=? AND folder=?",
                         (token, int(token is None), self.scope, folder))
            if limited:
                conn.execute("UPDATE drive_scans SET limited=1 WHERE scope=?", (self.scope,))
            remaining = conn.execute("SELECT 1 FROM drive_folders WHERE scope=? AND done=0",
                                     (self.scope,)).fetchone()
            if not remaining:
                now = int(time.time())
                conn.execute("DELETE FROM drive_folders WHERE scope=?", (self.scope,))
                conn.execute("""UPDATE drive_scans SET last_sync=?,next_scan=?,failures=0,
                                outcome=CASE WHEN limited THEN 'limited' ELSE 'complete' END,limited=0 WHERE scope=?""",
                             (now, now + self.interval, self.scope))
            return bool(remaining)

    def defer_scan(self, delay=1, *, reset=False):
        with self.queue.transaction() as conn:
            if reset:
                conn.execute("DELETE FROM drive_folders WHERE scope=?", (self.scope,))
            conn.execute("UPDATE drive_scans SET outcome=?,next_scan=?,failures=0 WHERE scope=?",
                         ("retrying" if reset else "waiting", int(time.time()) + delay, self.scope))

    def finish_file(self, job, state, reason=None, evidence=0, coverage=None):
        with self.queue.transaction() as conn:
            conn.execute("""UPDATE drive_files SET state=?,reason=?,duration=max(0,?-started),evidence=?,coverage=?
                            WHERE scope=? AND job=? AND state='running'""",
                         (state, reason, int(time.time()), evidence, coverage, self.scope, job))

    def clean_terminal(self):
        # Recovery after a crash between marking a lease and removing its own local directory.
        for folder in self.directory.iterdir():
            if not folder.is_dir() or len(folder.name) != 64:
                continue
            with closing(self.queue.connect()) as conn:
                for path in folder.iterdir():
                    row = conn.execute("SELECT state FROM drive_files WHERE scope=? AND job=?",
                                       (folder.name, path.name)).fetchone()
                    if path.is_dir() and row and row["state"] not in ("pending", "running"):
                        shutil.rmtree(path)

    def status(self):
        with closing(self.queue.connect()) as conn:
            conn.execute("BEGIN")
            scan = conn.execute("SELECT * FROM drive_scans WHERE scope=?", (self.scope,)).fetchone()
            states = dict(conn.execute("SELECT state,count(*) FROM drive_files WHERE scope=? GROUP BY state",
                                       (self.scope,)))
            avg, evidence, partial = conn.execute(
                """SELECT avg(duration),coalesce(sum(evidence),0),count(CASE WHEN coverage='partial' THEN 1 END)
                   FROM drive_files WHERE scope=? AND state IN ('processed','duplicate','failed','quarantined')""",
                (self.scope,)).fetchone()
            active = conn.execute("SELECT kind FROM drive_active WHERE scope=?", (self.scope,)).fetchone()
            controls = self.queue.controls(conn)
        return {"version": 1, "enabled": True, "state": "maintenance" if controls["maintenance"] else
                "paused" if controls["paused"] else active["kind"] if active else "waiting",
                "found": sum(states.values()), "pending": states.get("pending", 0),
                "processed": states.get("processed", 0), "duplicates": states.get("duplicate", 0),
                "failed": states.get("failed", 0), "quarantined": states.get("quarantined", 0),
                "skipped": states.get("skipped", 0), "partial": partial,
                "averageSeconds": round(avg, 2) if avg is not None else None,
                "evidence": evidence, "lastSync": scan["last_sync"], "lastScan": scan["outcome"],
                "manualPending": bool(scan["manual"])}
