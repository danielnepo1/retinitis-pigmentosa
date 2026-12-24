"""Independência, origem e integridade. Recontagem sem rede dos arquivos congelados."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'manifests/fase4'
FILES = {}


def load(name):
    p = ROOT/name
    with p.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    FILES[name] = {'linhas':len(rows), 'sha256':sha256(p.read_bytes()).hexdigest()}
    return rows


def main():
    if not __debug__:
        raise RuntimeError('Execute com asserções')
    a, b = [load(name) for name in ('dados/publicacoes.csv', 'literatura/indice.csv')]
    pubs = {r['pmid']:r for r in a+b}
    by_doi = defaultdict(list)
    for k, r in pubs.items():
        if r['doi'].strip():
            by_doi[r['doi'].strip().lower()].append(k)
    colliding = {d:v for d,v in by_doi.items() if len(v)>1}
    labels = {d:{'pmids':v, 'mesmo_titulo':len({pubs[i]['titulo'] for i in v})==1}
              for d,v in colliding.items()}
    cases = load('atlas-mutacional/rp.csv')
    miss = [r for r in cases if r['efeito']=='missense']
    assert len({r['id'] for r in cases})==len(cases)
    atlas = dict(genes=len(load('atlas-mutacional/cobertura.csv')), estritos=len({r['gene'] for r in cases}),
                 ids=len(cases), missense=len(miss), trocas=len({(r['gene'],r['proteina']) for r in miss}),
                 posicoes=len({(r['gene'],r['proteina'][1:-1]) for r in miss}))
    rows = load('descobertas/rho_pares.csv')
    base = load('descobertas/rho_resumo.csv')
    results = {}
    for group in ('rp','ref'):
        sub = [r for r in rows if r['grupo']==group]
        sites = {r['posicao'] for r in sub}
        c = Counter(r['troca'] for r in sub)
        assert len(sub)==len({r['id'] for r in sub})
        result = dict(alelos=len(sub), posicoes=len(sites), trocas=len(c), repetidas={k:n for k,n in c.items() if n>1},
                      ge070=sum(float(r['trafego'])>=.70 for r in sub))
        for item in ('trafego','fundo','desvio'):
            x = mean(mean(float(r[item]) for r in sub if r['posicao']==p) for p in sorted(sites))
            original = next(r for r in base if r['unidade']=='posicao' and r['grupo']==group)
            assert abs(float(original[item])-x) <= 5.01e-7
            result[item] = round(x, 8)
        results[group] = result
    space = load('padroes-matematicos/dna/espaco.csv')
    spatial = {k:sorted(r['gene'] for r in space if r['teste']==k and float(r['q'])<.05)
               for k in sorted({r['teste'] for r in space})}
    for file in ['atlas-mutacional/uniprot.csv','padroes-matematicos/dna/pares.csv',
                 'padroes-matematicos/dna/testes.csv','padroes-matematicos/dna/sensibilidade.csv',
                 'expressao-genica/geo.csv','expressao-genica/rdh12_fontes.csv','mecanismos/genes.csv']:
        load(file)
    summary = dict(atlas=atlas, rho=results, espacial_q_menor_005=spatial,
                   pmid_unicos=len(pubs), pmid_comuns=len({r['pmid'] for r in a}&{r['pmid'] for r in b}),
                   sem_doi=sum(not r['doi'] for r in pubs.values()), doi_repetidos=labels, entradas=FILES)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'base.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(atlas, spatial, len(pubs), 'PMIDs')


if __name__=='__main__':
    main()
