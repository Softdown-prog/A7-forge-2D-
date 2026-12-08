# Heterogeneous native worker batch (V1)

Submit a single JSON object with contract `A7_WORKER_BATCH_V1`, optional integer
`workers` (1–4, default 1), and `jobs` (1–256 entries). Each entry has a unique
lowercase safe `id` and a complete independent `request` of contract
`A7_WORKER_REQUEST_V1` (inspect or render, original recipe and quality settings).

```sh
python -m visitor_forge_2d.volume_worker execute --request batch.json --output out/batch
```

The output must be empty. Render artifacts live in items/<id>; batch-report.json
has ordered per-job outcomes, hashes, queue/wall/CPU timings, throughput and
observed process-lifetime peak RSS (where supported). Peak RSS is not aggregate
memory, and worker count is not a hard RAM limit. Use the existing isolated
runner container/cgroup for hard limits; start with one worker unless a larger
budget is verified. The worker uses a bounded spawn process pool and preserves
recipes unchanged; unsupported shapes fail individually. A crashed process
can break the pool; affected jobs are reported as failed, not silently retried.
Exit 0 means all jobs succeeded, 1 means one or more failed, 2 means invalid
envelope or output. No artistic approval or promotion is implied.

The 82-job test uses distinct synthetic native recipes, not Terrania assets.
Source extraction and conversion without loss plus the actual Terrania stress
run remain separate acceptance requirements in #177.
