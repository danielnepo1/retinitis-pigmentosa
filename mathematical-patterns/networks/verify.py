"""It provides results from the public tables without downloading raw data."""
import argparse
from collections import Counter,defaultdict
from itertools import permutations
from math import isclose
import numpy as np
from scipy.stats import spearmanr
from sources import HERE,read
from figure import svg
from sensitivity import challenge,contrasts,inspect_network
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
    src=read(HERE/'markers.csv')
    out=read(HERE/'temporal.csv')
    assert len(src)==121 and len(out)==39
    signals=defaultdict(dict)
    ages=defaultdict(list)
    for r in src:
        a,b=float(r['median_model']),float(r['median_reference'])
        val=a-b if r['scale']=='VST' else np.log2((a+1)/(b+1))
        assert isclose(val,float(r['effect']),abs_tol=1e-9)
        m,t,name=r['model'],r['contrast'],r['module']
        signals[(m,t,name)][r['gene']]=val
        if t not in ages[m]:ages[m].append(t)
    assert len(signals)==33
    bh(out)
    for r in out:
        m,t,name=r['model'],r['contrast'],r['module']
        if t=='Final change less initial':
            first,last=(signals[m,ages[m][j],name] for j in (0,-1))
            values=[last[g]-first[g] for g in first]
        else:
            values=list(signals[m,t,name].values())
        assert len(values)==int(r['markers'])
        assert sum(v<0 for v in values)==int(r['em_decline'])
        assert isclose(np.median(values),float(r['median']),abs_tol=1e-9)
        assert float(r['null_p025'])<=float(r['null_p50'])<=float(r['null_p975'])
    sims=challenge(src)
    same(sims,'step.csv')
    errors=list(contrasts(sims))
    same(errors,'performance.csv')
    assert errors[0]['mae_step']>errors[0]['mae_mean']
    assert {x['model'] for x in sims if x['group']=='fit'}=={'PDE6B'}
    assert {x['model'] for x in sims if x['group']=='confronto'}=={'PRPF31','RP2'}


def m05():
    cohorts={r['gene']:r for r in read(HERE/'cohort.csv')}
    assert len(cohorts)==14 and sum(int(x['n_baseline']) for x in cohorts.values())==473
    net=read(HERE/'distances.csv')
    assert len(net)==192 and len({r['gene'] for r in net})==96
    assert Counter(r['cutoff'] for r in net if r['status']=='included')=={'400':74,'700':52}
    for r in net:
        for axis in ('H01','H03','H06','M04','visual'):
            if r['status']=='included':assert 0<float(r[axis])<=1
            else:assert not r[axis]
    results,pred=recompute()
    same(results,'associations.csv')
    same(pred,'prediction.csv')
    same(inspect_network(net,cohorts),'robustness.csv')
    tests=[r for r in results if r['module']!='visual']
    assert len(tests)==24 and min(x['q_bh'] for x in tests)>.05
    bh(tests)
    for r in results:
        if r['module']=='visual':assert r['p']<.001 and r['rho']>0
        if r['measure']=='the largest annual decline':
            rows=[(float(t[r['module']]),float(cohorts[t['gene']]['decline_pct_year']))
                  for t in net if t['cutoff']==r['cutoff'] and t['status']=='included'
                  and t['gene'] in cohorts and cohorts[t['gene']]['decline_pct_year']]
            x,y=zip(*rows)
            rho=spearmanr(x,y).statistic
            assert isclose(rho,r['rho'],abs_tol=1e-9)
            tails=[abs(spearmanr(x,s).statistic)>=abs(rho)-1e-10 for s in permutations(y)]
            assert isclose(np.mean(tails),r['p'],abs_tol=1e-9)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--matrices','--matrizes',action='store_true',help="Redo the nulls of organoids using GEO files")
    args=parser.parse_args()
    m04()
    m05()
    if args.matrices:
        from m04 import calculate
        a,b=calculate()
        same(a,'markers.csv')
        same(b,'temporal.csv')
    assert svg()==(HERE/'dashboard.svg').read_text()
    print('OK · M04 and M05 · 121 measurements, 39 expression tests, 96 genes, 24 clinical tests and two controls.')
