#!/usr/bin/env bash
set -euo pipefail
state=${A7_CI_STATE:-/state}
repo=${A7_CI_REPO:-https://github.com/Softdown-prog/A7-forge-2D-.git}
interval=${A7_CI_INTERVAL:-120}
checker=${A7_CI_CHECKER:-/usr/local/bin/a7-check}
mkdir -p "$state/runs"
state=$(realpath "$state")
checkout="$state/checkout"
export GIT_TERMINAL_PROMPT=0
case ${1:---loop} in
  --loop)
    [[ $interval =~ ^[1-9][0-9]*$ ]]
    while true; do
      "$0" --once || echo "A7 CI cycle exited $?: see status/logs" >&2
      sleep "$interval"
    done ;;
  --once|--retry|--offline) ;;
  *) echo 'Usage: a7-vps-ci [--loop|--once|--retry|--offline]' >&2; exit 2 ;;
esac
mode=${1:---loop}
exec 9>"$state/lock"
flock -n 9 || { echo 'A7 CI already running' >&2; exit 75; }
if [[ ! -d $checkout/.git ]]; then
  [[ $mode != --offline ]]
  # Clone is confined to the dedicated CI volume.
  git clone --no-checkout --single-branch --branch main --filter=blob:none "$repo" "$checkout"
fi
[[ $(git -C "$checkout" remote get-url origin) == "$repo" ]]
if [[ $mode != --offline ]]; then
  # No forced update: unexpected main rewrites require operator review.
  old=$(git -C "$checkout" rev-parse refs/remotes/origin/main)
  git -C "$checkout" fetch --no-tags --refmap= origin refs/heads/main
  new=$(git -C "$checkout" rev-parse FETCH_HEAD)
  git -C "$checkout" merge-base --is-ancestor "$old" "$new" || { echo "Main rewrite refused" >&2; exit 2; }
  git -C "$checkout" update-ref refs/remotes/origin/main "$new" "$old"
else
  export GIT_NO_LAZY_FETCH=1
fi
sha=$(git -C "$checkout" rev-parse refs/remotes/origin/main)
[[ $sha =~ ^[0-9a-f]{40}$ ]]
if [[ $mode == --once && -f $state/last-attempt && $(cat "$state/last-attempt") == "$sha" ]]; then
  exit 0
fi
git -C "$checkout" checkout --detach --force "$sha"
git -C "$checkout" clean -ffdx
base=''
if [[ -f $state/last-green ]]; then
  candidate=$(cat "$state/last-green")
  if [[ $candidate =~ ^[0-9a-f]{40}$ && $candidate != "$sha" ]] &&
     git -C "$checkout" merge-base --is-ancestor "$candidate" "$sha"; then
    base=$candidate
  fi
fi
attempt=$(mktemp -d "$state/runs/$sha.XXXXXX")
started=$(date -u +%FT%TZ)
echo "A7 CI $sha; base=$base; log=$attempt/test.log"
# Child shell owns errexit; capture its real exit status. No Actions API involved.
rc=0
(cd "$checkout"; timeout --kill-after=30s 3h bash "$checker" "$base") >"$attempt/test.log" 2>&1 || rc=$?
if [[ -d $checkout/out ]]; then mv "$checkout/out" "$attempt/out"; fi
status=failed
if [[ $rc == 0 ]]; then
  status=passed
  printf '%s\n' "$sha" > "$state/last-green.tmp"
  mv "$state/last-green.tmp" "$state/last-green"
fi
printf '{"sha":"%s","base":"%s","status":"%s","exitCode":%d,"startedAt":"%s","finishedAt":"%s","log":"runs/%s/test.log"}\n' \
  "$sha" "$base" "$status" "$rc" "$started" "$(date -u +%FT%TZ)" "$(basename "$attempt")" > "$attempt/status.json"
cp "$attempt/status.json" "$state/status.tmp"
mv "$state/status.tmp" "$state/status.json"
printf '%s\n' "$sha" > "$state/last-attempt.tmp"
mv "$state/last-attempt.tmp" "$state/last-attempt"
# Remove only old CI attempts, never production data or the checkout.
find "$state/runs" -mindepth 1 -maxdepth 1 -type d -mtime +7 -exec rm -rf -- {} +
cat "$state/status.json"
exit "$rc"
