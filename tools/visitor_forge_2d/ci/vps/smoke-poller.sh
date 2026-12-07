#!/usr/bin/env bash
# Offline infrastructure smoke; the stub checker is not the A7 test suite.
set -euo pipefail
poll=$(realpath "$(dirname "$0")/a7-vps-ci.sh")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/source"
git -C "$tmp/source" init -q -b main
commit() { git -C "$tmp/source" -c user.name=CI -c user.email=ci@example.invalid commit -q "$@"; }
commit --allow-empty -m initial
cat > "$tmp/check" <<'CHECK'
#!/bin/bash
set -eu
mkdir out
printf '%s\n' "$1" > out/base.txt
if [[ -f fail ]]; then exit 9; fi
CHECK
export A7_CI_STATE="$tmp/state" A7_CI_REPO="$tmp/source" A7_CI_CHECKER="$tmp/check"
bash "$poll" --once
bash "$poll" --once
[[ $(find "$tmp/state/runs" -mindepth 1 -maxdepth 1 -type d | wc -l) == 1 ]]
first=$(git -C "$tmp/source" rev-parse HEAD)
touch "$tmp/source/fail"
git -C "$tmp/source" add fail
commit -m fail
rc=0; bash "$poll" --once || rc=$?
[[ $rc == 9 && $(cat "$tmp/state/last-green") == "$first" ]]
git -C "$tmp/source" rm -q fail
commit -m fix
bash "$poll" --once
bash "$poll" --offline
last=$(cat "$tmp/state/last-green")
git -C "$tmp/source" reset --hard "$first" >/dev/null
rc=0; bash "$poll" --once || rc=$?
[[ $rc == 2 && $(cat "$tmp/state/last-green") == "$last" ]]
echo 'SMOKE OK: startup, dedup, failure, recovery, offline, refusal of rewritten main'
