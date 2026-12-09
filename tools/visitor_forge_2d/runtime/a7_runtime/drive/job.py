"""Bounded child entry point for fixed operations claimed by the local worker."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import resource
import sys
from tempfile import TemporaryDirectory

from visitor_forge_2d.visual_observation import (
    InvalidImage, MAX_PIXELS, MIMES, add_raster_packs, inspect_image, json_bytes,
)

from ..contract import load
from ..queue import Queue, count_env
from ..worker import sync_directory
from .client import Drive, OutOfScope, ResetScan, StopFile, enabled, scope_id
from .state import DriveQueue, PAGES_PER_SLICE
from .storage import persist

MAX_BYTES = 8 * 1024 * 1024


def durable_write(path, contents):
    temp = path.with_suffix(".writing")
    with temp.open("wb") as stream:
        stream.write(contents)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
    sync_directory(path.parent)


def discover(state):
    with Drive() as drive:
        for _ in range(PAGES_PER_SLICE):
            cursor = state.next_folder()
            if cursor is None:
                break
            chain, token, pages = cursor
            try:
                drive.verify_tree(chain)
                listing, next_token, limited = drive.list_page(chain[-1], token)
                drive.verify_tree(chain)
            except OutOfScope:
                if len(chain) == 1:
                    raise
                listing, next_token, limited = [], None, True
            except ResetScan:
                state.defer_scan(state.interval, reset=True)
                return
            if not state.save_page(chain, listing, next_token, pages, limited, MIMES):
                return
    state.defer_scan()


def capture(directory, source, max_bytes):
    """Checkpoint the checked bytes before any writes to remote storage."""
    captured = directory / "captured.json"
    original = directory / "original"
    if captured.is_file():
        validated = load(captured.read_bytes(), 1024)
        with original.open("rb") as stream:
            raw = stream.read(max_bytes + 1)
        digest = sha256(raw).hexdigest()
        if len(raw) != source["size"] or len(raw) > max_bytes or digest != validated["sha256"]:
            raise ValueError("Captured source checksum mismatch")
        return raw, digest

    scratch = directory / "download.partial"
    scratch.unlink(missing_ok=True)
    with Drive() as client:
        client.download(source, scratch, max_bytes)
    raw = scratch.read_bytes()
    digest = sha256(raw).hexdigest()
    os.replace(scratch, original)
    sync_directory(directory)
    durable_write(captured, json_bytes({"sha256": digest}))
    return raw, digest


def prepare(directory, raw, digest, max_pixels):
    """Stage a deterministic manifest before beginning R2/PG reconciliation."""
    checkpoint = directory / "prepared.json"
    if checkpoint.is_file():
        payload = load(checkpoint.read_bytes(), 4 * 1024 * 1024)
        return payload["observation"], payload["vectors"], directory
    report, regions, vectors, assets = inspect_image(raw, digest, max_pixels)
    with TemporaryDirectory(prefix="a7-packs-", dir=directory) as work:
        add_raster_packs(raw, digest, report, regions, assets, work)
    report["descriptorRegions"] = [index for index, _ in vectors]
    assets["report.json"] = ("report", json_bytes(report))
    manifest = []
    for name, (kind, content) in sorted(assets.items()):
        sha = sha256(content).hexdigest()
        durable_write(directory / sha, content)
        manifest.append({"name": name, "kind": kind, "sha256": sha, "size": len(content)})
    observation = {"report": report, "regions": regions, "manifest": manifest}
    durable_write(checkpoint, json_bytes({"observation": observation, "vectors": vectors}))
    return observation, vectors, directory


def process(state):
    job, source = state.active_job()
    directory = state.directory / state.scope / job
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    max_bytes = count_env("A7_GOOGLE_DRIVE_MAX_BYTES", MAX_BYTES, 1, MAX_BYTES)
    max_pixels = count_env("A7_GOOGLE_DRIVE_MAX_PIXELS", MAX_PIXELS, 1, MAX_PIXELS)
    try:
        raw, digest = capture(directory, source, max_bytes)
        duplicate, evidence, coverage = persist(digest, scope_id(), source,
                                                lambda: prepare(directory, raw, digest, max_pixels), max_pixels)
    except StopFile as exc:
        reason = str(exc)
        state.finish_file(job, "quarantined" if reason == "byte_limit" else "skipped", reason)
    except InvalidImage as exc:
        state.finish_file(job, "quarantined", str(exc))
    else:
        state.finish_file(job, "duplicate" if duplicate else "processed",
                          evidence=0 if duplicate else evidence, coverage=coverage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("scan", "process"))
    args = parser.parse_args()
    try:
        if not enabled():
            return 2
        resource.setrlimit(resource.RLIMIT_AS, (448 * 1024 ** 2, 448 * 1024 ** 2))
        resource.setrlimit(resource.RLIMIT_FSIZE, (32 * 1024 ** 2, 32 * 1024 ** 2))
        state = DriveQueue(Queue(Path(os.environ["A7_RUNTIME_STATE"])))
        {"scan": discover, "process": process}[args.operation](state)
    except Exception as exc:
        print(f"Drive operation failed ({type(exc).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
