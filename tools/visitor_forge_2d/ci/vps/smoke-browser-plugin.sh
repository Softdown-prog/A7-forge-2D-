#!/usr/bin/env bash
# Use the same Python, xdist transport, plugin and UID as the browser stage.
set -euo pipefail
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p "$scratch/checkout/tools"
cd "$scratch/checkout"
for module in first second; do
    cat > "test_$module.py" <<'PY'
from pathlib import Path


def test_private_workspace(worker_id):
    assert Path("tools").is_dir()
    # Exclusive creation fails if workers share the output directory.
    with Path("out/owner").open("x") as marker:
        marker.write(worker_id)
PY
done
python -m pytest -q -p a7_browser_workspace -n 2 --dist loadfile \
    --max-worker-restart=0 test_first.py test_second.py
for worker in gw0 gw1; do
    [[ $(cat "out/browser-workers/$worker/owner") == "$worker" ]]
done
echo 'A7 browser plugin smoke passed: gw0 and gw1 have independent output'
