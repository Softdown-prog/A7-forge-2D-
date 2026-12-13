"""Private local index. Re-audit evidence on use. Signed reviews never grant execution."""
from contextlib import contextmanager
import hmac
import sqlite3

from ..a7_execution_environment.workspace import canonical, digest, require, SHA
from ..a7_operator_engine import protocol, repair_evaluation, repair_memory, repair_recall
from . import corpus
from .languages import normalized

REVIEW = "A7_CORPUS_REVIEW_V1"


def sign(key, experience, reviewer, version, decision, sample_sha256=None):
    """Trusted administrative process only. Secret keys never enter the index."""
    require(isinstance(key, bytes) and len(key) >= 32 and SHA.fullmatch(experience), "invalid key or id")
    require(decision in ("analysis", "export", "revoked", "quarantine"), "invalid decision")
    if decision == "export":
        require(isinstance(sample_sha256, str) and SHA.fullmatch(sample_sha256), "pin sample")
    else:
        require(sample_sha256 is None, "unexpected grant")
    body = dict(schema=REVIEW, experience=experience, reviewer=protocol.identifier(reviewer),
                version=protocol.positive(version), decision=decision, sample_sha256=sample_sha256)
    return dict(body, signature=hmac.digest(key, canonical(body), "sha256").hex())


def authenticate(event, keys):
    reviewer = event["reviewer"]
    require(reviewer in keys, "revoked reviewer")
    expected = sign(keys[reviewer], event["experience"], reviewer, event["version"],
                    event["decision"], event["sample_sha256"])
    require(hmac.compare_digest(canonical(expected), canonical(event)), "bad signature")


@contextmanager
def audited(root, source):
    protocol.fields(source, repair_recall.SOURCE_FIELDS)
    sha = source["experience_sha256"]
    args = [source[k] for k in repair_recall.SOURCE_FIELDS[:-1]]
    with repair_evaluation._compared(root, *args) as (ws, report, context, proposal):
        doc = repair_memory._record(report, context, proposal)
        require(digest(canonical(doc)) == sha and ws.read("outputs", "repair-experience-"+sha+".json",
                sha) == canonical(doc), "wrong experience")
        state, _ = repair_recall._review_state(ws, sha)
        require(state == "reviewed_for_analysis", "legacy quarantine or veto")
        path = proposal["candidate"]["path"]
        raw = (ws.root/ws.task_id/"work"/path).read_bytes()
        require(digest(raw) == doc["before_file_sha256"], "source changed")
        lang = {"python.syntax":"python", "typescript.check":"typescript"}[doc["tool"]]
        text = raw.decode("utf8")
        yield dict(id=sha, language=lang, code=doc["diagnostic_code"], strategy=doc["rule"],
                   outcome=report["status"], structure=digest(canonical(normalized(lang, text))),
                   project=doc["project"], revision=doc["revision"], path=path,
                   before=doc["before_file_sha256"], after=doc["after_file_sha256"],
                   grams=sorted(corpus.shingles(lang, text)))


class Index:
    """Supervisor-owned SQLite cache. Keys and authorized source grants supplied anew."""
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS items(id TEXT PRIMARY KEY,language TEXT,code TEXT,
                strategy TEXT,structure TEXT,metadata BLOB);
            CREATE INDEX IF NOT EXISTS lookup ON items(language,code,strategy,structure);
            CREATE TABLE IF NOT EXISTS decisions(id TEXT REFERENCES items(id),
                version INTEGER,event BLOB,PRIMARY KEY(id,version));
            PRAGMA foreign_keys=ON;
        """)

    def record(self, root, source):
        with audited(root, source) as row, self.db:
            self.db.execute("INSERT OR IGNORE INTO items VALUES(?,?,?,?,?,?)",
                            (row["id"],row["language"],row["code"],row["strategy"],
                             row["structure"],canonical(row)))
            return row["id"]

    def _latest(self, sha):
        row = self.db.execute("SELECT event FROM decisions WHERE id=? ORDER BY version DESC LIMIT 1",
                              (sha,)).fetchone()
        return corpus.decode(row[0]) if row else None

    def review(self, event, keys):
        authenticate(event, keys)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            last = self._latest(event["experience"])
            require(event["version"] == (last["version"]+1 if last else 1), "stale review")
            self.db.execute("INSERT INTO decisions VALUES(?,?,?)",
                            (event["experience"],event["version"],canonical(event)))

    def search(self, root, sources, keys, language, code, strategy=None, structure=None, limit=20):
        protocol.positive(limit)
        found, groups = [], []
        rows = self.db.execute("""SELECT id,metadata FROM items WHERE language=? AND code=?
            AND (? IS NULL OR strategy=?) AND (? IS NULL OR structure=?) ORDER BY id""",
            (language,code,strategy,strategy,structure,structure))
        for sha, metadata in rows:
            event = self._latest(sha)
            if sha not in sources or not event or event["reviewer"] not in keys:
                continue
            authenticate(event, keys)
            require(event["experience"] == sha, "review mismatch")
            if event["decision"] not in ("analysis","export"):
                continue
            with audited(root, sources[sha]) as item:
                require(item["id"] == sha and canonical(item) == metadata, "index drift")
                grams = set(item.pop("grams"))
                identity = item["strategy"], item["outcome"]
                if any(identity == key and len(grams & other) >= .8*len(grams | other)
                       for key, other in groups):
                    continue
                groups.append((identity, grams))
                found.append(dict(item, version=event["version"], execute=False))
                if len(found) == limit:
                    break
        return found

    def export(self, root, source, keys, sample, licenses, destination):
        """Append one independently pinned, reviewed pair into an explicit corpus."""
        sha = source["experience_sha256"]
        corpus.validate(sample, licenses)
        with self.db, audited(root, source) as item:
            self.db.execute("BEGIN IMMEDIATE")
            event = self._latest(sha)
            require(event and event["decision"] == "export", "not approved for export")
            authenticate(event, keys)
            require(event["experience"] == sha and digest(canonical(sample)) == event["sample_sha256"]
                    and sample["validation"]["evidence"] == sha and sample["revision"] == item["revision"]
                    and sample["language"] == item["language"] and sample["path"] == item["path"]
                    and sample["project_family"] == item["project"], "unbound export")
            require(len(sample["inputs"]) == 1 and
                    digest(corpus.inputs(sample)[0][1].encode()) == item["before"], "source mismatch")
            if "patch" in sample["targets"]:
                require(item["outcome"] == "improved_checks"
                        and digest(corpus.target(sample, "patch").encode()) == item["after"],
                        "unverified patch")
            else:
                require(set(sample["targets"]) == {"classification"} and
                        corpus.target(sample, "classification") == item["outcome"], "unbound label")
            destination.ingest([sample], licenses)
            return dict(experience=sha, version=event["version"], sample=sample["sample_id"],
                        sha256=event["sample_sha256"], training_started=False)
