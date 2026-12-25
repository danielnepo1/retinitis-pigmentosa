"""It networkless checks atlas, pairing and arithmetic of Phase 3 results."""
from collections import Counter
import csv, re, statistics
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
A=BASE/'mutation-atlas'
D=BASE/'mathematical-patterns/dna'

def read(path):
    with path.open(encoding='utf-8-sig') as src:return list(csv.DictReader(src))

def unique(rows,k):
    out={r[k]:r for r in rows}
    assert len(out)==len(rows) and all(out)
    return out

def bh(rows):
    ordered=sorted([r for r in rows if r['p']],key=lambda r:float(r['p']))
    q=1.
    for rank,r in reversed(list(enumerate(ordered,1))):
        p=float(r['p'])
        assert 0<p<=1
        q=min(q,p*len(ordered)/rank)
        assert abs(q-float(r['q']))<=1e-8

def main():
    genes={r['gene'] for r in read(BASE/'mechanisms/genes.csv') if r['relationship'].startswith('Disease-causing')}
    c=unique(read(A/'coverage.csv'),'gene')
    g=unique(read(A/'gnomad.csv'),'gene')
    assert len(genes)==96 and genes==c.keys()==g.keys()
    assert all(r['accessed']=='1' and re.fullmatch('[0-9a-f]{64}',r['sha256']) for r in g.values())
    assert sum(r['mane'].startswith('NR_') for r in c.values())==5
    assert sum(int(r['total']) for r in c.values())==97404
    v=unique(read(A/'variants.csv'),'id')
    rp=unique(read(A/'rp.csv'),'id')
    assert len(v)==50303 and len(rp)==2700 and rp.keys()=={i for i,r in v.items() if r['rp']=='strict'}
    assert sum(bool(r['rp']) for r in v.values())==4086
    assert all(r['origin']=='germline' and r['scv_rp'] and r['class'] in {'Pathogenic','Likely pathogenic','Pathogenic/Likely pathogenic'} for r in rp.values())
    assert all(not r['ac_exome'] and not r['an_exome'] or 0<int(r['ac_exome'])<=int(r['an_exome']) for r in rp.values())
    assert all(all(r[k]==x for k,x in v[i].items()) for i,r in rp.items())
    by=Counter(r['gene'] for r in rp.values())
    miss=Counter(r['gene'] for r in rp.values() if r['effect']=='missense')
    assert (len(by),len(miss),miss.total())==(73,46,481)
    classes=unique(read(D/'classes.csv'),'gene')
    dna=unique(read(D/'substitutions.csv'),'gene')
    assert classes.keys()==genes==dna.keys()
    for k in genes:
        assert by[k]==int(c[k]['rp_strict'])==sum(int(x) for key,x in classes[k].items() if key!='gene')
        assert miss[k]==int(g[k]['cases'])==int(c[k]['missense_rp'])
        assert int(c[k]['snv_rp'])==int(dna[k]['transitions'])+int(dna[k]['transversions'])
    borders={(r['gene'],r['cds']):r['context_genomic'] for r in read(A/'boundaries.csv')}
    assert len(borders)==2702
    pairs=read(D/'pairs.csv')
    panels=['primary','3','5','7','aa','benign']
    for panel in panels:
        rr=[r for r in pairs if r['dashboard']==panel]
        unique(rr,'rp_id')
        assert len({(r['gene'],r['ref_id']) for r in rr})==len(rr)
        count=Counter(r['gene'] for r in rr)
        assert all(int(g[k]['pairs_'+panel])==count[k] for k in genes)
        for r in rr:
            x=rp[r['rp_id']]
            assert x['gene']==r['gene'] and x['effect']=='missense' and x['cds']==r['rp_nt']
            assert r['rp_substitution']==r['ref_substitution'] and r['rp_cpg']==r['ref_cpg']
            assert (r['group']=='discovery')==(r['gene'] in {'RHO','EYS','USH2A'})
            for side in ['rp_','ref_']:
                ctx=r[side+'ctx3'] or borders[(r['gene'],r[side+'nt'])]
                assert ctx[1]==r[side+'substitution'][0] and int(r[side+'cpg'])==int('CG' in ctx)
                assert 1<=(int(r[side+'nt'])+2)//3==int(r[side+'pos'])<=int(c[r['gene']]['aa'])
            if panel.isdigit():assert r['rp_ctx'+panel]==r['ref_ctx'+panel]!=''
            if panel=='aa':
                assert r['rp_aa'][0]==r['ref_aa'][0] and (int(r['rp_nt'])-int(r['ref_nt']))%3==0
            if panel=='benign':assert v[r['ref_id']]['class'] in {'Benign','Likely benign','Benign/Likely benign'}
    primary=read(D/'tests.csv')
    spatial=read(D/'space.csv')
    alt=read(D/'sensitivity.csv')
    assert len(primary)==27 and len(spatial)==24 and len(alt)==135
    assert {x['gene'] for x in spatial}=={k for k in genes if int(g[k]['pairs_primary'])>=10}
    bh(primary+spatial)
    bh(alt)
    for r in primary+alt:
        rows=[x for x in pairs if x['dashboard']==r['dashboard'] and r['group'] in ('all',x['group'])]
        a,b=['rp_'+r['metric'],'ref_'+r['metric']]
        z=[x for x in rows if x[a] and x[b]]
        assert len(z)==int(r['pairs']) and len({x['gene'] for x in z})==int(r['genes'])
        assert bool(r['p'])==(len(z)>=20)
        if z:assert abs(statistics.mean(float(x[a])-float(x[b]) for x in z)-float(r['delta']))<=5.01e-7
    assert read(D.parent/'rna/translation.csv')==[r for r in primary+alt if r['metric'] in ('pause','codon','junction','third')]
    rematch=read(D/'rematching.csv')
    assert len(rematch)==20 and all(sum(int(r[k]) for k in ('positive','negative','zeros'))==500 for r in rematch)
    rho=read(BASE/'findings/rho_pairs.csv')
    assert len(rho)==118 and all(abs(float(r['trafficking'])-float(r['background'])-float(r['deviation']))<2e-8 for r in rho)
    unused=348-len({r['position'] for r in rho})
    assert all(int(r['n'])==unused for r in read(D/'rho_phase.csv'))
    assert unused==256 and sum(r['group']=='rp' and float(r['trafficking'])>=.7 for r in rho)==19
    segments=read(BASE/'findings/segments.csv')
    topology=read(BASE/'findings/topology.csv')
    assert len(topology)==10
    for r in topology:
        k=r['gene']
        rr=[x for x in pairs if x['gene']==k and x['dashboard']=='primary']
        assert len(rr)==int(r['pairs'])
        for side in ('rp','ref'):
            assert sum(any(t['gene']==k and int(t['start'])<=int(x[side+'_pos'])<=int(t['end']) for t in segments) for x in rr)==int(r[side])
    assert {r['gene'] for r in spatial if r['test']=='gaps' and float(r['q'])<.05}=={'RHO','USH2A','PRPH2','EYS'}
    assert not any(float(r['q'])<.05 for r in spatial if r['test']=='spectrum')
    assert (BASE/'reports/Phase3.pdf').read_bytes().startswith(b'%PDF')
    sim=read(BASE/'simulations/scenarios.csv')
    assert len(sim)==720 and sum(int(r['n']) for r in sim if r['year']=='1')==2250000
    print('OK · 96 genes, 2,700 RP variants, six pairings, CpG, multiple adjustments, RHO and simulations.')

if __name__=='__main__':main()
