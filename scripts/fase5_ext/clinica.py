"""Identificação parcial com margens agregadas. Não gera registros de participantes."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[2]


def bounds(n, fst, tested, improved):
    if not (0 < fst < n and 0 <= improved <= tested <= n):
        raise ValueError('Denominadores incompatíveis')
    for unknown in range(n-tested+1):
        both_outcomes = improved+unknown
        low, high = max(0, fst+both_outcomes-n), min(fst,both_outcomes)

        def difference(overlap):
            return overlap/fst-(both_outcomes-overlap)/(n-fst)

        yield dict(melhoras_hipoteticas_entre_nao_avaliados=unknown,
                   total_tarefas=both_outcomes,ambos_min=low,ambos_max=high,
                   diferenca_min_pp=round(100*difference(low),4),
                   diferenca_max_pp=round(100*difference(high),4))


def run():
    with (ROOT/'manifests/fase5_ext/pioneer.csv').open(encoding='utf8') as f:
        source, = csv.DictReader(f)
    n, fst, tested, improved = [int(source[k]) for k in
                                ('n','fst_corte','avaliados_tarefas','melhora_tarefas')]
    assert source['programa']=='NCT03326336' and fst<=int(source['fst_melhorou'])<=n
    rows = list(bounds(n, fst, tested, improved))
    out = ROOT/'resultados/fase5_ext/clinica/limites.csv'
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('PIONEER · cenários lógicos de sobreposição',[(r['ambos_min'],r['ambos_max']) for r in rows])


if __name__ == '__main__':
    run()
