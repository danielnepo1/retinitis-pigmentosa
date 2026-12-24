"""Confere sem rede o atlas, o pareamento e a aritmética dos resultados da Fase 3."""
from collections import Counter
import csv, re, statistics
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
A=BASE/'atlas-mutacional'
D=BASE/'padroes-matematicos/dna'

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
    genes={r['gene'] for r in read(BASE/'mecanismos/genes.csv') if r['relacao'].startswith('Disease-causing')}
    c=unique(read(A/'cobertura.csv'),'gene')
    g=unique(read(A/'gnomad.csv'),'gene')
    assert len(genes)==96 and genes==c.keys()==g.keys()
    assert all(r['consultado']=='1' and re.fullmatch('[0-9a-f]{64}',r['sha256']) for r in g.values())
    assert sum(r['mane'].startswith('NR_') for r in c.values())==5
    assert sum(int(r['total']) for r in c.values())==97404
    v=unique(read(A/'variantes.csv'),'id')
    rp=unique(read(A/'rp.csv'),'id')
    assert len(v)==50303 and len(rp)==2700 and rp.keys()=={i for i,r in v.items() if r['rp']=='estrita'}
    assert sum(bool(r['rp']) for r in v.values())==4086
    assert all(r['origem']=='germline' and r['scv_rp'] and r['classe'] in {'Pathogenic','Likely pathogenic','Pathogenic/Likely pathogenic'} for r in rp.values())
    assert all(not r['ac_exoma'] and not r['an_exoma'] or 0<int(r['ac_exoma'])<=int(r['an_exoma']) for r in rp.values())
    assert all(all(r[k]==x for k,x in v[i].items()) for i,r in rp.items())
    by=Counter(r['gene'] for r in rp.values())
    miss=Counter(r['gene'] for r in rp.values() if r['efeito']=='missense')
    assert (len(by),len(miss),miss.total())==(73,46,481)
    classes=unique(read(D/'classes.csv'),'gene')
    dna=unique(read(D/'substituicoes.csv'),'gene')
    assert classes.keys()==genes==dna.keys()
    for k in genes:
        assert by[k]==int(c[k]['rp_estrita'])==sum(int(x) for key,x in classes[k].items() if key!='gene')
        assert miss[k]==int(g[k]['casos'])==int(c[k]['missense_rp'])
        assert int(c[k]['snv_rp'])==int(dna[k]['transicoes'])+int(dna[k]['transversoes'])
    borders={(r['gene'],r['cds']):r['contexto_genomico'] for r in read(A/'bordas.csv')}
    assert len(borders)==2702
    pairs=read(D/'pares.csv')
    panels=['principal','3','5','7','aa','benignas']
    for panel in panels:
        rr=[r for r in pairs if r['painel']==panel]
        unique(rr,'rp_id')
        assert len({(r['gene'],r['ref_id']) for r in rr})==len(rr)
        count=Counter(r['gene'] for r in rr)
        assert all(int(g[k]['pares_'+panel])==count[k] for k in genes)
        for r in rr:
            x=rp[r['rp_id']]
            assert x['gene']==r['gene'] and x['efeito']=='missense' and x['cds']==r['rp_nt']
            assert r['rp_troca']==r['ref_troca'] and r['rp_cpg']==r['ref_cpg']
            assert (r['grupo']=='descoberta')==(r['gene'] in {'RHO','EYS','USH2A'})
            for side in ['rp_','ref_']:
                ctx=r[side+'ctx3'] or borders[(r['gene'],r[side+'nt'])]
                assert ctx[1]==r[side+'troca'][0] and int(r[side+'cpg'])==int('CG' in ctx)
                assert 1<=(int(r[side+'nt'])+2)//3==int(r[side+'pos'])<=int(c[r['gene']]['aa'])
            if panel.isdigit():assert r['rp_ctx'+panel]==r['ref_ctx'+panel]!=''
            if panel=='aa':
                assert r['rp_aa'][0]==r['ref_aa'][0] and (int(r['rp_nt'])-int(r['ref_nt']))%3==0
            if panel=='benignas':assert v[r['ref_id']]['classe'] in {'Benign','Likely benign','Benign/Likely benign'}
    primary=read(D/'testes.csv')
    spatial=read(D/'espaco.csv')
    alt=read(D/'sensibilidade.csv')
    assert len(primary)==27 and len(spatial)==24 and len(alt)==135
    assert {x['gene'] for x in spatial}=={k for k in genes if int(g[k]['pares_principal'])>=10}
    bh(primary+spatial)
    bh(alt)
    for r in primary+alt:
        rows=[x for x in pairs if x['painel']==r['painel'] and r['grupo'] in ('todos',x['grupo'])]
        a,b=['rp_'+r['metrica'],'ref_'+r['metrica']]
        z=[x for x in rows if x[a] and x[b]]
        assert len(z)==int(r['pares']) and len({x['gene'] for x in z})==int(r['genes'])
        assert bool(r['p'])==(len(z)>=20)
        if z:assert abs(statistics.mean(float(x[a])-float(x[b]) for x in z)-float(r['delta']))<=5.01e-7
    assert read(D.parent/'rna/traducao.csv')==[r for r in primary+alt if r['metrica'] in ('pausa','codon','juncao','terceira')]
    rematch=read(D/'repareamento.csv')
    assert len(rematch)==20 and all(sum(int(r[k]) for k in ('positivos','negativos','zeros'))==500 for r in rematch)
    rho=read(BASE/'descobertas/rho_pares.csv')
    assert len(rho)==118 and all(abs(float(r['trafego'])-float(r['fundo'])-float(r['desvio']))<2e-8 for r in rho)
    unused=348-len({r['posicao'] for r in rho})
    assert all(int(r['n'])==unused for r in read(D/'rho_fase.csv'))
    assert unused==256 and sum(r['grupo']=='rp' and float(r['trafego'])>=.7 for r in rho)==19
    segments=read(BASE/'descobertas/segmentos.csv')
    topology=read(BASE/'descobertas/topologia.csv')
    assert len(topology)==10
    for r in topology:
        k=r['gene']
        rr=[x for x in pairs if x['gene']==k and x['painel']=='principal']
        assert len(rr)==int(r['pares'])
        for side in ('rp','ref'):
            assert sum(any(t['gene']==k and int(t['inicio'])<=int(x[side+'_pos'])<=int(t['fim']) for t in segments) for x in rr)==int(r[side])
    assert {r['gene'] for r in spatial if r['teste']=='lacunas' and float(r['q'])<.05}=={'RHO','USH2A','PRPH2','EYS'}
    assert not any(float(r['q'])<.05 for r in spatial if r['teste']=='espectro')
    assert (BASE/'relatorios/Fase3.pdf').read_bytes().startswith(b'%PDF')
    sim=read(BASE/'simulacoes/cenarios.csv')
    assert len(sim)==720 and sum(int(r['n']) for r in sim if r['ano']=='1')==2250000
    print('OK · 96 genes, 2.700 variantes de RP, seis pareamentos, CpG, ajustes múltiplos, RHO e simulações.')

if __name__=='__main__':main()
