#!/usr/bin/env bash
# Operate only on the release's root-owned, content-addressed worker.
set -euo pipefail
umask 077
release=$(realpath "$(dirname "$0")")
read -r id checksum < "$release/worker.manifest"
[[ $id =~ ^sha256:[0-9a-f]{64}$ && $checksum =~ ^[0-9a-f]{64}$ ]]
if ! docker image inspect "$id" >/dev/null 2>&1; then
    echo "Recovering missing A7 worker $id from retained archive" >&2
    archive="$release/worker.tar"
    printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status
    docker load --input "$archive" >&2
fi
[[ $(docker image inspect --format '{{.Id}}' "$id") == "$id" ]]
printf '%s\n' "$id"
