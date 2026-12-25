"""Conditional editorial priorities, never assigns any probability of cure."""
import numpy as np
from model import HERE, SEED, ler, salvar

OBJETIVOS={
    'Correction of the cause':('H04','H05'),
    'Preserving':('H01','H02','H03','H04','H05','H06','H07'),
    'Recovery':('H08','H09','H10'),
}
PESOS=np.array([.25,.20,.15,.15,.15,.10])
CRITERIOS='evidence cause durability safety replication scope'.split()


def classificar():
    notas=ler(HERE/'criteria.csv')
    titulos={r['id']:r['title'] for r in ler(HERE.parent/'hypotheses/questions.tsv')}
    rng=np.random.default_rng(SEED+1)
    pesos=rng.dirichlet(20*PESOS,size=100000)
    # Penalizes signs without consistent direction under model changes.
    robustness={}
    alt=ler(HERE/'alternatives.csv')
    for item in notas:
        hid=item['id']
        phase='advanced' if hid in OBJETIVOS['Recovery'] else 'intermediate'
        fr=[float(x['positive']) for x in alt if x['id']==hid and x['stage']==phase
            and x['year']=='5' and x['test']!='passo trimestral']
        assert len(fr)==7
        limit=1 if min(fr)<.75 else 4
        robustness[hid]=min(limit,int(item['replication']))
        item['replication']=robustness[hid]
    saida=[]
    for obj,alvos in OBJETIVOS.items():
        group=[x for x in notas if x['id'] in alvos]
        mat=np.array([[np.nan if x[k]=='' else float(x[k]) for k in CRITERIOS] for x in group])
        assert np.all(np.isnan(mat[:,2:4])) and np.isnan(mat).sum()==2*len(group)
        low=np.nan_to_num(mat,nan=0)*25
        high=np.nan_to_num(mat,nan=4)*25
        lo,hi=(x@PESOS for x in (low,high))
        scores,majorados=pesos@low.T,pesos@high.T
        for j,x in enumerate(group):
            outros=np.arange(len(group))!=j
            fixo=np.max(scores[:,outros],axis=1)
            saida.append(dict(objective=obj,id=x['id'],title=titulos[x['id']],
                    status='provisional',order=1+sum(lo>lo[j]+1e-8),index_min=lo[j],index_max=hi[j],
                    top_min=np.mean(scores[:,j]>majorados[:,outros].max(axis=1)),
                    top_max=np.mean(majorados[:,j]>fixo),reason=x['reason'],
                    top_gaps_equal=np.mean(scores[:,j]>fixo),
                    robustness=robustness[x['id']],without_data='durability safety'))
    return sorted(saida,key=lambda r:(tuple(OBJETIVOS).index(r['objective']),r['order'],r['id']))


if __name__=='__main__':
    salvar('priorities.csv',classificar())
