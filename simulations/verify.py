"""Validates the model, factorial design, boundaries and identifiers without network."""
from itertools import product
import numpy as np
from model import HERE, TEMPOS, PERFIS, FASES, ALVOS, PARES, ler, curso, amostrar, label
from anchors import historia
from compare import composition
from prioritize import classificar, OBJETIVOS


def validar_dinamica():
    p=amostrar(300,'intermediate')
    for k,v in amostrar(1000,'intermediate').items():
        np.testing.assert_array_equal(p[k],v[:300])
    base=curso(p)
    for ids in ALVOS:
        nulo=curso(p,ids,'null')
        antigo=None
        for y in TEMPOS:
            assert np.isfinite(base[y]).all()
            np.testing.assert_array_equal(nulo[y],base[y])
            if antigo is not None: assert np.all(base[y]<=antigo)
            antigo=base[y]
    # The model only restores what is able to reach the circuit.
    for ids in ((8,),(9,),(10,),(9,10)):
        x=curso(dict(p,I=np.zeros(len(p['I']))),ids)
        assert np.max(x[20][:,0])==0
    # No repercussions just by overcoming the transport restriction, without stability.
    neutros=[((4,),dict(estabilidade=.5)),((2,),dict(papel_glial=.5)),
             ((5,),dict(rna=0)),((6,),dict(ferro=.5)),((7,),dict(cng=0)),
             ((9,),dict(conexao=0)),((10,),dict(banda=0))]
    for ids,sub in neutros:
        np.testing.assert_array_equal(curso(dict(p,**sub),ids)[5],base[5])
    for k in [0.,1.]:
        d=curso(dict(p,estabilidade=k),(4,))[5][:,1]-base[5][:,1]
        assert np.all((2*k-1)*d>0)
    # H10 has an effect only on the signal, does not create photoreceptors.
    np.testing.assert_array_equal(curso(p,(10,))[5][:,1:],base[5][:,1:])


def validar_grade():
    for file,ids in [('scenarios',ALVOS),('interactions',PARES)]:
        table=ler(HERE/(file+'.csv'))
        keys={(x['id'],x['stage'],x['scenario'],int(x['year'])) for x in table}
        assert len(table)==len(keys)
        assert keys==set(product(map(label,ids),FASES,PERFIS,TEMPOS))
        for r in table:
            q=[float(r[k]) for k in ('p025','median','p975')]
            assert q==sorted(q)
            assert 10000<=int(r['n'])<=100000 and float(r['error_mc'])<=.10
            u,v=float(r['positive']),float(r['negative'])
            assert 0<=u+v<=1.000001 and min(u,v)>=0
            if r['scenario']=='null':
                assert q==[0,0,0] and u+v==0
    alt=ler(HERE/'alternatives.csv')
    assert len(alt)==len(FASES)*len(ALVOS)*len(TEMPOS)*8
    def comparar(test):
        return {(r['id'],r['stage'],r['year']):float(r['median']) for r in alt if r['test']==test}
    ref=comparar('reference')
    passo=comparar('passo trimestral')
    assert max(abs(ref[k]-passo[k]) for k in ref)<.05
    cont={r['control']:r for r in ler(HERE/'controls.csv')}
    assert cont['RPE65']['category']=='favourable' and cont['Valproato']['category']=='unfavourable'
    assert sum(x['category']=='inconclusive' for x in cont.values())==4
    assert len(ler(HERE/'rho_scenarios.csv'))==16
    for r in ler(HERE/'rho_scenarios.csv'):
        assert (float(r['stability'])-.5)*float(r['mean'])>=0
        assert float(r['stability'])!=.5 or float(r['mean'])==0
    for r in ler(HERE/'projections.csv'):
        if r['reduction_min_pct']:
            assert 0<=float(r['reduction_min_pct'])<=100
    pmids={x['pmid'] for f in ['data/publications.csv','literature/index.csv']
           for x in ler(HERE.parent/f) if x['retracted']=='no'}
    for f in ['criteria.csv','rates.csv','series.csv']:
        for r in ler(HERE/f):
            assert set(r.get('pmids',r.get('pmid')).split())<=pmids
    for name,rows in [('mixtures',list(composition())),('projections',list(historia())),
                      ('priorities',classificar())]:
        tab=ler(HERE/(name+'.csv'))
        assert len(rows)==len(tab)
        for a,b in zip(rows,tab):
            for k,v in a.items():
                if isinstance(v,str):assert v==b[k],(name,k,v,b[k])
                else:assert abs(v-float(b[k]))<1e-6,(name,k,v,b[k])
    ranks=ler(HERE/'priorities.csv')
    for obj,ids in OBJETIVOS.items():
        group=[r for r in ranks if r['objective']==obj]
        assert set(ids)=={r['id'] for r in group}
        for x in group:
            assert 0<=float(x['index_min'])<=float(x['index_max'])<=100
            assert 0<=float(x['top_min'])<=float(x['top_gaps_equal'])<=float(x['top_max'])<=1
        assert abs(sum(float(r['top_gaps_equal']) for r in group)-1)<1e-5


if __name__=='__main__':
    validar_dinamica()
    validar_grade()
    print('OK · H01 to H10, five pairs, invariants, convergence, controls and three priorities.')
