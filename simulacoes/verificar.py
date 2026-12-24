"""Valida o modelo, o desenho fatorial, os limites e os identificadores sem rede."""
from itertools import product
import numpy as np
from modelo import HERE, TEMPOS, PERFIS, FASES, ALVOS, PARES, ler, curso, amostrar, rotulo
from ancoras import historia
from confrontar import composicao
from priorizar import classificar, OBJETIVOS


def validar_dinamica():
    p=amostrar(300,'intermediário')
    for k,v in amostrar(1000,'intermediário').items():
        np.testing.assert_array_equal(p[k],v[:300])
    base=curso(p)
    for ids in ALVOS:
        nulo=curso(p,ids,'nulo')
        antigo=None
        for y in TEMPOS:
            assert np.isfinite(base[y]).all()
            np.testing.assert_array_equal(nulo[y],base[y])
            if antigo is not None: assert np.all(base[y]<=antigo)
            antigo=base[y]
    # O modelo só restaura o que tiver condições de chegar ao circuito.
    for ids in ((8,),(9,),(10,),(9,10)):
        x=curso(dict(p,I=np.zeros(len(p['I']))),ids)
        assert np.max(x[20][:,0])==0
    # Nenhuma repercussão apenas por superar a restrição de transporte, sem estabilidade.
    neutros=[((4,),dict(estabilidade=.5)),((2,),dict(papel_glial=.5)),
             ((5,),dict(rna=0)),((6,),dict(ferro=.5)),((7,),dict(cng=0)),
             ((9,),dict(conexao=0)),((10,),dict(banda=0))]
    for ids,sub in neutros:
        np.testing.assert_array_equal(curso(dict(p,**sub),ids)[5],base[5])
    for k in [0.,1.]:
        d=curso(dict(p,estabilidade=k),(4,))[5][:,1]-base[5][:,1]
        assert np.all((2*k-1)*d>0)
    # H10 tem efeito apenas no sinal, não cria fotorreceptores.
    np.testing.assert_array_equal(curso(p,(10,))[5][:,1:],base[5][:,1:])


def validar_grade():
    for file,ids in [('cenarios',ALVOS),('interacoes',PARES)]:
        table=ler(HERE/(file+'.csv'))
        keys={(x['id'],x['estagio'],x['cenario'],int(x['ano'])) for x in table}
        assert len(table)==len(keys)
        assert keys==set(product(map(rotulo,ids),FASES,PERFIS,TEMPOS))
        for r in table:
            q=[float(r[k]) for k in ('p025','mediana','p975')]
            assert q==sorted(q)
            assert 10000<=int(r['n'])<=100000 and float(r['erro_mc'])<=.10
            u,v=float(r['positivo']),float(r['negativo'])
            assert 0<=u+v<=1.000001 and min(u,v)>=0
            if r['cenario']=='nulo':
                assert q==[0,0,0] and u+v==0
    alt=ler(HERE/'alternativas.csv')
    assert len(alt)==len(FASES)*len(ALVOS)*len(TEMPOS)*8
    def comparar(teste):
        return {(r['id'],r['estagio'],r['ano']):float(r['mediana']) for r in alt if r['teste']==teste}
    ref=comparar('referência')
    passo=comparar('passo trimestral')
    assert max(abs(ref[k]-passo[k]) for k in ref)<.05
    cont={r['controle']:r for r in ler(HERE/'controles.csv')}
    assert cont['RPE65']['categoria']=='favorável' and cont['Valproato']['categoria']=='desfavorável'
    assert sum(x['categoria']=='inconclusivo' for x in cont.values())==4
    assert len(ler(HERE/'rho_cenarios.csv'))==16
    for r in ler(HERE/'rho_cenarios.csv'):
        assert (float(r['estabilidade'])-.5)*float(r['media'])>=0
        assert float(r['estabilidade'])!=.5 or float(r['media'])==0
    for r in ler(HERE/'projecoes.csv'):
        if r['reducao_min_pct']:
            assert 0<=float(r['reducao_min_pct'])<=100
    pmids={x['pmid'] for f in ['dados/publicacoes.csv','literatura/indice.csv']
           for x in ler(HERE.parent/f) if x['retratado']=='nao'}
    for f in ['criterios.csv','taxas.csv','series.csv']:
        for r in ler(HERE/f):
            assert set(r.get('pmids',r.get('pmid')).split())<=pmids
    for name,rows in [('misturas',list(composicao())),('projecoes',list(historia())),
                      ('prioridades',classificar())]:
        tab=ler(HERE/(name+'.csv'))
        assert len(rows)==len(tab)
        for a,b in zip(rows,tab):
            for k,v in a.items():
                if isinstance(v,str):assert v==b[k],(name,k,v,b[k])
                else:assert abs(v-float(b[k]))<1e-6,(name,k,v,b[k])
    ranks=ler(HERE/'prioridades.csv')
    for obj,ids in OBJETIVOS.items():
        grupo=[r for r in ranks if r['objetivo']==obj]
        assert set(ids)=={r['id'] for r in grupo}
        for x in grupo:
            assert 0<=float(x['indice_min'])<=float(x['indice_max'])<=100
            assert 0<=float(x['top_min'])<=float(x['top_lacunas_iguais'])<=float(x['top_max'])<=1
        assert abs(sum(float(r['top_lacunas_iguais']) for r in grupo)-1)<1e-5


if __name__=='__main__':
    validar_dinamica()
    validar_grade()
    print('OK · H01 a H10, cinco pares, invariantes, convergência, controles e três prioridades.')
