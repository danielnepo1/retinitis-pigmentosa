"""The normalized variables are not clinical scales."""
from pathlib import Path
import csv
import numpy as np
from scipy.stats import spearmanr

HERE=Path(__file__).resolve().parent
SEED=533561
TEMPOS=(1,5,10,20)
PERFIS=('persistente','Transitional','with cost','null')
# Initial limits of rod, cone, epithelium, glia and circuit.
FASES={
    'initial':((.65,.95),(.80,.99),(.80,1),(.80,1),(.90,1)),
    'intermediate':((.15,.55),(.40,.80),(.55,.95),(.60,.95),(.70,.98)),
    'advanced':((0,.10),(.01,.20),(.20,.70),(.30,.85),(.30,.90)),
}
PARES=((1,3),(1,5),(1,6),(2,8),(9,10))
ALVOS=[(i,) for i in range(1,11)]+list(PARES)
# Sorting these historical keys determines the seeded draw order.
PARAMETER_LABELS = {'glicose': 'glucose', 'lactato': 'lactate', 'papel_glial': 'role_glial',
                    'estabilidade': 'stability', 'trafego': 'trafficking',
                    'proteina': 'protein', 'destino': 'destination'}
PARAMS={
    1:'glicose lactato',2:'papel_glial',3:'nad',4:'trafego estabilidade',
    5:'rna proteina',6:'ferro',7:'cng parp',8:'destino custo_glia conexao',
    9:'sobrevida conexao',10:'conversao ruido banda',
}


def ler(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t' if path.suffix=='.tsv' else ','))


def salvar(path,rows):
    with (HERE/path).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v
                        for k,v in r.items()})


def label(ids):
    return '+'.join(f'H{i:02}' for i in ids)


def amostrar(n,stage):
    # Same quantillas and mechanisms for all arms.
    names='B C E G I k '.split()+sorted(set(' '.join(PARAMS.values()).split()))
    rng=np.random.default_rng(SEED)
    u=rng.random((n,len(names)+5))
    x=dict(zip(names,u.T))
    for j,lim in enumerate([*FASES[stage],(.03,.16)]):
        x[names[j]]=lim[0]+(lim[1]-lim[0])*x[names[j]]
    w=-np.log1p(-u[:,-5:])
    for name,y in zip('gen met nad ox gli'.split(),(w/w.sum(axis=1)[:,None]).T):
        x['w_'+name]=y
    return x


def curso(p,ids=(),perfil='persistente',potencia=.5,dt=.5,feedback=0.,alternativa=''):
    """It includes frozen risks per step. It does not change the parameters drawn."""
    assert perfil in PERFIS and dt in (1.,.5,.25) and 0<=potencia<=1
    b,c,e,g,i,k=(p[v] for v in 'B C E G I k'.split())
    gen,met,nad,ox,gli=(p['w_'+v] for v in 'gen met nad ox gli'.split())
    u=np.zeros(11)
    if perfil!='null':
        u[list(ids)]=potencia
    if 1 in ids:
        recursos=(p['glicose']*p['lactato'] if alternativa=='ambas' else
                  1-(1-p['glicose'])*(1-p['lactato']))
    else:recursos=0.
    saida={}
    for step in range(1,int(max(TEMPOS)/dt)+1):
        t=dt*step
        a=u*(2**(-(t-dt/2)/2)) if perfil=='Transitional' else u
        h1=a[1]*recursos
        h2=a[2]*(2*p['papel_glial']-1) if 2 in ids else 0.
        h3=a[3]*p['nad'] if 3 in ids else 0.
        h4=a[4]*p['trafego']*(2*p['estabilidade']-1) if 4 in ids else 0.
        h5=a[5]*p['rna']*p['proteina'] if 5 in ids else 0.
        h6=a[6]*(1-2*p['ferro']) if 6 in ids else 0.
        h7=a[7]*p['cng']*p['parp'] if 7 in ids else 0.
        perda=a[8]*p['custo_glia'] if 8 in ids else 0.
        # The glial role of H02 is a hypothesis with uncertain signal.
        suporte=np.clip(g*(1-perda)+h2*(1-g*(1-perda)),0,1) if 2 in ids or 8 in ids else g
        falta=1-b
        m=falta*(1-h1)
        d=(.25+.75*(falta if alternativa=='Independent NAD' else m))*(1-h3)
        o=(.5*falta+.5*(1-e))*(1-h6)
        h_cone=k*(gen*(1-h5)+met*m+nad*d+ox*o+gli*(1-suporte))
        h_rod=k*(1+.25*(1-e))*(1-h4)*(1-h5)*(1-h7)
        h_epr=.4*k*(1-h6)
        # Sensitivity to feedback from local loss.
        h_cone*=1+feedback*(1-c)
        h_glia=.25*k*falta
        h_interno=.2*k*(1-c)+(len(ids)*.02 if perfil=='with cost' else 0.)
        b=b*np.exp(-dt*h_rod)
        c=c*np.exp(-dt*h_cone)
        e=e*np.exp(-dt*h_epr)
        g=g*np.exp(-dt*h_glia)
        i=i*np.exp(-dt*h_interno)
        if t in TEMPOS:
            # Recovery components are fractions of the vacant space in each evaluation.
            # The assisted term does not add photoreceptors.
            gain=potencia if perfil!='null' else 0.
            if perfil=='Transitional':gain*=2**(-t/2)
            novos=enxerto=assistido=0.
            if 8 in ids:
                novos=gain*g*p['destino']*p['conexao']*(1-np.exp(-t/2))
            if 9 in ids:
                enxerto=gain*p['sobrevida']*p['conexao']*(1-np.exp(-t/2))
            if 10 in ids:
                assistido=gain*p['conversao']*p['banda']/(1+p['ruido'])
            reposicao=c+(1-c)*(novos+enxerto)
            if alternativa=='no overlap':
                signal=np.minimum(1.,reposicao+(1-c)*assistido)
            else:
                signal=reposicao+(1-reposicao)*assistido
            saida[int(t)]=np.column_stack([100*i*signal,b,c,e,g,i,reposicao])
    return saida


def resumir(delta):
    q=np.quantile(delta,[.025,.5,.975])
    return dict(n=len(delta),median=q[1],p025=q[0],p975=q[2],
                positive=np.mean(delta>1e-10),negative=np.mean(delta < -1e-10),
                mean=np.mean(delta),error_mc=np.std(delta,ddof=1)/np.sqrt(len(delta)))


def executar(n,stage,perfil,**opts):
    # Same reference state for all comparisons, including pairs.
    p=amostrar(n,stage)
    ref=curso(p,**opts)
    diffs={}
    cenarios=[]
    interacoes=[]
    corr=[]
    for ids in ALVOS:
        tr=curso(p,ids,perfil,**opts)
        for year in TEMPOS:
            y=tr[year][:,0]
            assert np.all((0<=y)&(y<=100))
            delta=y-ref[year][:,0]
            meta=dict(id=label(ids),stage=stage,scenario=perfil,year=year)
            # Continuous rate of additional damage that would consume eventual gain.
            custo=np.log(y/ref[year][:,0])/year
            cenarios.append(dict(**meta,**resumir(delta),reference=np.median(ref[year][:,0]),
                                 with_action=np.median(y),delta_cones=np.median(tr[year][:,2]-ref[year][:,2]),
                                 delta_rods=np.median(tr[year][:,1]-ref[year][:,1]),
                                 delta_replacement=np.median(tr[year][:,6]-tr[year][:,2]),
                                 margin_annual=np.median(custo)))
            if len(ids)==1:
                diffs[ids[0],year]=delta
            else:
                a,b=[diffs[x,year] for x in ids]
                interacoes.append(dict(**meta,**resumir(delta-a-b),
                                       exceeds_best=np.mean(delta-np.maximum(a,b)>1e-10)))
            if not opts and perfil=='persistente' and year in (5,20):
                param_names=sorted(set(' '.join(PARAMS[j] for j in ids).split()))
                for name in ['k','B','C','E','G','I',*param_names]:
                    rho=float(spearmanr(p[name],delta).statistic)
                    low,high=np.quantile(p[name],[.25,.75])
                    corr.append(dict(**meta,parameter=PARAMETER_LABELS.get(name,name),rho=rho,
                                     median_quartile_inferior=np.median(delta[p[name]<=low]),
                                     median_quartile_superior=np.median(delta[p[name]>=high])))
    return cenarios,interacoes,corr


def main():
    out=[[],[],[]]
    alt=[]
    for phase in FASES:
        for perfil in PERFIS:
            for n in (10000,40000,100000):
                tables=executar(n,phase,perfil)
                err=max(r['error_mc'] for z in tables[:2] for r in z)
                if err<=.10:break
            print(phase,perfil,n,'MC max. error',round(err,5),flush=True)
            for i,t in enumerate(tables):out[i].extend(t)
        for name,opts in [('reference',dict(dt=.5)),('passo trimestral',dict(dt=.25)),
                          ('power 0.25',dict(potencia=.25)),('power 0.75',dict(potencia=.75)),
                          ('feedback',dict(feedback=1.)),('both substrates',dict(alternativa='ambas')),
                          ('Independent NAD',dict(alternativa='Independent NAD')),
                          ('no overlap',dict(alternativa='no overlap'))]:
            cen,pairs,_=executar(10000,phase,'persistente',**opts)
            effect={(r['id'],r['year']):r['median'] for r in pairs}
            for r in cen:
                alt.append(dict(id=r['id'],stage=phase,test=name,year=r['year'],
                                median=r['median'],mean=r['mean'],positive=r['positive'],
                                interaction=effect.get((r['id'],r['year']),'')))
    for name,t in zip(['scenarios','interactions','sensitivity'],out):
        salvar(name+'.csv',t)
    salvar('alternatives.csv',alt)


if __name__=='__main__':
    main()
