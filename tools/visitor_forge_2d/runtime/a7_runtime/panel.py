"""Read sanitized, freshness-checked runtime status for the existing host panel."""

import os
from pathlib import Path
import time

from .contract import Rejected, dumps, load
from .worker import MAX_HEARTBEAT_AGE


def snapshot(path):
    try:
        status = load(path.read_bytes(), 4096)
        if status["version"] != 1:
            raise Rejected("unsupported panel contract")
        age = time.time() - status["time"]
        if not -5 <= age <= MAX_HEARTBEAT_AGE:
            return {"version": 1, "healthy": False, "reason": "stale", "time": status["time"]}
        result = {key: status[key] for key in ("version", "healthy", "release", "time", "dependencies",
                                             "paused", "maintenance", "queued", "running", "succeeded", "failed")}
        if "drive" in status:
            fields = ("version", "enabled", "state", "found", "pending", "processed", "duplicates", "failed",
                      "quarantined", "skipped", "partial", "averageSeconds", "evidence", "lastSync",
                      "lastScan", "manualPending", "cpuPercent", "memoryBytes")
            result["drive"] = {key: status["drive"][key] for key in fields}
        if "neural" in status:
            fields = ("version","enabled","state","running","nextAt","steps","maxSteps",
                      "validationMSE","trainSources","validationSources","backupStep","backupSha256")
            result["neural"] = {key: status["neural"][key] for key in fields}
            for key in ("datasetGeneration","retentionBaselineMSE","backend"):
                if key in status["neural"]:
                    result["neural"][key]=status["neural"][key]
        if "organic" in status:
            fields=("version","enabled","state","running","nextAt","completed","total","current","configSha256")
            result["organic"]={key:status["organic"][key] for key in fields}
        return result
    except (OSError, Rejected, KeyError, TypeError):
        return {"version": 1, "healthy": False, "reason": "missing_or_invalid"}


def main():
    path = Path(os.environ.get("A7_RUNTIME_PANEL_STATUS", "/var/lib/a7-runtime-panel/status.json"))
    status = snapshot(path)
    print(dumps(status))
    return 0 if status["healthy"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
