"""One heterogeneous, bounded batch of native volumetric worker requests."""
import concurrent.futures as cf
import json
import multiprocessing
import os
import re
import time
from pathlib import Path

CONTRACT = "A7_WORKER_BATCH_V1"
MAX_JOBS = 256
MAX_WORKERS = 4
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}", re.ASCII)


def _rss():
    try:
        import resource
        import sys
        value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return value if sys.platform == "darwin" else value * 1024
    except (ImportError, AttributeError, OSError):
        return None


def _job(item, destination, queued):
    from .volume_worker import CONTRACT as SINGLE, execute
    started = time.monotonic()
    cpu = time.process_time()
    try:
        request = item["request"]
        if not isinstance(request, dict) or request.get("contract") != SINGLE:
            raise ValueError("Expected single native worker request")
        result = {"status": "ok", "result": execute(request, destination)}
    except Exception as error:
        result = {"status": "error", "errorType": type(error).__name__,
                  "error": str(error)[:500]}
    return {"id": item["id"], **result, "queueSeconds": started - queued,
            "wallSeconds": time.monotonic() - started,
            "cpuSeconds": time.process_time() - cpu,
            "workerPeakRssBytes": _rss()}


def _failed(item, error):
    return {"id": item["id"], "status": "error", "errorType": type(error).__name__,
            "error": str(error)[:500], "queueSeconds": None, "wallSeconds": None,
            "cpuSeconds": None, "workerPeakRssBytes": None}


def execute_batch(request, output=None):
    from .volume_worker import digest
    if (not isinstance(request, dict) or request.get("contract") != CONTRACT
            or set(request) - {"contract", "jobs", "workers"}):
        raise ValueError("Invalid batch envelope")
    jobs = request.get("jobs")
    workers = request.get("workers", 1)
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= MAX_JOBS:
        raise ValueError("Expected 1 to 256 jobs")
    if type(workers) is not int or not 1 <= workers <= MAX_WORKERS:
        raise ValueError("Expected 1 to 4 workers")
    ids = set()
    for item in jobs:
        if not isinstance(item, dict) or set(item) != {"id", "request"}:
            raise ValueError("Invalid batch job envelope")
        name = item["id"]
        if (not isinstance(name, str) or not ID.fullmatch(name) or name in ids
                or re.fullmatch(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])", name)):
            raise ValueError("Invalid or duplicate batch job ID")
        ids.add(name)
    fingerprint = digest(request)
    if output is None:
        raise ValueError("Batch requires explicit output directory for report")
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Batch requires empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    items_dir = output / "items"
    items_dir.mkdir()
    # Honor CPU affinity and caller's explicit worker limit. Container/cgroup
    # memory limits are external; never infer a hard budget from peak RSS.
    available = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    actual = min(workers, len(jobs), max(1, available))
    start = time.monotonic()
    results = [None] * len(jobs)
    # Spawn keeps worker state isolated and portable. Only actual workers'
    # requests are in flight; the entire input is still one batch.
    try:
        with cf.ProcessPoolExecutor(max_workers=actual, mp_context=multiprocessing.get_context("spawn")) as pool:
            pending = {}
            next_index = 0
            while next_index < len(jobs) or pending:
                while next_index < len(jobs) and len(pending) < actual:
                    index = next_index
                    item = jobs[index]
                    try:
                        future = pool.submit(_job, item, items_dir / item["id"], start)
                        pending[future] = index
                    except Exception as error:
                        results[index] = _failed(item, error)
                    next_index += 1
                if pending:
                    done, _ = cf.wait(pending, return_when=cf.FIRST_COMPLETED)
                    for future in done:
                        index = pending.pop(future)
                        try:
                            results[index] = future.result()
                        except Exception as error:
                            results[index] = _failed(jobs[index], error)
    except Exception as error:
        for index, result in enumerate(results):
            if result is None:
                results[index] = _failed(jobs[index], error)
    elapsed = time.monotonic() - start
    succeeded = sum(r["status"] == "ok" for r in results)
    measured = [r["workerPeakRssBytes"] for r in results if r["workerPeakRssBytes"] is not None]
    report = {"contract": "A7_WORKER_BATCH_RESULT_V1", "requestSha256": fingerprint,
              "submitted": len(jobs), "succeeded": succeeded, "failed": len(jobs) - succeeded,
              "workersRequested": workers, "workersUsed": actual,
              "wallSeconds": elapsed, "jobsPerSecond": len(jobs) / max(elapsed, 1e-9),
              "cpuSecondsMeasured": sum(r["cpuSeconds"] or 0 for r in results),
              "maxObservedWorkerPeakRssBytes": max(measured) if measured else None,
              "memoryLimitEnforcedByBatch": False,
              "artApproved": False, "runtimePromotion": False, "items": results}
    tmp = output / "batch-report.tmp"
    tmp.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(output / "batch-report.json")
    return report
