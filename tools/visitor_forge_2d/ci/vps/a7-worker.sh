#!/usr/bin/env bash
set -euo pipefail
sha=${1:?commit SHA}
base=${2:-}
[[ $sha =~ ^[0-9a-f]{40}$ && ( -z $base || $base =~ ^[0-9a-f]{40}$ ) ]]
echo 'A7_CI_EVENT checkout start' >&2
mkdir -m 700 -p "$HOME"
# The git-upload-pack child also checks ownership. Use the isolated HOME so
# the trust exception reaches it without trusting any other repository.
export GIT_CONFIG_GLOBAL="$HOME/.gitconfig"
git config --global --add safe.directory /source.git
# Keep the trust boundary at Docker: source is mounted read-only, only a
# disposable private worktree/clone is writable, and no network is available.
git clone --shared --no-checkout --no-tags /source.git /work/checkout >&2
git -C /work/checkout checkout --detach --no-recurse-submodules "$sha" >&2
[[ $(git -C /work/checkout rev-parse HEAD) == "$sha" ]]
cd /work/checkout
# Preserve a distinct output channel for disposable artifacts. The outer
# coordinator treats the stream as untrusted data, never extracts or runs it.
rc=0
/usr/local/bin/a7-check "$base" >&2 || rc=$?
if [[ -d out && ! -L out ]]; then
  if ! tar --format=pax -cf - -- out; then
    echo 'Worker artifact stream incomplete' >&2
  fi
fi
exit "$rc"
