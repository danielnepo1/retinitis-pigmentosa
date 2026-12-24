#!/usr/bin/env bash
# Executar na edição congelada. Com --obter, recuperar entradas públicas ausentes.
set -euo pipefail
cd "$(dirname "$0")/../.."
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
case "${1:-}" in
    --obter)
        python3 -m scripts.fase5.idua --obter --piloto
        python3 -m scripts.fase5.idua --obter
        python3 scripts/fase5/glia_obter.py lee
        python3 scripts/fase5/glia_obter.py rpgr
        python3 scripts/fase5/metab.py --obter
        ;;
    "") ;;
    *) echo "Uso: bash scripts/fase5/reproduzir.sh [--obter]" >&2
       exit 2 ;;
esac
python3 -m pip check
python3 scripts/fase4/verificar.py
python3 scripts/fase4/auditar_base.py
python3 -m unittest discover -s tests/fase4
python3 -m scripts.fase5.rho
if [[ -z "${1:-}" ]]; then
    python3 -m scripts.fase5.idua --piloto
    python3 -m scripts.fase5.idua
    python3 scripts/fase5/metab.py
fi
python3 -m scripts.fase5.figuras
python3 scripts/fase5/glia_organoides.py --piloto
python3 scripts/fase5/glia_organoides.py
python3 scripts/fase5/glia_prox1.py
python3 scripts/fase5/glia_figuras.py
python3 -m scripts.fase5.auditoria
python3 -m unittest discover -s tests/fase5 -v
python3 scripts/fase4/verificar.py
git diff --exit-code --stat -- resultados/fase5 resultados/fase4 manifests/fase4
