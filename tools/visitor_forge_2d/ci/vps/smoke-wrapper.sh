#!/usr/bin/env bash
# Local fake-Docker transport: no daemon, image or service is installed/changed.
set -euo pipefail
runner=$(realpath "$(dirname "$0")/a7-run-worker.sh")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/cache/objects" "$tmp/run" "$tmp/fixture/out"
printf 'artifact fixture\n' >"$tmp/fixture/out/result.txt"
tar -cf "$tmp/safe.tar" -C "$tmp/fixture" out
ln -s /not-allowed "$tmp/fixture/out/link"
tar -cf "$tmp/unsafe.tar" -C "$tmp/fixture" out
head -c 25165825 /dev/zero >"$tmp/large.tar"
cat > "$tmp/bin/docker" <<'DOCKER'
#!/usr/bin/env bash
set -eu
case "$1" in
 info) exit 0;;
 image)
  if [[ $* == *panel-dev-toolbox:browser ]]; then
   printf 'sha256:%064d\n' 1
  elif [[ $* == *io.softdown.a7-ci.parallel-unit-tests* ]]; then
   printf '%s\n' "${FAKE_PARALLEL_IMAGE:-1}"
  else
   printf 'sha256:%064d\n' "${FAKE_WORKER_BASE:-1}"
  fi;;
 inspect) exit 1;;
 compose)
  [[ ${A7_CI_JOB_MEMORY:-} == "${EXPECTED_MEMORY:-3g}" && ${A7_UNIT_WORKERS:-} == "${EXPECTED_WORKERS:-4}" ]]
  printf 'local simulated test output\n' >&2
  cat "$FAKE_ARTIFACT"
  exit "${FAKE_CODE:-0}";;
 *)
  echo "unexpected fake docker command: $1" >&2
  exit 99;;
esac
DOCKER
# These preserve the production defaults; they only make this fake test portable.
cat > "$tmp/bin/awk" <<'AWK'
#!/bin/sh
case "$*" in
 *MemAvailable*) printf '%s\n' "${FAKE_MEMORY:-9999999}";;
 *) exec /usr/bin/awk "$@";;
esac
AWK
cat > "$tmp/bin/df" <<'DF'
#!/bin/sh
printf 'Filesystem 1024-blocks Used Available Capacity Mounted\nfake 99999999 123 99999876 1%% /\n'
DF
chmod +x "$tmp/bin/"*
export PATH="$tmp/bin:$PATH" A7_CI_WORKER_LOCK="$tmp/worker.lock"
sha=1111111111111111111111111111111111111111
FAKE_ARTIFACT="$tmp/safe.tar" bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run"
cmp "$tmp/safe.tar" "$tmp/run/artifacts.tar"
rm "$tmp/run/artifacts.tar"
FAKE_ARTIFACT="$tmp/unsafe.tar" bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run"
[[ ! -e $tmp/run/artifacts.tar ]]
FAKE_ARTIFACT="$tmp/large.tar" bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run"
[[ ! -e $tmp/run/artifacts.tar ]]
rc=0; FAKE_ARTIFACT="$tmp/safe.tar" FAKE_CODE=9 bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run" || rc=$?
[[ $rc == 9 ]] && cmp "$tmp/safe.tar" "$tmp/run/artifacts.tar"
rc=0; FAKE_MEMORY=1000 bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run" || rc=$?
[[ $rc == 75 ]]
rc=0; FAKE_WORKER_BASE=2 bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run" || rc=$?
[[ $rc == 75 ]]
rc=0; FAKE_PARALLEL_IMAGE=0 bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run" || rc=$?
[[ $rc == 75 ]]
FAKE_MEMORY=2500000 EXPECTED_MEMORY=2g EXPECTED_WORKERS=2 FAKE_ARTIFACT="$tmp/safe.tar" bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run"
grep -q '"memoryLimit":"2g","unitWorkers":2' "$tmp/run/resource-profile.json"
A7_UNIT_WORKERS=1 EXPECTED_WORKERS=1 FAKE_ARTIFACT="$tmp/safe.tar" bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run"
grep -q '"memoryLimit":"3g","unitWorkers":1' "$tmp/run/resource-profile.json"
rc=0; A7_UNIT_WORKERS=0 bash "$runner" "$tmp/cache" "$sha" '' 5 "$tmp/run" || rc=$?
[[ $rc == 2 ]]
echo 'SMOKE OK: artifacts, exits, adaptive profiles and approved image gates'
