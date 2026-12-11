#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export A7_RUNTIME_IMAGE="${1:?Supply the tested local image}"
run="a7-runtime-test-$$"
export A7_RUNTIME_CONTAINER="$run"
scratch=$(mktemp -d)
compose=(docker compose --project-name "$run" -f compose.yaml)
network="$run-knowledge"
database="$run-db"

cleanup() {
    "${compose[@]}" down --volumes --timeout 5 >/dev/null 2>&1 || true
    docker rm -f -v "$database" >/dev/null 2>&1 || true
    docker network rm "$network" >/dev/null 2>&1 || true
    rm -r "$scratch"
}
trap cleanup EXIT

# Check the real Docker build includes all relocated runtime modules before training.
docker run --rm --network none --entrypoint python "$A7_RUNTIME_IMAGE" -c '
from importlib.util import find_spec
from pathlib import Path
import a7_runtime
root = Path(a7_runtime.__file__).resolve().parent
for name in ("native_neural", "neural", "neural_backup", "neural_engine", "neural_exchange", "neural_incremental", "organic_campaign", "part_classifier"):
    expected = root / "neural_core" / (name + ".py")
    spec = find_spec("a7_runtime." + name)
    assert expected.is_file() and spec and Path(spec.origin).resolve() == expected, name
    assert not (root / (name + ".py")).exists(), name
'
# Isolated CPU smoke, no network, with the same memory gate as production training.
docker run --rm -i --network none --memory 640m --memory-swap 640m --cpus .75 --pids-limit 48 \
    --entrypoint python -e A7_NEURAL_BACKEND=numpy -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 \
    "$A7_RUNTIME_IMAGE" - < tests/neural_smoke.py
# Run the image-dependent classifier integration suite in the installed wheel.
docker run --rm -i --network none --memory 640m --memory-swap 640m --cpus .75 --pids-limit 48 \
    --entrypoint python -e A7_NEURAL_BACKEND=python -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 \
    "$A7_RUNTIME_IMAGE" - < tests/part_classifier_smoke.py
"${compose[@]}" config --quiet
A7_RUNTIME_DB_NETWORK="$network" A7_RUNTIME_SECRETS_DIR="$scratch" \
A7_RUNTIME_PANEL_DIR="$scratch/panel" A7_RUNTIME_INBOX_DIR="$scratch/inbox" \
    "${compose[@]}" -f compose.production.yaml --profile migration config --format json |
    python3 -c '
import json, sys
config = json.load(sys.stdin)
runtime, migration = (config["services"][name] for name in ("runtime", "migrate"))
assert config["networks"]["knowledge"]["external"]
assert not runtime.get("ports") and not migration.get("ports")
assert {secret["source"] for secret in runtime["secrets"]} == {
    "A7_KNOWLEDGE_DSN", "A7_R2_ENDPOINT", "A7_R2_ACCESS_KEY_ID", "A7_R2_SECRET_ACCESS_KEY"}
assert {secret["source"] for secret in migration["secrets"]} == {"A7_KNOWLEDGE_MIGRATION_DSN"}
'
"${compose[@]}" up --detach --wait --wait-timeout 45
runtime() { "${compose[@]}" exec -T runtime python -m a7_runtime "$@"; }

"${compose[@]}" exec -T runtime python -c     'import boto3, os, psycopg, sys, PIL, visitor_forge_2d; assert sys.prefix == "/opt/a7/venv"; assert os.getuid() == 10001; print(PIL.__version__, psycopg.__version__, boto3.__version__)'
"${compose[@]}" exec -T runtime python -c '
from importlib.resources import files
from a7_runtime.drive import job
assert job.MAX_BYTES == 8388608
assert files("visitor_forge_2d").joinpath("reference_analysis/drive_observations.sql").is_file()
'
if runtime drive-scan; then
    echo 'Drive ingestion unexpectedly enabled' >&2
    exit 1
fi
"${compose[@]}" exec -T runtime a7-forge-2d --help >/dev/null
"${compose[@]}" exec -T runtime python -m visitor_forge_2d.volume_masks --help >/dev/null
docker inspect --format '{{.HostConfig.RestartPolicy.Name}} {{.HostConfig.ReadonlyRootfs}} {{len .HostConfig.PortBindings}}'     "$A7_RUNTIME_CONTAINER" | grep -Fx 'unless-stopped true 0'

runtime pause
if printf '%s' '{"version":1,"key":"bad","operation":"generate","preset":"../../etc/passwd"}' | runtime submit; then
    echo 'unexpected acceptance of invalid input' >&2
    exit 1
fi
if printf '%s' '{"version":1,"key":"paused","operation":"generate","preset":"orb"}' | runtime submit; then
    echo 'unexpected acceptance while paused' >&2
    exit 1
fi
runtime resume

declare -A expected=(
    [generate]='lhs_vending_machine_study.png'
    [spritesheet]='projectile_orb_spritesheet.png'
    [masks]='masks.json'
    [vectorize]='geometry.json'
    [import-plan]='import-plan.json'
    [search]='matches.json'
)
for pair in 'generate lhs-vending' 'spritesheet orb' 'masks pirate' 'vectorize knight' 'import-plan terrania' 'search terrania-local'; do
    read -r op preset <<< "$pair"
    job=$(python3 - "$op" "$preset" <<'PY' | runtime submit
import json, sys
op, preset = sys.argv[1:]
data = {"version": 1, "operation": op, "preset": preset, "key": op}
if op == "search":
    data.update(query="madeira", limit=2)
print(json.dumps(data))
PY
)
    echo "$job" | python3 -c 'import json,sys; assert json.load(sys.stdin)["status"] in ("queued","running")'
done

for op in generate spritesheet masks vectorize import-plan search; do
    deadline=$((SECONDS + 120))
    while :; do
        receipt=$(runtime status --key "$op")
        state=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])' <<< "$receipt")
        if [[ "$state" == succeeded ]]; then
            python3 -c 'import json,sys; r=json.load(sys.stdin); assert sys.argv[1] in r["result"]["files"], r; assert len(r["logs"]) == 3'                 "${expected[$op]}" <<< "$receipt"
            echo "runtime task $op succeeded"
            break
        fi
        if [[ "$state" == failed || "$SECONDS" -ge "$deadline" ]]; then
            echo "$receipt" >&2
            exit 1
        fi
        sleep 1
    done
done

runtime pause
"${compose[@]}" up --detach --force-recreate --wait --wait-timeout 45
runtime summary | python3 -c 'import json,sys; r=json.load(sys.stdin); assert r["paused"] and r["succeeded"] == 6'
runtime resume
printf '%s' '{"version":1,"key":"generate","operation":"generate","preset":"lhs-vending"}' | runtime submit |
    python3 -c 'import json,sys; r=json.load(sys.stdin); assert r["duplicate"] and r["status"] == "succeeded"'

cat > "$scratch/unhealthy.yaml" <<'YAML'
services:
  runtime:
    environment:
      A7_RUNTIME_REQUIRE_SERVICES: "1"
    healthcheck:
      interval: 1s
      timeout: 2s
      start_period: 1s
      retries: 1
YAML
if "${compose[@]}" -f "$scratch/unhealthy.yaml" up --detach --wait --wait-timeout 25; then
    echo 'dependency healthcheck unexpectedly passed without credentials' >&2
    exit 1
fi
docker inspect --format '{{.State.Health.Status}}' "$A7_RUNTIME_CONTAINER" | grep -Fx unhealthy
"${compose[@]}" up --detach --wait --wait-timeout 45
runtime summary | python3 -c 'import json,sys; assert json.load(sys.stdin)["succeeded"] == 6'

docker network create --internal "$network" >/dev/null
docker run -d --name "$database" --network "$network" --network-alias pg \
    -e POSTGRES_PASSWORD=fixture-only -e POSTGRES_DB=a7_forge \
    pgvector/pgvector:pg18-bookworm@sha256:a4ef0e037c156e06c65a59e5633ef42cb70bf7c4008a48b2d36ebad76aa34784 >/dev/null
deadline=$((SECONDS + 60))
until docker exec "$database" pg_isready -h 127.0.0.1 -U postgres -d a7_forge >/dev/null; do
    if (( SECONDS >= deadline )); then
        docker logs "$database"
        exit 1
    fi
    sleep 1
done

docker exec -i "$database" psql -X -U postgres -d a7_forge -v ON_ERROR_STOP=1 <<'SQL'
CREATE EXTENSION vector;
CREATE ROLE a7_migration LOGIN PASSWORD 'test-migration';
CREATE ROLE a7_app LOGIN PASSWORD 'test-app';
GRANT CREATE ON DATABASE a7_forge TO a7_migration;
SQL
docker run --rm --network "$network" -e A7_KNOWLEDGE_MIGRATION_DSN='postgresql://a7_migration:test-migration@pg/a7_forge' \
    "$A7_RUNTIME_IMAGE" migrate | python3 -c 'import json,sys; assert json.load(sys.stdin)["referenceGeometrySchema"]'
docker exec -i "$database" psql -X -U postgres -d a7_forge -v ON_ERROR_STOP=1 <<'SQL'
GRANT USAGE ON SCHEMA a7_knowledge TO a7_app;
GRANT SELECT, INSERT ON a7_knowledge.visual_evidence, a7_knowledge.object_refs, a7_knowledge.evidence TO a7_app;
SQL
docker run --rm -i --network "$network" --entrypoint python \
    -e A7_KNOWLEDGE_DSN='postgresql://a7_app:test-app@pg/a7_forge' \
    -e A7_R2_ENDPOINT='https://00000000000000000000000000000000.r2.cloudflarestorage.com' \
    -e A7_R2_ACCESS_KEY_ID=fixture-key -e A7_R2_SECRET_ACCESS_KEY=fixture-secret \
    "$A7_RUNTIME_IMAGE" - < tests/service_probe.py
