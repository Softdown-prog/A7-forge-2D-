#!/usr/bin/env bash
# Operator-only. The browser must already exist in the VPS daemon's image store.
set -euo pipefail
export LC_ALL=C
base=panel-dev-toolbox:browser
expected=${1:?usage: a7-build-worker.sh sha256:FULL_APPROVED_LOCAL_IMAGE_ID}
[[ $expected =~ ^sha256:[0-9a-f]{64}$ ]] || {
  echo 'An exact approved local image ID is required' >&2; exit 2;
}
here=$(realpath "$(dirname "$0")")
if ! actual=$(docker image inspect --format '{{.Id}}' "$base") ||
   [[ $actual != "$expected" ]]; then
  echo 'Approved existing browser image missing or changed; will not pull or build' >&2
  exit 2
fi
if ! docker image inspect --format '{{json .Config}}' "$expected" |
   python3 -c 'import json, sys; config = json.load(sys.stdin); sys.exit(0 if isinstance(config, dict) and config.get("Volumes") in (None, {}) else 1)'; then
  echo 'Cannot confirm the browser base declares no anonymous volumes; will not build' >&2
  exit 2
fi
# Tag the verified immutable ID, not the source tag: no race if it moves.
# This only adds a reference to the same layers. A builder that cannot read
# the local daemon store fails on the localhost-only alias instead of fetching.
alias="localhost/a7-ci-browser-base:${expected#sha256:}"
docker image tag "$expected" "$alias"
[[ $(docker image inspect --format '{{.Id}}' "$alias") == "$expected" ]]
tag=${A7_BUILD_TAG:-a7-independent-ci:local}
docker build --pull=false --tag "$tag" \
  --build-arg A7_BROWSER_BASE="$alias" \
  --build-arg A7_BROWSER_BASE_ID="$expected" "$here"
[[ $(docker image inspect --format '{{index .Config.Labels "io.softdown.a7-ci.chromium-base-id"}}' \
  "$tag") == "$expected" ]]
echo "A7 worker reuses the existing browser base: $expected"
