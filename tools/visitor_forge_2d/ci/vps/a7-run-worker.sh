#!/usr/bin/env bash
# Trusted host wrapper for one isolated Docker job; do not invoke from a worker.
set -euo pipefail
export LC_ALL=C
compose_dir=$(realpath "$(dirname "$0")")
repo=${1:?cached repository path}
sha=${2:?commit SHA}
base=${3:-}
seconds=${4:?wall time}
attempt=${5:?trusted run path}
[[ $sha =~ ^[0-9a-f]{40}$ && ( -z $base || $base =~ ^[0-9a-f]{40}$ ) ]]
[[ $seconds =~ ^[1-9][0-9]{0,5}$ && -d $repo/objects && -d $attempt ]]
echo 'A7_CI_EVENT admission start' >&2
# A busy host is not a failing commit. Defer without deduping this SHA.
# The maximum profile is 3 GiB; retain the former 2 GiB profile when busy.
requested_workers=${A7_UNIT_WORKERS:-4}
[[ $requested_workers =~ ^[1-4]$ ]] || { echo 'A7_UNIT_WORKERS must be 1..4' >&2; exit 2; }
available=$(awk '$1=="MemAvailable:" {print $2}' /proc/meminfo)
free=$(df -Pk "$attempt" | awk 'NR==2{print $4}')
if (( available < 2202010 || free < 6291456 )); then
  printf 'A7 CI deferred: available RAM=%s KiB, free disk=%s KiB; need 2202010/6291456 KiB\n' "$available" "$free" >&2
  exit 75
fi
if ! command -v python3 >/dev/null || ! timeout 10 docker info --format '{{.ServerVersion}}' >/dev/null; then
  echo 'A7 CI deferred: host Python or Docker unavailable' >&2
  exit 75
fi
# Production and candidate smoke share one actual Docker worker.
worker_lock=${A7_CI_WORKER_LOCK:-/var/lib/a7-independent-ci/worker.lock}
exec 8>"$worker_lock"
flock -n 8 || { echo 'A7 CI deferred: another Docker worker holds the lock' >&2; exit 75; }
export A7_CI_IMAGE=a7-independent-ci:local
if [[ -e $compose_dir/worker.manifest ]]; then
  A7_CI_IMAGE=$("$compose_dir/a7-image.sh") || {
    echo 'A7 CI deferred: retained worker image unavailable or invalid' >&2
    exit 75
  }
fi
echo "A7 worker image=$A7_CI_IMAGE" >&2
base_id=$(timeout 10 docker image inspect --format '{{.Id}}' panel-dev-toolbox:browser 2>/dev/null || true)
worker_base=$(timeout 10 docker image inspect --format '{{index .Config.Labels "io.softdown.a7-ci.chromium-base-id"}}' \
  "$A7_CI_IMAGE" 2>/dev/null || true)
if [[ ! $base_id =~ ^sha256:[0-9a-f]{64}$ || $base_id != "$worker_base" ]]; then
  echo 'A7 CI deferred: worker not built from the current locally approved browser base; will not pull' >&2
  exit 75
fi
parallel_image=$(timeout 10 docker image inspect --format '{{index .Config.Labels "io.softdown.a7-ci.parallel-unit-tests"}}' \
  "$A7_CI_IMAGE" 2>/dev/null || true)
if [[ $parallel_image != 1 ]]; then
  echo 'A7 CI deferred: approved worker image must be rebuilt for parallel tests' >&2
  exit 75
fi
# Recheck after obtaining the shared worker lock; no other A7 job can start.
available=$(awk '$1=="MemAvailable:" {print $2}' /proc/meminfo)
if (( available < 2202010 )); then
  echo 'A7 CI deferred: available RAM below 2.1 GiB after locking' >&2
  exit 75
fi
export A7_CI_JOB_MEMORY=3g A7_UNIT_WORKERS="$requested_workers"
if (( available < 3250586 )); then
  export A7_CI_JOB_MEMORY=2g
  if (( A7_UNIT_WORKERS > 2 )); then export A7_UNIT_WORKERS=2; fi
fi
printf 'A7 CI resource profile: cpu=4 memory=%s unitWorkers=%s availableKiB=%s\n' \
  "$A7_CI_JOB_MEMORY" "$A7_UNIT_WORKERS" "$available" >&2
printf '{"cpuLimit":4,"memoryLimit":"%s","unitWorkers":%s,"availableKiB":%s}\n' \
  "$A7_CI_JOB_MEMORY" "$A7_UNIT_WORKERS" "$available" > "$attempt/resource-profile.json"
export A7_CI_REPOSITORY="$repo"
name=a7-independent-ci-worker
cleanup() {
  local label
  label=$(timeout 10 docker inspect --type container --format '{{index .Config.Labels "io.softdown.a7-independent-ci.worker"}}' "$name" 2>/dev/null) || return 0
  [[ $label == 1 ]] || { echo 'Existing worker name belongs to another service; refusing removal' >&2; return 73; }
  timeout 30 docker rm -f -- "$name" >/dev/null
}
sample_job() {
  local pid path cgroup memory usage cores i
  # Wait for the compose worker to exist; stats are optional if it exits quickly.
  for ((i=0;i<40;i++)); do
    pid=$(timeout 3 docker inspect --type container --format '{{.State.Pid}}' "$name" 2>/dev/null || true)
    if [[ $pid =~ ^[1-9][0-9]*$ && -r /proc/$pid/cgroup ]]; then break; fi
    sleep 1
  done
  [[ $pid =~ ^[1-9][0-9]*$ && -r /proc/$pid/cgroup ]] || return 0
  path=$(sed -n 's/^0:://p' "/proc/$pid/cgroup" 2>/dev/null) || return 0
  [[ $path == /* && $path != / && $path != *..* ]] || return 0
  cgroup=/sys/fs/cgroup$path
  while [[ -r $cgroup/memory.peak && -r $cgroup/cpu.stat ]]; do
    read -r memory < "$cgroup/memory.peak" || break
    usage=$(awk '$1=="usage_usec" {print $2}' "$cgroup/cpu.stat" 2>/dev/null) || break
    cores=$(awk '$1=="max" {print "null"; next} NF==2 {printf "%.3f", $1/$2}' "$cgroup/cpu.max" 2>/dev/null) || break
    [[ $memory =~ ^[0-9]+$ && $usage =~ ^[0-9]+$ && $cores =~ ^(null|[0-9]+\.[0-9]+)$ ]] || break
    printf '{"sampledAt":"%s","memoryPeakBytes":%s,"cpuUsageMicroseconds":%s,"cpuLimit":%s}\n' \
      "$(date -u +%FT%TZ)" "$memory" "$usage" "$cores" > "$attempt/.metrics.tmp"
    mv -f -- "$attempt/.metrics.tmp" "$attempt/metrics.json"
    sleep 1
  done
}
stop_sampler() {
  if [[ -n ${sampler:-} ]]; then kill "$sampler" 2>/dev/null || true; wait "$sampler" 2>/dev/null || true; fi
  rm -f -- "$attempt/.metrics.tmp"
}
# A killed service may leave its isolated worker behind. Only remove a container
# with our exact reserved name and marker, while the coordinator still holds flock.
cleanup
raw="$attempt/.artifacts.partial"
trap 'stop_sampler; cleanup || true; rm -f -- "$raw"' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
echo 'A7_CI_EVENT admission pass' >&2
echo 'A7_CI_EVENT checkout start' >&2
sample_job 8>&- 9>&- &
sampler=$!
# Worker stdout is an archive; stderr (including the tests) reaches the host log.
# Consume at most 24 MiB + one byte to reliably detect truncation, then drain.
set +e
timeout -k 20 "$seconds" docker compose -f "$compose_dir/compose.yaml" \
  run --name "$name" --no-deps --rm -T worker "$sha" "$base" | {
    head -c 25165825
    cat >/dev/null
  } > "$raw"
results=("${PIPESTATUS[@]}")
set -e
rc=${results[0]}
[[ ${results[1]} == 0 ]] || rc=74
echo 'A7_CI_EVENT cleanup start' >&2
# A timeout must not leave the actual Docker job running.
if ! cleanup; then
  echo 'Failed to clean up isolated worker' >&2
  [[ $rc != 0 ]] || rc=73
fi
stop_sampler
sampler=''
size=$(wc -c < "$raw")
if (( size > 25165824 )); then
  echo 'Worker artifacts exceeded 24 MiB; archive discarded, log retained' >&2
elif (( size > 0 )); then
  # Never extract files on the host. Check paths, entry types and archive shape.
  if python3 - "$raw" <<'PY'
from pathlib import PurePosixPath
import sys, tarfile

try:
    count = 0
    with tarfile.open(sys.argv[1], "r:") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if (path.is_absolute() or ".." in path.parts or not path.parts
                    or path.parts[0] != "out" or not (entry.isfile() or entry.isdir())):
                raise ValueError("unsafe type or path")
            count += 1
    if not count:
        raise ValueError("empty archive")
except (tarfile.TarError, OSError, ValueError):
    sys.exit(1)
PY
  then
    mv -f -- "$raw" "$attempt/artifacts.tar"
  else
    echo 'Unsafe or invalid worker artifact archive discarded; log retained' >&2
  fi
fi
echo 'A7_CI_EVENT cleanup pass' >&2
exit "$rc"
