#!/usr/bin/env bash
# Activate a reviewed source release, or reselect an already retained release.
set -euo pipefail
umask 027
src=$(realpath "$(dirname "$0")")
state=/var/lib/a7-independent-ci
root=/opt/a7-ci-releases
install -d -m 0750 "$root" "$state"
exec 9>"$state/lock" 8>"$state/worker.lock"
flock -n 9 && flock -n 8 || { echo 'A7 busy' >&2; exit 75; }
mode=${1:?use install BASE_ID or select RELEASE}
case $mode in
install|stage)
    base=${2:?approved local Chromium image ID}
    [[ $base =~ ^sha256:[0-9a-f]{64}$ ]]
    git -C "$src" diff --quiet HEAD -- .
    sha=$(git -C "$src" rev-parse HEAD)
    release="$root/$sha-${base#sha256:}"
    if [[ ! -d $release ]]; then
        tmp=$(mktemp -d "$root/.stage.XXXXXX")
        trap 'rm -rf -- "$tmp"' EXIT
        git -C "$(git -C "$src" rev-parse --show-toplevel)" archive "HEAD:tools/visitor_forge_2d/ci/vps" | tar -x -C "$tmp"
        A7_BUILD_TAG="a7-ci-release:$sha" "$tmp/a7-build-worker.sh" "$base"
        id=$(docker image inspect --format '{{.Id}}' "a7-ci-release:$sha")
        [[ $id =~ ^sha256:[0-9a-f]{64}$ ]]
        bytes=$(docker image inspect --format '{{.Size}}' "$id")
        available=$(df -Pk "$tmp" | awk 'NR==2 {print $4}')
        (( available > bytes / 1024 + 6291456 )) || { echo 'Insufficient space for retained worker and CI reserve' >&2; exit 75; }
        docker save --output "$tmp/worker.tar" "$id"
        sum=$(sha256sum "$tmp/worker.tar")
        printf '%s %s\n' "$id" "${sum%% *}" > "$tmp/worker.manifest"
        mv -T "$tmp" "$release"
        trap - EXIT
    fi ;;
select)
    [[ ${2:-} =~ ^[0-9a-f]{40}-[0-9a-f]{64}$ ]]
    release="$root/$2" ;;
*) exit 2 ;;
esac
# Verify readiness before changing the active release.
"$release/a7-image.sh"
if [[ $mode == stage ]]; then echo "$release"; exit 0; fi
# Unit and scripts always resolve through the same release. Save legacy units
# once for the first installation; the old /opt/a7-independent-ci stays intact.
units=/etc/systemd/system
if [[ ! -e $root/current ]]; then
    install -d -m 0750 "$root/legacy"
    for name in a7-independent-ci.{service,timer}; do
        if [[ -f $units/$name && ! -f $root/legacy/$name ]]; then
            cp -L "$units/$name" "$root/legacy/$name"
        fi
    done
fi
ln -sfn "$release" "$root/.next"
mv -Tf "$root/.next" "$root/current"
for name in a7-independent-ci.{service,timer}; do
    install -m 0644 "$release/$name" "$units/$name"
done
systemctl daemon-reload
systemctl enable --now a7-independent-ci.timer
systemctl is-enabled a7-independent-ci.timer
systemctl is-active a7-independent-ci.timer
