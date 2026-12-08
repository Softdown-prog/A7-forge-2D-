#!/usr/bin/env bash
set -euo pipefail
src=$(realpath "$(dirname "$0")")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cp "$src/a7-image.sh" "$tmp/"
cd "$tmp"
export PATH="$tmp:$PATH"
printf 'image fixture' > worker.tar
id=sha256:$(printf '%064d' 1)
sum=$(sha256sum worker.tar)
printf '%s %s\n' "$id" "${sum%% *}" >worker.manifest
cat >docker <<'DOCKER'
#!/usr/bin/env bash
case "$1 $2" in
'image inspect') [[ -f present ]] && head -c71 worker.manifest ;;
'load --input') [[ ! -f present && $3 == "$PWD/worker.tar" ]] && touch present ;;
*) exit 1 ;;
esac
DOCKER
chmod +x docker
[[ $(./a7-image.sh) == "$id" && -f present ]]
[[ $(./a7-image.sh) == "$id" ]]
rm present
echo corrupt >>worker.tar
if ./a7-image.sh || [[ -e present ]]; then exit 1; fi
echo 'SMOKE OK: lost image restored once; corrupt archive rejected'
