#!/usr/bin/env bash
set -euo pipefail
umask 077
REV=36360d7a82ea3e6322cbd0f9a7e89d17ffd2f4c9
: "${A7_OPERATOR_ROOT:?Configure A7_OPERATOR_ROOT}"
: "${IMAGE_ID:?Configure A7_ADVANCED_IMAGE_ID}"
: "${APPROVAL_JSON:?Configure A7_ADVANCED_APPROVAL_PATH}"
[[ "$IMAGE_ID" =~ ^sha256:[0-9a-f]{64}$ ]]
[[ "$A7_OPERATOR_ROOT" = /* && "$APPROVAL_JSON" = /* ]]
[[ -d "$A7_OPERATOR_ROOT" && -f "$APPROVAL_JSON" && -r "$APPROVAL_JSON" ]]
[[ $(id -u) != 0 && $(id -g) != 0 ]]
[[ -S /var/run/docker.sock && -x /usr/bin/docker ]] || { echo 'Docker local indisponível'; exit 1; }
repo=$(git rev-parse --show-toplevel)
cd "$repo"
base=$(realpath "$A7_OPERATOR_ROOT")
[[ "$base/" != "$repo/"* && "$(realpath "$APPROVAL_JSON")/" != "$repo/"* ]]
[[ "$(/usr/bin/docker --host unix:///var/run/docker.sock image inspect "$IMAGE_ID" --format '{{.Id}}')" = "$IMAGE_ID" ]]
git cat-file -e "$REV^{commit}"
D="$base/advanced-112-$REV"
mkdir -p "$D"
[[ ! -L "$D" && -O "$D" && $(stat -c %a "$D") = 700 ]]
exec 9>"$D/.lock"
flock -n 9 || { echo 'Validação em andamento'; exit 1; }
if [[ -f "$D/READY.json" ]]; then echo 'Lote já finalizado. Confira READY.json na VPS.'; exit 1; fi
# A new log is initialized only after obtaining the shared lock.
printf 'starting\n' >"$D/progress.log"
trap 'rc=$?; if ((rc != 0)); then echo failed >>"$D/progress.log"; fi' EXIT
work=$(mktemp -d "$D/attempt.XXXXXXXX")
mkdir "$work/source"
git archive "$REV" tools/a7_code_learning tools/a7_operator_engine tools/a7_execution_environment | tar -x -C "$work/source"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
unset PYTHONPATH PYTHONHOME
export REV IMAGE_ID APPROVAL_JSON D
cd "$work/source"
if ! "${A7_OPERATOR_PYTHON:-python3}" -B "$repo/tools/a7_advanced_112/validate.py" 2>"$work/error.log" | tee -a "$D/progress.log"; then
  echo 'Validação interrompida. Consulte o error.log privado da tentativa mais recente.'
  exit 1
fi
