#!/usr/bin/env bash
# Operator-only: run one explicitly reviewed PR SHA in disposable Git state.
set -euo pipefail
umask 027
export LC_ALL=C
export GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
pr=${1:?PR number}
kind=${2:?head or merge}
expected=${3:?exact reviewed SHA}
[[ $pr =~ ^[1-9][0-9]{0,8}$ && $expected =~ ^[0-9a-f]{40}$ && ( $kind == head || $kind == merge ) ]]
root=$(realpath "$(dirname "$0")")
candidate_root=/var/lib/a7-independent-ci-candidate
production=/var/lib/a7-independent-ci
# Separate from the production cache/last-green; only the worker lock is shared.
install -d -m 0750 -- "$candidate_root" "$production"
exec 7>"$candidate_root/operator.lock"
flock -n 7 || { echo 'Another candidate is already being verified' >&2; exit 75; }
# Keep only the three newest prior attempts; the fourth is this candidate.
mapfile -t old < <(find "$candidate_root" -mindepth 1 -maxdepth 1 -type d   -name 'pr-*.*.*' -printf '%T@ %f\n' | sort -n | head -n -3 | cut -d ' ' -f 2-)
for name in "${old[@]}"; do
  [[ $name =~ ^pr-[0-9]+\.(head|merge)\.[[:alnum:]]{6}$ ]] || continue
  rm -rf -- "$candidate_root/$name"
done
state=$(mktemp -d "$candidate_root/pr-$pr.$kind.XXXXXX")
# Fetch or SHA mismatches never leave an unnecessary bare repository behind.
trap '[[ -f $state/status.json || -f $state/running.json ]] || rm -rf -- "$state"' EXIT
git -c core.hooksPath=/dev/null init -q --bare --initial-branch=main "$state/source.git"
repo=https://github.com/Softdown-prog/A7-forge-2D-.git
git --git-dir="$state/source.git" remote add origin "$repo"
timeout --kill-after=10 300 git -c core.hooksPath=/dev/null --git-dir="$state/source.git" \
  fetch --no-tags --refmap= origin "refs/pull/$pr/$kind"
actual=$(git --git-dir="$state/source.git" rev-parse --verify FETCH_HEAD)
[[ $actual == "$expected" ]] || { echo 'Candidate ref changed; no tests started' >&2; exit 2; }
git --git-dir="$state/source.git" update-ref refs/heads/main "$expected"
chmod -R a+rX -- "$state/source.git"
echo "One-off candidate receipt: $state/status.json"
A7_CI_STATE="$state" A7_CI_REPO="$repo" A7_CI_RUNNER="$root/a7-run-worker.sh" \
  A7_CI_WORKER_LOCK="$production/worker.lock" "$root/a7-vps-ci.sh" --offline
