#!/usr/bin/env bash
# Execute em uma cópia da revisão. O cache de fontes fica fora do repositório.
set -euo pipefail
cd "$(dirname "$0")/../.."
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
python3 -m pip check
python3 scripts/fase4/verificar.py
for f in scripts/verificar.py scripts/verificar_fase2.py scripts/verificar_fase3.py \
  simulacoes/verificar.py padroes-matematicos/proteinas/verificar.py padroes-matematicos/redes/verificar.py; do
    python3 "$f"
done
python3 scripts/fase4/auditar_base.py
python3 -m scripts.fase4.rho_validar
python3 -m scripts.fase4.rho_auditar
python3 -m scripts.fase4.rho_figuras
python3 scripts/fase4/metabolismo.py
python3 scripts/fase4/rush_contract.py
python3 scripts/fase4/rna.py --pilot
python3 scripts/fase4/rna.py --run
python3 scripts/fase4/rna_manifest.py
python3 scripts/fase4/rna_report.py
python3 -m unittest discover -s tests/fase4 -v
python3 -m scripts.fase4.rho_retreino
python3 scripts/fase4/verificar.py
