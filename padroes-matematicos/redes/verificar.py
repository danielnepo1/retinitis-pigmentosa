"""Confere resultados a partir das tabelas públicas sem baixar dados brutos."""
import argparse
from collections import Counter,defaultdict
from itertools import permutations
from math import isclose
import numpy as np
from scipy.stats import spearmanr
from fontes import HERE,read
from figura import svg
from sensibilidade import challenge,contrasts,inspect_network
from m05 import recompute


def same(data,name):
    saved=read(HERE/name)
    assert len(saved)==len(data)
    for old,new in zip(saved,data):
        assert old.keys()==new.keys()
        for k,v in new.items():
            if str(v)!=old[k]:
                assert isclose(float(v),float(old[k]),abs_tol=1e-9), (k,v,old[k])


def bh(rows):
    ordered=sorted(rows,key=lambda r:float(r['p']))
    last=1.
    for i,row in reversed(list(enumerate(ordered,1))):
        p=float(row['p'])
        assert 0<p<=1
        last=min(last,p*len(rows)/i)
        assert isclose(float(row['q_bh']),last,abs_tol=1e-10)


def m04():
    src=read(HERE/'marcadores.csv')
    out=read(HERE/'temporal.csv')
    assert len(src)==121 and len(out)==39
    signals=defaultdict(dict)
    ages=defaultdict(list)
    for r in src:
        a,b=float(r['mediana_modelo']),float(r['mediana_referencia'])
        val=a-b if r['escala']=='VST' else np.log2((a+1)/(b+1))
        assert isclose(val,float(r['efeito']),abs_tol=1e-9)
        m,t,name=r['modelo'],r['contraste'],r['modulo']
        signals[(m,t,name)][r['gene']]=val
        if t not in ages[m]:ages[m].append(t)
    assert len(signals)==33
    bh(out)
    for r in out:
        m,t,name=r['modelo'],r['contraste'],r['modulo']
        if t.startswith('Variação'):
            first,last=(signals[m,ages[m][j],name] for j in (0,-1))
            values=[last[g]-first[g] for g in first]
        else:
            values=list(signals[m,t,name].values())
        assert len(values)==int(r['marcadores'])
        assert sum(v<0 for v in values)==int(r['em_queda'])
        assert isclose(np.median(values),float(r['mediana']),abs_tol=1e-9)
        assert float(r['nulo_p025'])<=float(r['nulo_p50'])<=float(r['nulo_p975'])
    sims=challenge(src)
    same(sims,'degrau.csv')
    errors=list(contrasts(sims))
    same(errors,'desempenho.csv')
    assert errors[0]['mae_degrau']>errors[0]['mae_media']
    assert {x['modelo'] for x in sims if x['grupo']=='ajuste'}=={'PDE6B'}
    assert {x['modelo'] for x in sims if x['grupo']=='confronto'}=={'PRPF31','RP2'}


def m05():
    cohorts={r['gene']:r for r in read(HERE/'coorte.csv')}
    assert len(cohorts)==14 and sum(int(x['n_baseline']) for x in cohorts.values())==473
    net=read(HERE/'distancias.csv')
    assert len(net)==192 and len({r['gene'] for r in net})==96
    assert Counter(r['corte'] for r in net if r['status']=='incluído')=={'400':74,'700':52}
    for r in net:
        for axis in ('H01','H03','H06','M04','visual'):
            if r['status']=='incluído':assert 0<float(r[axis])<=1
            else:assert not r[axis]
    results,pred=recompute()
    same(results,'associacoes.csv')
    same(pred,'predicao.csv')
    same(inspect_network(net,cohorts),'robustez.csv')
    tests=[r for r in results if r['modulo']!='visual']
    assert len(tests)==24 and min(x['q_bh'] for x in tests)>.05
    bh(tests)
    for r in results:
        if r['modulo']=='visual':assert r['p']<.001 and r['rho']>0
        if r['medida']=='maior declínio anual':
            rows=[(float(t[r['modulo']]),float(cohorts[t['gene']]['queda_pct_ano']))
                  for t in net if t['corte']==r['corte'] and t['status']=='incluído'
                  and t['gene'] in cohorts and cohorts[t['gene']]['queda_pct_ano']]
            x,y=zip(*rows)
            rho=spearmanr(x,y).statistic
            assert isclose(rho,r['rho'],abs_tol=1e-9)
            tails=[abs(spearmanr(x,s).statistic)>=abs(rho)-1e-10 for s in permutations(y)]
            assert isclose(np.mean(tails),r['p'],abs_tol=1e-9)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--matrizes',action='store_true',help='Refaz os nulos dos organoides usando arquivos GEO')
    args=parser.parse_args()
    m04()
    m05()
    if args.matrizes:
        from m04 import calculate
        a,b=calculate()
        same(a,'marcadores.csv')
        same(b,'temporal.csv')
    assert svg()==(HERE/'painel.svg').read_text()
    print('OK · M04 e M05 · 121 medidas, 39 testes de expressão, 96 genes, 24 testes clínicos e dois controles.')
