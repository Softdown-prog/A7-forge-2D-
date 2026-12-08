"""Give each browser pytest process independent relative outputs and fixtures."""
import os
from pathlib import Path
import tempfile


def pytest_sessionstart(session):
    worker = getattr(session.config, "workerinput", {}).get("workerid")
    if worker is None:
        return
    root = Path.cwd()
    work = Path(tempfile.mkdtemp(prefix="browser-", dir=root.parent))
    (work / "tools").symlink_to(root / "tools", target_is_directory=True)
    out = root / "out/browser-workers" / worker
    out.mkdir(parents=True)
    (work / "out").symlink_to(out, target_is_directory=True)
    session.config.a7_browser_workspace = work


def pytest_runtest_setup(item):
    work = getattr(item.config, "a7_browser_workspace", None)
    if work is not None:
        os.chdir(work)
