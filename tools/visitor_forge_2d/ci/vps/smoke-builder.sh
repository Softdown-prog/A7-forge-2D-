#!/usr/bin/env bash
# Test the trust gate without Docker, registry requests, or an image build.
set -euo pipefail
builder=$(realpath "$(dirname "$0")/a7-build-worker.sh")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export FAKE_STATUS="$tmp/status" FAKE_ACTIONS="$tmp/actions" PATH="$tmp:$PATH"
export EXPECTED_ID=sha256:d91b0ecb8ad71dbe5cedc45426ae3dae7f6cf536947010c8032a9c8d799bc6d7
cat > "$tmp/docker" <<'DOCKER'
#!/usr/bin/env bash
set -euo pipefail
case "$1 $2" in
'image inspect')
  if [[ "$*" == *'{{json .Config}}'* ]]; then
    if [[ -n ${MOCK_CONFIG:-} ]]; then printf '%s\n' "$MOCK_CONFIG"; else printf '{}\n'; fi
  elif [[ "$*" == *panel-dev-toolbox:browser ]]; then
    [[ ${MOCK_MISSING:-0} == 0 ]] || exit 1
    printf '%s\n' "${MOCK_ID:-$EXPECTED_ID}"
  elif [[ "$*" == *localhost/a7-ci-browser-base:* ]]; then
    [[ -s $FAKE_STATUS ]]; cat "$FAKE_STATUS"
  elif [[ "$*" == *a7-independent-ci:local ]]; then
    printf '%s\n' "$EXPECTED_ID"
  else exit 93; fi ;;
'image tag')
  [[ $3 == "$EXPECTED_ID" && $4 == "localhost/a7-ci-browser-base:${EXPECTED_ID#sha256:}" ]]
  printf '%s\n' "$3" >"$FAKE_STATUS"
  printf 'tag\n' >> "$FAKE_ACTIONS" ;;
'build --pull=false')
  [[ "$*" == *A7_BROWSER_BASE_ID="$EXPECTED_ID"* ]]
  printf 'build\n' >> "$FAKE_ACTIONS" ;;
*)
  echo 'Unexpected fake Docker invocation' >&2; exit 99 ;;
esac
DOCKER
chmod +x "$tmp/docker"
for scenario in missing changed volume; do
  rc=0
  case $scenario in
    missing) MOCK_MISSING=1 bash "$builder" "$EXPECTED_ID" || rc=$? ;;
    changed) MOCK_ID=sha256:1111111111111111111111111111111111111111111111111111111111111111 bash "$builder" "$EXPECTED_ID" || rc=$? ;;
    volume) MOCK_CONFIG='{"Volumes":{"cache":{}}}' bash "$builder" "$EXPECTED_ID" || rc=$? ;;
  esac
  [[ $rc == 2 && ! -e $FAKE_ACTIONS ]]
done
bash "$builder" "$EXPECTED_ID"
[[ $(cat "$FAKE_ACTIONS") == $'tag\nbuild' ]]
MOCK_CONFIG='{"Volumes":null}' bash "$builder" "$EXPECTED_ID"
MOCK_CONFIG='{"Volumes":{}}' bash "$builder" "$EXPECTED_ID"
echo 'SMOKE OK: exact locally present base only; refuses missing/changed base and inherited volumes'
