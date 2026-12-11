#!/usr/bin/env bash
set -euo pipefail
base=${1:-}
root=$(git rev-parse --show-toplevel)
cd "$root"
echo 'A7_CI_EVENT checkout pass'
echo 'A7_CI_EVENT selection start'
selector=tools/visitor_forge_2d/ci/select_tests.py
scope=$(mktemp)
trap 'rm -f "$scope"' EXIT
python "$selector" --event push --base "$base" --output "$scope"
mode=$(sed -n 's/^mode=//p' "$scope")
read -r -a unit <<< "$(sed -n 's/^unit=//p' "$scope")"
read -r -a browser <<< "$(sed -n 's/^browser=//p' "$scope")"
[[ $mode == full || $mode == focused ]]
[[ ${#unit[@]} -gt 0 && ${#browser[@]} -gt 0 ]]
echo 'A7_CI_EVENT selection pass'
echo 'A7_CI_EVENT unit start'
export PYTHONPATH="$root/tools/visitor_forge_2d/src"
workers=${A7_UNIT_WORKERS:-4}
[[ $workers =~ ^[1-4]$ ]] || { echo 'A7_UNIT_WORKERS must be 1..4' >&2; exit 2; }
printf 'A7 unit test workers: %s\n' "$workers"
parallel=()
if (( workers > 1 )); then
    parallel=(-n "$workers" --dist loadfile --max-worker-restart=0)
fi
if [[ ${A7_BROWSER_WORKERS:-2} == 2 ]]; then
    /usr/local/bin/a7-smoke-browser-plugin
fi
mkdir -p out/unit-review
# File-level scheduling preserves intra-file order and module-scoped fixtures.
# Keep browser and compatibility stages sequential; do not hide worker crashes.
python -m pytest -q "${parallel[@]}" --durations=10 \
  --junitxml=out/unit-review/pytest-durations.xml "${unit[@]}"
echo 'A7_CI_EVENT unit pass'
if [[ $mode == full ]]; then
    # The catalog is outside tests/ and must be checked explicitly.
    python -m unittest discover -s tools/visitor_forge_2d/asset_catalog -p 'test_*.py' -v
    python tools/visitor_forge_2d/asset_catalog/check_inventory.py
    echo 'A7_CI_EVENT wheel start'
    python -m pip wheel --no-deps --no-build-isolation tools/visitor_forge_2d -w out/a7-wheel
    python tools/visitor_forge_2d/tests/wheel_smoke.py \
      --wheel-dir out/a7-wheel \
      --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json \
      --lhs-recipe tools/visitor_forge_2d/examples/legacy_vending_machine_study.json \
      --output out/a7-package-smoke
    python -m visitor_forge_2d draw-recipe \
      --recipe tools/visitor_forge_2d/examples/legacy_vending_machine_study.json \
      --output out/lhs-forge/vending
    echo 'A7_CI_EVENT wheel pass'
fi
echo 'A7_CI_EVENT browser start'
browser_parallel=()
case ${A7_BROWSER_WORKERS:-2} in
  1) ;;
  2) browser_parallel=(-p a7_browser_workspace -n 2 --dist loadfile --max-worker-restart=0) ;;
  *) echo "A7_BROWSER_WORKERS must be 1 or 2" >&2; exit 2 ;;
esac
python -m pytest -q "${browser_parallel[@]}" --durations=10 --junitxml=out/browser-review/pytest-durations.xml "${browser[@]}"
echo 'A7_CI_EVENT browser pass'
