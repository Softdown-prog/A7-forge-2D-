"""Filesystem workspaces, explicit IDs, revision checks and atomic JSON writes.

The root is chosen by the caller. The Git checkout is the shared durable
source; local writer locks do not constitute distributed locks.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile

from .project_contract import fingerprint, project_id, validate_profile, validate_handoff


def _child(root, name):
    path = root/name
    if path.is_symlink():
        raise ValueError("Symlink is not a workspace path")
    return path


def project_path(root, pid):
    return _child(Path(root).resolve(), project_id(pid))


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path, value):
    if path.is_symlink():
        raise ValueError("Symlink is not a workspace path")
    fd, tmp = tempfile.mkstemp(prefix=".a7-",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as out:
            json.dump(value,out,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextmanager
def _locked(path):
    lock = _child(path,".write-lock")
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("Project has an active writer or stale lock") from exc
    try:
        yield
    finally:
        lock.rmdir()


def _load(path):
    data = validate_profile(_read(_child(path,"project.json")))
    if data["id"] != path.name:
        raise ValueError("Profile project ID does not match directory")
    return data


def create(root, profile):
    data = validate_profile(profile)
    if data["revision"] != 1:
        raise ValueError("New project must start at revision 1")
    path = project_path(root,data["id"])
    path.parent.mkdir(parents=True,exist_ok=True)
    path.mkdir()
    try:
        _write(_child(path,"project.json"),data)
    except Exception:
        path.rmdir()
        raise
    return resume(root,data["id"])


def resume(root,pid):
    path = project_path(root,pid)
    profile = _load(path)
    sha = fingerprint(profile)
    checkpoint = _child(path,"handoff.json")
    state = validate_handoff(_read(checkpoint),pid) if checkpoint.exists() else None
    return {"profile":profile,"profileSha256":sha,"handoff":state,
            "handoffSha256":fingerprint(state) if state is not None else None,
            "handoffCurrent":state is not None and state["profileSha256"]==sha}


def revise(root,pid,profile,expected_sha):
    path = project_path(root,pid)
    candidate = validate_profile(profile)
    with _locked(path):
        current = _load(path)
        if fingerprint(current)!=expected_sha:
            raise ValueError("Stale profile revision")
        if candidate["id"]!=pid or candidate["repository"]!=current["repository"]:
            raise ValueError("Cannot change project identity")
        if candidate["revision"]!=current["revision"]+1:
            raise ValueError("Revision must increase by exactly one")
        _write(_child(path,"project.json"),candidate)
        return resume(root,pid)


def checkpoint(root,pid,state,expected_handoff_sha):
    path = project_path(root,pid)
    data = validate_handoff(state,pid)
    with _locked(path):
        current = resume(root,pid)
        if data["profileSha256"]!=current["profileSha256"]:
            raise ValueError("Handoff refers to a stale profile")
        if current["handoffSha256"]!=expected_handoff_sha:
            raise ValueError("Stale handoff; reload before replacing")
        _write(_child(path,"handoff.json"),data)
        return resume(root,pid)


def list_projects(root):
    root = Path(root).resolve()
    if not root.exists():
        return []
    result = []
    for path in sorted(root.iterdir()):
        if path.is_symlink() or not path.is_dir() or not (path/"project.json").is_file():
            continue
        data = resume(root,path.name)
        result.append({"id":path.name,"repository":data["profile"]["repository"],
                       "revision":data["profile"]["revision"],
                       "profileSha256":data["profileSha256"]})
    return result
