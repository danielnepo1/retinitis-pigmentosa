"""Prioridades editoriais condicionais. Nunca atribui probabilidade de cura."""
import numpy as np
from modelo import HERE, SEED, ler, salvar

OBJETIVOS={
    'Correção da causa':('H04','H05'),
    'Preservação':('H01','H02','H03','H04','H05','H06','H07'),
    'Recuperação':('H08','H09','H10'),
}
PESOS=np.array([.25,.20,.15,.15,.15,.10])
CRITERIOS='evidencia causa durabilidade seguranca replicacao abrangencia'.split()


def classificar():
    notas=ler(HERE/'criterios.csv')
    titulos={r['id']:r['titulo'] for r in ler(HERE.parent/'hipoteses/perguntas.tsv')}
    rng=np.random.default_rng(SEED+1)
    pesos=rng.dirichlet(20*PESOS,size=100000)
    # Penaliza sinais sem direção consistente sob mudanças do modelo.
    robustez={}
    alt=ler(HERE/'alternativas.csv')
    for item in notas:
        hid=item['id']
        fase='avançado' if hid in OBJETIVOS['Recuperação'] else 'intermediário'
        fr=[float(x['positivo']) for x in alt if x['id']==hid and x['estagio']==fase
            and x['ano']=='5' and x['teste']!='passo trimestral']
        assert len(fr)==7
        limite=1 if min(fr)<.75 else 4
        robustez[hid]=min(limite,int(item['replicacao']))
        item['replicacao']=robustez[hid]
    saida=[]
    for obj,alvos in OBJETIVOS.items():
        grupo=[x for x in notas if x['id'] in alvos]
        mat=np.array([[np.nan if x[k]=='' else float(x[k]) for k in CRITERIOS] for x in grupo])
        assert np.all(np.isnan(mat[:,2:4])) and np.isnan(mat).sum()==2*len(grupo)
        low=np.nan_to_num(mat,nan=0)*25
        high=np.nan_to_num(mat,nan=4)*25
        lo,hi=(x@PESOS for x in (low,high))
        scores,majorados=pesos@low.T,pesos@high.T
        for j,x in enumerate(grupo):
            outros=np.arange(len(grupo))!=j
            fixo=np.max(scores[:,outros],axis=1)
            saida.append(dict(objetivo=obj,id=x['id'],titulo=titulos[x['id']],
                    estado='provisória',ordem=1+sum(lo>lo[j]+1e-8),indice_min=lo[j],indice_max=hi[j],
                    top_min=np.mean(scores[:,j]>majorados[:,outros].max(axis=1)),
                    top_max=np.mean(majorados[:,j]>fixo),motivo=x['motivo'],
                    top_lacunas_iguais=np.mean(scores[:,j]>fixo),
                    robustez=robustez[x['id']],sem_dados='durabilidade segurança'))
    return sorted(saida,key=lambda r:(tuple(OBJETIVOS).index(r['objetivo']),r['ordem'],r['id']))


if __name__=='__main__':
    salvar('prioridades.csv',classificar())
