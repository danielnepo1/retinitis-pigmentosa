"""Independence, origin and integrity. Offline recount of frozen files."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'manifests/phase4'
FILES = {}


def load(name):
    p = ROOT/name
    with p.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    FILES[name] = {'rows':len(rows), 'sha256':sha256(p.read_bytes()).hexdigest()}
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Execute with assertions")
    a, b = [load(name) for name in ('data/publications.csv', 'literature/index.csv')]
    pubs = {r['pmid']:r for r in a+b}
    by_doi = defaultdict(list)
    for k, r in pubs.items():
        if r['doi'].strip():
            by_doi[r['doi'].strip().lower()].append(k)
    colliding = {d:v for d,v in by_doi.items() if len(v)>1}
    labels = {d:{'pmids':v, 'same_title':len({pubs[i]['title'] for i in v})==1}
              for d,v in colliding.items()}
    cases = load('mutation-atlas/rp.csv')
    miss = [r for r in cases if r['effect']=='missense']
    assert len({r['id'] for r in cases})==len(cases)
    atlas = dict(genes=len(load('mutation-atlas/coverage.csv')), strict=len({r['gene'] for r in cases}),
                 ids=len(cases), missense=len(miss), substitutions=len({(r['gene'],r['protein']) for r in miss}),
                 positions=len({(r['gene'],r['protein'][1:-1]) for r in miss}))
    rows = load('findings/rho_pairs.csv')
    base = load('findings/rho_summary.csv')
    results = {}
    for group in ('rp','ref'):
        sub = [r for r in rows if r['group']==group]
        sites = {r['position'] for r in sub}
        c = Counter(r['substitution'] for r in sub)
        assert len(sub)==len({r['id'] for r in sub})
        result = dict(alleles=len(sub), positions=len(sites), substitutions=len(c), repeated={k:n for k,n in c.items() if n>1},
                      ge070=sum(float(r['trafficking'])>=.70 for r in sub))
        for item in ('trafficking','background','deviation'):
            x = mean(mean(float(r[item]) for r in sub if r['position']==p) for p in sorted(sites))
            original = next(r for r in base if r['unit']=='position' and r['group']==group)
            assert abs(float(original[item])-x) <= 5.01e-7
            result[item] = round(x, 8)
        results[group] = result
    space = load('mathematical-patterns/dna/space.csv')
    spatial = {k:sorted(r['gene'] for r in space if r['test']==k and float(r['q'])<.05)
               for k in sorted({r['test'] for r in space})}
    for file in ['mutation-atlas/uniprot.csv','mathematical-patterns/dna/pairs.csv',
                 'mathematical-patterns/dna/tests.csv','mathematical-patterns/dna/sensitivity.csv',
                 'gene-expression/geo.csv','gene-expression/rdh12_sources.csv','mechanisms/genes.csv']:
        load(file)
    summary = dict(atlas=atlas, rho=results, spatial_q_below_005=spatial,
                   unique_pmids=len(pubs), shared_pmids=len({r['pmid'] for r in a}&{r['pmid'] for r in b}),
                   without_doi=sum(not r['doi'] for r in pubs.values()), duplicate_dois=labels, inputs=FILES)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'base.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(atlas, spatial, len(pubs), 'PMIDs')


if __name__=='__main__':
    main()
