#!/usr/bin/env bash
set -euo pipefail
base=${1:-}
root=$(git rev-parse --show-toplevel)
cd "$root"
selector=tools/visitor_forge_2d/ci/select_tests.py
scope=$(mktemp)
trap 'rm -f "$scope"' EXIT
python "$selector" --event push --base "$base" --output "$scope"
mode=$(sed -n 's/^mode=//p' "$scope")
read -r -a unit <<< "$(sed -n 's/^unit=//p' "$scope")"
read -r -a browser <<< "$(sed -n 's/^browser=//p' "$scope")"
[[ $mode == full || $mode == focused ]]
[[ ${#unit[@]} -gt 0 && ${#browser[@]} -gt 0 ]]
python -m pip install --no-deps --no-build-isolation -e tools/visitor_forge_2d
export PYTHONPATH="$root/tools/visitor_forge_2d/src"
python -m pytest -q "${unit[@]}"
if [[ $mode == full ]]; then
    python -m pip wheel --no-deps --no-build-isolation tools/visitor_forge_2d -w out/a7-wheel
    python tools/visitor_forge_2d/tests/wheel_smoke.py \
      --wheel-dir out/a7-wheel \
      --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json \
      --lhs-recipe games/lan_house_simulator/authoring/recipes/vending_machine_study.json \
      --output out/a7-package-smoke
    python -m visitor_forge_2d draw-recipe \
      --recipe games/lan_house_simulator/authoring/recipes/vending_machine_study.json \
      --output out/lhs-forge/vending
fi
python -m pytest -q "${browser[@]}"
