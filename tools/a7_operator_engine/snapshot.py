"""Import only a reviewed, offline, quiescent tree into private work/."""
import hashlib
import os
from pathlib import Path
import stat

from ..a7_execution_environment.workspace import READ_FLAGS, canonical, digest, require


def manifest(source, target=None):
    source = Path(source)
    require(source.is_absolute() and source.resolve(strict=True) == source, "unsafe snapshot root")
    if target is not None:
        require(not target.is_relative_to(source) and not source.is_relative_to(target),
                "overlapping snapshot")
    entries = {}

    def fail(error):
        raise error

    for directory, dirs, files, fd in os.fwalk(source, onerror=fail):
        relative = Path(directory).relative_to(source)
        for name in dirs + files:
            path = relative / name
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if stat.S_ISDIR(info.st_mode):
                if target is not None:
                    (target / path).mkdir(mode=0o700)
                entries[str(path)] = None
                continue
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "unsafe snapshot entry")
            with os.fdopen(os.open(name, READ_FLAGS, dir_fd=fd), "rb") as stream:
                require(os.path.samestat(info, os.fstat(stream.fileno())), "changed input")
                sha = hashlib.sha256()
                if target is None:
                    sha = hashlib.file_digest(stream, "sha256")
                else:
                    with (target / path).open("xb") as out:
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            sha.update(block)
                            out.write(block)
                        out.flush()
                        os.fsync(out.fileno())
                entries[str(path)] = sha.hexdigest()
        if target is not None:
            dest = os.open(target / relative, os.O_DIRECTORY | os.O_RDONLY)
            try:
                os.fsync(dest)
            finally:
                os.close(dest)
    return entries


def snapshot(source, target=None):
    return digest(canonical(manifest(source, target)))


def verify(work, plan):
    require(snapshot(work) == plan["snapshot_sha256"], "snapshot mismatch")
    for step in plan["steps"]:
        for path in step["parameters"].get("files", []):
            require((work / path).is_file(), "missing input")
