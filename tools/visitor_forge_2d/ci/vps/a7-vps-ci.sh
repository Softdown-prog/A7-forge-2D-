#!/usr/bin/env bash
# Trusted host coordinator. Never run anything from the fetched checkout here.
set -euo pipefail
umask 027
export LC_ALL=C
export GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
state=${A7_CI_STATE:-/var/lib/a7-independent-ci}
repo=${A7_CI_REPO:-https://github.com/Softdown-prog/A7-forge-2D-.git}
runner=${A7_CI_RUNNER:-$(realpath "$(dirname "$0")")/a7-run-worker.sh}
timeout_s=${A7_CI_TIMEOUT_SECONDS:-10800}
[[ $timeout_s =~ ^[1-9][0-9]{0,5}$ ]] || exit 2
mode=${1:---once}
case $mode in
  --once|--retry|--offline) ;;
  *) echo 'Usage: a7-vps-ci [--once|--retry|--offline]' >&2; exit 2 ;;
esac
# Only the coordinator can write this directory; no run can mount it.
mkdir -p -- "$state/runs"
state=$(realpath -- "$state")
checkout="$state/source.git"
exec 9>"$state/lock"
flock -n 9 || { echo 'A7 CI already running' >&2; exit 75; }
git_safe() { git -c core.hooksPath=/dev/null "$@"; }
if [[ ! -d $checkout ]]; then
  [[ $mode != --offline ]] || { echo 'Offline mode has no cached checkout' >&2; exit 2; }
  pending=$(mktemp -d "$state/source.XXXXXX")
  trap 'rm -rf -- "$pending"' EXIT
  timeout --kill-after=10 300 git -c core.hooksPath=/dev/null clone --bare --no-tags --single-branch \
    --branch main -- "$repo" "$pending/repo"
  mv -- "$pending/repo" "$checkout"
  rmdir -- "$pending"
  trap - EXIT
  # Git data is public. Allow only traversal/read of this nested bind source,
  # while keeping its parent and trusted state inaccessible to the worker.
  chmod -R a+rX -- "$checkout"
fi
[[ $(git_safe --git-dir="$checkout" remote get-url origin) == "$repo" ]]
sha=$(git_safe --git-dir="$checkout" rev-parse --verify refs/heads/main)
if [[ $mode != --offline ]]; then
  # Avoid a configured refmap and never move main before checking ancestry.
  timeout --kill-after=10 300 git -c core.hooksPath=/dev/null --git-dir="$checkout" \
    -c gc.auto=0 fetch --no-tags --refmap= origin refs/heads/main
  next=$(git_safe --git-dir="$checkout" rev-parse --verify FETCH_HEAD)
  git_safe --git-dir="$checkout" merge-base --is-ancestor "$sha" "$next" || {
    echo 'Main rewrite refused; cached main retained' >&2; exit 2;
  }
  git_safe --git-dir="$checkout" update-ref refs/heads/main "$next" "$sha"
  sha=$next
  # umask also applies to newly fetched git objects.
  chmod -R a+rX -- "$checkout"
fi
[[ $sha =~ ^[0-9a-f]{40}$ ]]
panel_folder=${A7_CI_PANEL_STATUS_DIR:-}
projector=$(realpath "$(dirname "$0")")/a7-panel-live.py
panel_live() {
  [[ -n $panel_folder && -d $panel_folder ]] || return 0
  python3 "$projector" "$1" "$panel_folder" "${@:2}" || echo 'A7 CI: live projection unavailable' >&2
}
if [[ -n $panel_folder && -d $panel_folder ]]; then
  mapfile -t panel_commits < <(git_safe --git-dir="$checkout" log --format=%H -n 30 "$sha")
  panel_live commits "${panel_commits[@]}"
fi
base=''
if [[ -f $state/last-green ]]; then
  candidate=$(cat "$state/last-green")
  if [[ $candidate =~ ^[0-9a-f]{40}$ && $candidate != "$sha" ]] &&
     git_safe --git-dir="$checkout" merge-base --is-ancestor "$candidate" "$sha"; then
    base=$candidate
  fi
fi
if [[ $mode == --once && -f $state/last-attempt && $(cat "$state/last-attempt") == "$sha" ]]; then
  exit 0
fi

# Rotate before a run so abrupt interruption also preserves the storage limit.
# Keep 29 recent prior runs, the last-green evidence if older, plus this run.
# find does not follow symlinks; the directory and its contents are host-owned.
last_green=''
if [[ -r $state/last-green ]]; then last_green=$(cat "$state/last-green"); fi
# Keep the evidence for the most recent successful SHA, even after many failures.
protected=''
if [[ $last_green =~ ^[0-9a-f]{40}$ ]]; then
  protected=$(find "$state/runs" -mindepth 1 -maxdepth 1 -type d     -name "$last_green.*" -printf '%T@ %f\n' | sort -nr | {
      selected=''
      while read -r _ name; do
        if [[ -z $selected ]] && grep -q '"status":"passed"' "$state/runs/$name/status.json" 2>/dev/null; then
          selected=$name
        fi
      done
      printf '%s' "$selected"
    })
fi
mapfile -t old_runs < <(find "$state/runs" -mindepth 1 -maxdepth 1 -type d \
  -name '[0-9a-f]*.*' -printf '%T@ %f\n' | sort -n | head -n -29 | cut -d ' ' -f 2-)
for run in "${old_runs[@]}"; do
  [[ $run =~ ^[0-9a-f]{40}\.[[:alnum:]]{6}$ ]] || continue
  [[ $run == "$protected" ]] || rm -rf -- "$state/runs/$run"
done
panel_live prune "$state"
attempt=$(mktemp -d "$state/runs/$sha.XXXXXX")
started=$(date -u +%FT%TZ)
elapsed_start=$SECONDS
echo "A7 CI $sha mode=$mode; base=$base; log=$attempt/test.log"
write_atomic() {
  local file=$1 tmp
  tmp=$(mktemp "$state/.publish.XXXXXX")
  cat > "$tmp"
  chmod 640 "$tmp"
  mv -f -- "$tmp" "$state/$file"
}
publish_panel_status() {
  local folder=${A7_CI_PANEL_STATUS_DIR:-} tmp
  [[ -n $folder ]] || return 0
  # Display-only projection. Keep logs, artifacts and the Git cache outside this directory.
  if ! (
    set -euo pipefail
    tmp=$(mktemp "$folder/.status.XXXXXX") || exit 1
    trap 'rm -f -- "$tmp"' EXIT
    printf '{"version":1,"sha":"%s","status":"%s","observedAt":"%s"}\n' \
      "$sha" "$1" "$2" > "$tmp" && chmod 640 "$tmp" && mv -fT -- "$tmp" "$folder/status.json"
  ); then
    echo 'A7 CI: could not update the read-only Panel receipt' >&2
  fi
}
printf '{"sha":"%s","base":"%s","status":"running","startedAt":"%s","log":"runs/%s/test.log"}\n' \
  "$sha" "$base" "$started" "$(basename "$attempt")" | write_atomic running.json
publish_panel_status running "$started"
panel_live queue "$attempt" "$started"
watcher=''
stop_watch() { if [[ -n $watcher ]]; then kill "$watcher" 2>/dev/null || true; wait "$watcher" 2>/dev/null || true; watcher=''; fi; }
if [[ -n $panel_folder && -d $panel_folder ]]; then
  python3 "$projector" watch "$panel_folder" "$attempt" "$started" "$$" 9>&- &
  watcher=$!
  trap stop_watch EXIT
fi
# Capture exit status before inspecting/trimming log. Drain excess without SIGPIPE
# so unusually noisy tests cannot abort early or hide their real exit status.
set +e
"$runner" "$checkout" "$sha" "$base" "$timeout_s" "$attempt" 2>&1 | {
  # GNU head otherwise buffers short logs while the worker is still active.
  stdbuf -o0 head -c 8388608
  cat >/dev/null
} >"$attempt/test.log"
results=("${PIPESTATUS[@]}")
set -e
rc=${results[0]}
stop_watch
trap - EXIT
[[ ${results[1]} == 0 ]] || rc=74
if [[ $(wc -c < "$attempt/test.log") == 8388608 ]]; then
  printf '\n[A7 CI: output truncated at 8 MiB]\n' >>"$attempt/test.log"
fi
status=failed
if [[ $rc == 0 ]]; then
  status=passed
  printf '%s\n' "$sha" | write_atomic last-green
elif [[ $rc == 124 ]]; then
  status=timed_out
elif [[ $rc == 75 ]]; then
  status=deferred
elif [[ $rc == 130 || $rc == 143 ]]; then
  status=cancelled
fi
artifacts=null
metrics=null
[[ ! -f $attempt/artifacts.tar ]] || artifacts='"artifacts.tar"'
[[ ! -f $attempt/metrics.json ]] || metrics='"metrics.json"'
elapsed=$((SECONDS - elapsed_start))
finished=$(date -u +%FT%TZ)
printf '{"sha":"%s","base":"%s","status":"%s","exitCode":%d,"startedAt":"%s","finishedAt":"%s","durationSeconds":%d,"log":"runs/%s/test.log","artifacts":%s,"metrics":%s}\n' \
  "$sha" "$base" "$status" "$rc" "$started" "$finished" "$elapsed" "$(basename "$attempt")" "$artifacts" "$metrics" > "$attempt/status.json"
write_atomic status.json <"$attempt/status.json"
publish_panel_status "$status" "$finished"
panel_live finish "$attempt" "$started" "$status" "$rc" "$finished" "$elapsed"
if [[ $status != deferred ]]; then printf '%s\n' "$sha" | write_atomic last-attempt; fi
rm -f -- "$state/running.json"
cat "$state/status.json"
exit "$rc"
