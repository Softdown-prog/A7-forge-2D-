"""Private, reviewed JSONL manifests, indexed on disk. Never execute sample text."""
import hashlib
import json
from pathlib import PurePosixPath
import re
import sqlite3
from urllib.parse import urlsplit

from ..a7_operator_engine.protocol import fields, identifier
from ..a7_execution_environment.workspace import canonical, digest, require
from .languages import PROFILES, normalized

SCHEMA = "A7_CODE_SAMPLE_V1"
SPLITS = ("train", "validation", "test")
TASKS = ("classification", "tool", "diagnosis", "code", "patch")
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_\w{20,}|AKIA[A-Z0-9]{16}|"
                    r"(?i:\b(?:password|api_key|access_token)\s*[:=]\s*['\"]?\S{6,})")
HEX = re.compile("[0-9a-f]{64}")


def decode(line):
    def unique(items):
        require(len(dict(items)) == len(items), "duplicate field")
        return dict(items)
    return json.loads(line, object_pairs_hook=unique)


def artifact(role, name, text):
    return dict(role=role, path=name, text=text, sha256=digest(text.encode()))


def seal(record):
    return dict(record, sha256=digest(canonical(record["artifacts"])))


def validate(row, licenses):
    fields(row, ("schema", "sample_id", "origin", "project_family", "revision", "path",
                 "license", "license_evidence", "language", "category", "sha256", "artifacts",
                 "validation", "privacy_review", "approval", "group_id", "split", "inputs", "targets"))
    require(row["schema"] == SCHEMA and row["language"] in PROFILES
            and row["split"] in SPLITS, "unknown schema, language or split")
    for key in ("sample_id", "category", "project_family", "group_id"):
        identifier(row[key])
    origin = urlsplit(row["origin"])
    require("@" not in origin.netloc, "credential in origin")
    require(origin.scheme in ("https", "a7") and origin.hostname and not origin.username
            and not origin.password and not origin.query and not origin.fragment
            and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", row["revision"]), "unbound source")
    require(row["license"] in licenses and row["license_evidence"] in licenses[row["license"]]
            and bool(row["license_evidence"]), "unreviewed license evidence")
    for k in ("privacy_review", "approval"):
        fields(row[k], ("reviewer", "approved"))
        identifier(row[k]["reviewer"])
        require(row[k]["approved"] is True, "quarantined")
    fields(row["validation"], ("tool", "version", "image", "policy", "outcome", "evidence"))
    require(all(isinstance(v, str) and v.strip() for v in row["validation"].values())
            and HEX.fullmatch(row["validation"]["evidence"]), "invalid validation")
    require(not SECRET.search(canonical(row).decode()), "possible credential")
    require(type(row["inputs"]) is list and row["inputs"] and type(row["targets"]) is dict
            and row["targets"] and set(row["targets"]) <= set(TASKS), "invalid roles")
    refs = row["inputs"] + list(row["targets"].values())
    require(len(set(refs)) == len(refs) == len(row["artifacts"])
            and row["sha256"] == digest(canonical(row["artifacts"])), "overlap or wrong digest")
    for name in refs:
        a = row["artifacts"][name]
        fields(a, ("role", "path", "text", "sha256"))
        path = PurePosixPath(a["path"])
        require(path.parts and not path.is_absolute() and ".." not in path.parts
                and "\\" not in a["path"] and str(path) == a["path"], "unsafe path")
        require(a["role"] == ("input" if name in row["inputs"] else "target")
                and a["text"] and not SECRET.search(a["text"])
                and a["sha256"] == digest(a["text"].encode()), "invalid artifact")
    require(row["artifacts"][row["inputs"][0]]["path"] == row["path"], "wrong entry")
    input_hashes = {row["artifacts"][i]["sha256"] for i in row["inputs"]}
    for task in ("code", "patch"):
        if task in row["targets"]:
            require(row["artifacts"][row["targets"][task]]["sha256"] not in input_hashes,
                    "generation answer copied to input")
    return row


def inputs(row):
    return [(row["artifacts"][i]["path"], row["artifacts"][i]["text"]) for i in row["inputs"]]


def target(row, task):
    return row["artifacts"][row["targets"][task]]["text"]


def shingles(language, text):
    tokens = normalized(language, text)
    return {digest(canonical(tokens[i:i+5])) for i in range(max(1, len(tokens)-4))}


class Corpus:
    """Reject cross-split links, including near matches through a disk posting list."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS samples(id TEXT PRIMARY KEY, split TEXT, data TEXT);
        CREATE TABLE IF NOT EXISTS links(key TEXT PRIMARY KEY, split TEXT);
        CREATE TABLE IF NOT EXISTS grams(key TEXT, file TEXT, split TEXT, size INT,
                                         PRIMARY KEY(key,file));
        CREATE INDEX IF NOT EXISTS sample_split ON samples(split,id);
        CREATE TEMP TABLE query(key TEXT PRIMARY KEY);
        """)

    def ingest(self, rows, licenses):
        with self.db:
            for row in rows:
                validate(row, licenses)
                split = row["split"]
                for field in ("project_family", "group_id", "origin"):
                    self._link(field + ":" + row[field].casefold(), split)
                files = inputs(row) + [("", target(row, t)) for t in ("code", "patch")
                                       if t in row["targets"]]
                for path, text in files:
                    key = digest(text.encode())
                    self._link("file:" + key, split)
                    tokens = shingles(row["language"], text)
                    self.db.execute("DELETE FROM query")
                    self.db.executemany("INSERT INTO query VALUES(?)", ((t,) for t in tokens))
                    clash = self.db.execute("""SELECT g.file FROM query q JOIN grams g ON q.key=g.key
                        WHERE g.split<>? GROUP BY g.file
                        HAVING count(*)*1.0 / (max(g.size)+?-count(*)) >= 0.8 LIMIT 1""",
                                            (split, len(tokens))).fetchone()
                    require(not clash, "near duplicate across splits: " + row["sample_id"]
                            + " / family " + row["project_family"])
                    self.db.executemany("INSERT OR IGNORE INTO grams VALUES(?,?,?,?)",
                                        ((t, key, split, len(tokens)) for t in tokens))
                self.db.execute("INSERT INTO samples VALUES(?,?,?)",
                                (row["sample_id"], split, canonical(row).decode()))

    def _link(self, key, split):
        self.db.execute("INSERT OR IGNORE INTO links VALUES(?,?)", (key, split))
        require(self.db.execute("SELECT split FROM links WHERE key=?", (key,)).fetchone()[0]
                == split, "cross-split linkage")

    def rows(self, split):
        for (data,) in self.db.execute("SELECT data FROM samples WHERE split=? ORDER BY id", (split,)):
            yield decode(data)

    def manifest(self):
        result = {}
        for split in SPLITS:
            sha = hashlib.sha256()
            n = 0
            for row in self.rows(split):
                sha.update(canonical(row))
                n += 1
            result[split] = {"sha256": sha.hexdigest(), "count": n}
        return result
