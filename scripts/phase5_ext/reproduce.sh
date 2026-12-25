#!/usr/bin/env bash
# Verify the English edition before replaying any historical data pipeline.
set -euo pipefail
cd "$(dirname "$0")/../.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
py=python3
py="${PYTHON_FASE5:-../rp5-env/bin/python}"
[[ $# -le 1 ]] || exit 2
mode="${1:---quick}"
case "$mode" in
    --rapido) mode=--quick ;;
    --obter) mode=--fetch ;;
    --quick|--cache|--fetch) ;;
    *) echo "Use --quick, --cache or --fetch" >&2; exit 2 ;;
esac
"$py" -c 'import sys; sys.exit(0 if __debug__ else "Disable Python optimization")'
"$py" -m pip check
for item in phase4 phase5 phase5_ext; do
    "$py" "scripts/$item/verify.py"
    "$py" -m unittest discover -s "tests/$item"
done
"$py" scripts/phase5_ext/reviewer.py
if [[ "$mode" != --quick ]]; then
    "$py" -m retina_english verify
    "$py" scripts/replay_phase.py phase5_ext "$mode"
fi
