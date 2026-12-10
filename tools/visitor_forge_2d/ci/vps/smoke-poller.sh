#!/usr/bin/env bash
# Infrastructure-only: real Git fixture, fake worker (never performs browser builds).
set -euo pipefail
poll=$(realpath "$(dirname "$0")/a7-vps-ci.sh")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/source"
git -C "$tmp/source" init -q -b main
commit() { git -C "$tmp/source" -c user.name=CI -c user.email=ci@example.invalid commit -q "$@"; }
commit --allow-empty -m initial
cat > "$tmp/check" <<'CHECK'
#!/bin/bash
set -eu
if [[ -n ${A7_CI_PANEL_STATUS_DIR:-} && -d $A7_CI_PANEL_STATUS_DIR ]]; then
  python3 - "$A7_CI_PANEL_STATUS_DIR/status.json" "$2" <<'PY'
import json, sys
with open(sys.argv[1]) as file:
    receipt = json.load(file)
assert set(receipt) == {'version', 'sha', 'status', 'observedAt'}
assert receipt['version'] == 1 and receipt['sha'] == sys.argv[2] and receipt['status'] == 'running'
PY
fi
case ${CHECK_MODE:-} in
  live)
    printf '%s\n' 'A7_CI_EVENT checkout start' 'A7_CI_EVENT checkout pass' 'A7_CI_EVENT unit start' 'SECRET=not-for-panel'
    for ((i=0;i<300;i++)); do
      if [[ -f $A7_CI_STATE/release-fixture ]]; then
        printf '%s\n' 'A7_CI_EVENT unit pass' '1 passed in 0.01s'
        exit 0
      fi
      sleep 0.1
    done
    exit 124 ;;
  noisy) head -c 9437184 /dev/zero; printf 'after-cap\n';;
  deferred) exit 75 ;;
  timed_out) exit 124 ;;
esac
[[ -d "$1/objects" && $2 =~ ^[0-9a-f]{40}$ && -d $5 ]]
[[ $(git --git-dir="$1" rev-parse refs/heads/main) == "$2" ]]
printf 'base=%s\n' "$3"
if git --git-dir="$1" cat-file -e "$2:fail" 2>/dev/null; then exit 9; fi
CHECK
chmod +x "$tmp/check"
export A7_CI_STATE="$tmp/state" A7_CI_REPO="$tmp/source" A7_CI_RUNNER="$tmp/check"
export A7_CI_PANEL_STATUS_DIR="$tmp/panel"
mkdir "$A7_CI_PANEL_STATUS_DIR"
bash "$poll" --once
bash "$poll" --once
[[ $(find "$tmp/state/runs" -mindepth 1 -maxdepth 1 -type d | wc -l) == 1 ]]
first=$(git -C "$tmp/source" rev-parse HEAD)
status() { python3 - "$tmp/state/status.json" "$1" "$2" "$tmp/panel/status.json" <<'PY'
import json,sys
with open(sys.argv[1]) as file:
    data=json.load(file)
assert data["status"]==sys.argv[2] and data["exitCode"]==int(sys.argv[3]), data
assert data["durationSeconds"]>=0 and data["artifacts"] is None
with open(sys.argv[4]) as file:
    receipt = json.load(file)
assert receipt == {'version': 1, 'sha': data['sha'], 'status': data['status'],
                   'observedAt': data['finishedAt']}
PY
}
rc=0
( exec 9>"$tmp/state/lock"; flock -x 9; result=0; bash "$poll" --once || result=$?; exit "$result" ) || rc=$?
[[ $rc == 75 && ! -e $tmp/state/running.json ]]
touch "$tmp/source/fail"
git -C "$tmp/source" add fail
commit -m fail
rc=0; CHECK_MODE=deferred bash "$poll" --once || rc=$?
[[ $rc == 75 && $(cat "$tmp/state/last-attempt") == "$first" ]]
status deferred 75
rc=0; bash "$poll" --once || rc=$?
[[ $rc == 9 && $(cat "$tmp/state/last-green") == "$first" ]]
status failed 9
rc=0; CHECK_MODE=timed_out bash "$poll" --retry || rc=$?
[[ $rc == 124 && $(cat "$tmp/state/last-green") == "$first" ]]
status timed_out 124
git -C "$tmp/source" rm -q fail
commit -m fix
CHECK_MODE=noisy bash "$poll" --once
status passed 0
log=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["log"])' "$tmp/state/status.json")
[[ $(wc -c < "$tmp/state/$log") -lt 8388700 ]]
grep -aq 'output truncated' "$tmp/state/$log"
bash "$poll" --offline
last=$(cat "$tmp/state/last-green")
git -C "$tmp/source" reset --hard "$first" >/dev/null
rc=0; bash "$poll" --once || rc=$?
[[ $rc == 2 && $(cat "$tmp/state/last-green") == "$last" ]]
bash "$poll" --offline
[[ $(cat "$tmp/state/last-green") == "$last" ]]
# A later pruning run keeps an old last green receipt.
old=$(find "$tmp/state/runs" -mindepth 1 -maxdepth 1 -type d -name "$last.*" | head -n 1)
[[ -d $old ]]
for i in $(seq -w 0 32); do mkdir "$tmp/state/runs/$first.ffff$i"; done
for d in "$tmp/state/runs/$last."*; do touch -t 200101010000 "$d"; done
rc=0; CHECK_MODE=timed_out bash "$poll" --offline || rc=$?
[[ $rc == 124 && $(cat "$tmp/state/last-green") == "$last" ]]
[[ $(find "$tmp/state/runs" -mindepth 1 -maxdepth 1 -type d | wc -l) -le 31 ]]
compgen -G "$tmp/state/runs/$last.*/status.json" >/dev/null
[[ -f "$tmp/panel/commits.json" && -f "$tmp/panel/status.json" ]]
python3 - "$tmp/panel" <<'PY'
import json, pathlib, sys
p=pathlib.Path(sys.argv[1]); runs=[json.loads(f.read_text()) for f in p.glob('*.*.json')]
assert runs and all(r['version']==2 and r['project']=='asset-forge-2d' for r in runs)
assert all('base=' not in '\n'.join(r['logs']) for r in runs)
PY
# Exercise the real coordinator's background projection while its child is alive.
CHECK_MODE=live bash "$poll" --offline >"$tmp/live-fixture.log" 2>&1 &
live_pid=$!
python3 - "$tmp/panel" "$last" <<'PY'
import json, pathlib, sys, time
folder=pathlib.Path(sys.argv[1])
for _ in range(200):
    runs=[json.loads(f.read_text()) for f in folder.glob(sys.argv[2]+'.*.json')]
    active=next((r for r in runs if r['status']=='running' and r['currentStage']=='unit'),None)
    if active:
        assert 'A7_CI_EVENT unit start' in active['logs']
        assert not any('SECRET' in line for line in active['logs'])
        (folder.parent/'state'/'live-fixture-id').write_text(active['id'])
        break
    time.sleep(.1)
else:
    raise AssertionError('live projection never observed the fixture process')
PY
touch "$tmp/state/release-fixture"
wait "$live_pid"
python3 - "$tmp/panel" "$tmp/state/live-fixture-id" <<'PY'
import json,pathlib,sys
run_id=pathlib.Path(sys.argv[2]).read_text()
run=json.loads((pathlib.Path(sys.argv[1])/(run_id+'.json')).read_text())
assert run['status']=='passed' and run['exitCode']==0
assert run['logs'].count('A7_CI_EVENT unit start')==1
assert run['logs'].count('A7_CI_EVENT unit pass')==1
assert run['omittedLines']>=1
PY
A7_CI_PANEL_STATUS_DIR="$tmp/missing-panel-directory" bash "$poll" --offline
echo 'SMOKE OK: real Git, lock, dedup, deferral, failure, timeout, bounded logs/retention, offline, rewind refusal and read-only Panel receipt'
