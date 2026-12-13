"""Local administrative CLI. Training and inference never authorize tool execution."""
import argparse
import json
from pathlib import Path
import subprocess

from . import campaign, corpus, languages, pilot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("capabilities")
    for name in ("pilot", "catalog", "train", "evaluate", "manifest", "predict", "history"):
        p = sub.add_parser(name)
        if name in ("pilot", "catalog", "train"):
            p.add_argument("directory", type=Path)
        if name in ("train", "manifest", "evaluate"):
            p.add_argument("jsonl", type=Path)
            p.add_argument("--licenses", type=Path, required=True)
        if name in ("evaluate", "predict", "history"):
            p.add_argument("artifact", type=Path)
            p.add_argument("sha256")
        if name == "predict":
            p.add_argument("language", choices=languages.PROFILES)
            p.add_argument("source", type=Path)
        if name == "train":
            p.add_argument("--config", type=Path, required=True)
            p.add_argument("--epochs", type=int, required=True)
            p.add_argument("--resume", type=Path)
            p.add_argument("--pin")
    a = parser.parse_args()
    if a.action == "capabilities":
        return {k: dict(extension=v[0], tool=v[1], execution_authorized=False)
                for k, v in languages.PROFILES.items()}
    if a.action == "catalog":
        return list(campaign.catalog(a.directory))
    if a.action == "history":
        return campaign.load(a.artifact, a.sha256)["history"]
    if a.action == "pilot":
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        jobs = [("classification", [lang]) for lang in languages.PROFILES]
        jobs.extend((t, ["python", "typescript"]) for t in ("tool", "diagnosis", "patch"))
        return [pilot.pilot(a.directory/task/"-".join(langs), campaign.config(task, langs, revision))
                for task, langs in jobs]
    if a.action == "predict":
        model = campaign.restore(a.artifact, a.sha256)
        if a.language not in model.config["languages"]:
            raise ValueError("untrained language")
        output, confidence = model.predict(a.language, [(a.source.name, a.source.read_text())],
                                           model.config["threshold"], model.config["max_tokens"])
        return dict(output=output, confidence=confidence, execution_authorized=False)
    db = corpus.Corpus("")  # temporary disk database
    try:
        with a.jsonl.open() as stream:
            db.ingest(map(corpus.decode, stream), corpus.decode(a.licenses.read_bytes()))
        if a.action == "manifest":
            return db.manifest()
        if a.action == "evaluate":
            data = campaign.load(a.artifact, a.sha256)
            if data["dataset"] != db.manifest():
                raise ValueError("different evaluation data")
            return campaign.evaluate(campaign.restore(a.artifact, a.sha256), db, "test")
        path, sha = campaign.train(db, a.directory, corpus.decode(a.config.read_bytes()),
                                   a.epochs, a.resume, a.pin)
        return dict(path=str(path), sha256=sha)
    finally:
        db.db.close()


if __name__ == "__main__":
    print(json.dumps(main(), allow_nan=False))
