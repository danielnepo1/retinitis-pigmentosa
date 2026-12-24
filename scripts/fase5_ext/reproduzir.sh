#!/usr/bin/env bash
# Executar na revisão depositada. Não altera hashes nem executa solicitações de acesso.
set -eu -o pipefail
cd "$(dirname "$0")/../.."
py="${PYTHON_FASE5:-../rp5-env/bin/python}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
export PYTHONUTF8=1
mode="${1:---rapido}"
fetch=()
case "$mode" in
    --obter) fetch=(--obter) ;;
    --rapido|--cache) ;;
    *) echo 'Uso: bash scripts/fase5_ext/reproduzir.sh [--rapido | --cache | --obter]' >&2; exit 2 ;;
esac
"$py" -V
"$py" -c 'import sys; sys.exit(0 if __debug__ else "Remova -O e PYTHONOPTIMIZE")'
"$py" -m pip check
"$py" scripts/fase4/verificar.py
"$py" scripts/fase5/verificar.py
"$py" scripts/fase5_ext/verificar.py
for t in fase4 fase5 fase5_ext; do
    echo "Testes em tests/$t"
    "$py" -m unittest discover -s "tests/$t"
done
if [[ "$mode" == --rapido ]]; then
    "$py" scripts/fase5_ext/revisor.py
    exit 0
fi
"$py" scripts/fase4/auditar_base.py
"$py" - "$mode" <<'PY'
import sys
from scripts.fase5_ext.rho import ROOT, read, source
for r in read(ROOT/'padroes-matematicos/proteinas/fontes.tsv')[:2]:
    source(ROOT.parent/'rhocache'/r['arquivo'],r['url'],r['sha256'],fetch=sys.argv[1]=='--obter')
PY
"$py" -m scripts.fase4.rho_auditar
"$py" -m scripts.fase5_ext.rho "$mode"
"$py" -m scripts.fase5_ext.rho_sensibilidade
"$py" -m scripts.fase5_ext.rho_figura
"$py" scripts/fase5_ext/clinica.py
"$py" -m scripts.fase5_ext.planos "${fetch[@]}"
"$py" scripts/fase5_ext/energia.py "${fetch[@]}"
"$py" scripts/fase5_ext/energia_conferir.py
"$py" scripts/fase5_ext/liso_epr.py "${fetch[@]}"
"$py" scripts/fase5_ext/rna_ext.py "${fetch[@]}"
"$py" scripts/fase5_ext/rna_figura.py
"$py" scripts/fase5_ext/inventario.py
"$py" scripts/fase5_ext/painel.py
"$py" scripts/fase5_ext/resumo.py
"$py" scripts/fase5_ext/revisor.py --fontes --rna
"$py" scripts/fase4/verificar.py
"$py" scripts/fase5/verificar.py
"$py" scripts/fase5_ext/verificar.py
