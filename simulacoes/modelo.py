"""Modelo de cenários. As variáveis normalizadas não são escalas clínicas."""
from pathlib import Path
import csv
import numpy as np
from scipy.stats import spearmanr

HERE=Path(__file__).resolve().parent
SEED=533561
TEMPOS=(1,5,10,20)
PERFIS=('persistente','transitório','com custo','nulo')
# Limites iniciais de bastonetes, cones, epitélio, glia e circuito.
FASES={
    'inicial':((.65,.95),(.80,.99),(.80,1),(.80,1),(.90,1)),
    'intermediário':((.15,.55),(.40,.80),(.55,.95),(.60,.95),(.70,.98)),
    'avançado':((0,.10),(.01,.20),(.20,.70),(.30,.85),(.30,.90)),
}
PARES=((1,3),(1,5),(1,6),(2,8),(9,10))
ALVOS=[(i,) for i in range(1,11)]+list(PARES)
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


def rotulo(ids):
    return '+'.join(f'H{i:02}' for i in ids)


def amostrar(n,etapa):
    # Mesmas quantilas e mecanismos para todos os braços. Não são pacientes.
    names='B C E G I k '.split()+sorted(set(' '.join(PARAMS.values()).split()))
    rng=np.random.default_rng(SEED)
    u=rng.random((n,len(names)+5))
    x=dict(zip(names,u.T))
    for j,lim in enumerate([*FASES[etapa],(.03,.16)]):
        x[names[j]]=lim[0]+(lim[1]-lim[0])*x[names[j]]
    w=-np.log1p(-u[:,-5:])
    for name,y in zip('gen met nad ox gli'.split(),(w/w.sum(axis=1)[:,None]).T):
        x['w_'+name]=y
    return x


def curso(p,ids=(),perfil='persistente',potencia=.5,dt=.5,feedback=0.,alternativa=''):
    """Integra riscos congelados por passo. Não altera os parâmetros sorteados."""
    assert perfil in PERFIS and dt in (1.,.5,.25) and 0<=potencia<=1
    b,c,e,g,i,k=(p[v] for v in 'B C E G I k'.split())
    gen,met,nad,ox,gli=(p['w_'+v] for v in 'gen met nad ox gli'.split())
    u=np.zeros(11)
    if perfil!='nulo':
        u[list(ids)]=potencia
    if 1 in ids:
        recursos=(p['glicose']*p['lactato'] if alternativa=='ambas' else
                  1-(1-p['glicose'])*(1-p['lactato']))
    else:recursos=0.
    saida={}
    for step in range(1,int(max(TEMPOS)/dt)+1):
        t=dt*step
        a=u*(2**(-(t-dt/2)/2)) if perfil=='transitório' else u
        h1=a[1]*recursos
        h2=a[2]*(2*p['papel_glial']-1) if 2 in ids else 0.
        h3=a[3]*p['nad'] if 3 in ids else 0.
        h4=a[4]*p['trafego']*(2*p['estabilidade']-1) if 4 in ids else 0.
        h5=a[5]*p['rna']*p['proteina'] if 5 in ids else 0.
        h6=a[6]*(1-2*p['ferro']) if 6 in ids else 0.
        h7=a[7]*p['cng']*p['parp'] if 7 in ids else 0.
        perda=a[8]*p['custo_glia'] if 8 in ids else 0.
        # O papel glial da H02 é uma hipótese com sinal incerto.
        suporte=np.clip(g*(1-perda)+h2*(1-g*(1-perda)),0,1) if 2 in ids or 8 in ids else g
        falta=1-b
        m=falta*(1-h1)
        d=(.25+.75*(falta if alternativa=='NAD independente' else m))*(1-h3)
        o=(.5*falta+.5*(1-e))*(1-h6)
        h_cone=k*(gen*(1-h5)+met*m+nad*d+ox*o+gli*(1-suporte))
        h_rod=k*(1+.25*(1-e))*(1-h4)*(1-h5)*(1-h7)
        h_epr=.4*k*(1-h6)
        # Sensibilidade à retroalimentação por perda local.
        h_cone*=1+feedback*(1-c)
        h_glia=.25*k*falta
        h_interno=.2*k*(1-c)+(len(ids)*.02 if perfil=='com custo' else 0.)
        b=b*np.exp(-dt*h_rod)
        c=c*np.exp(-dt*h_cone)
        e=e*np.exp(-dt*h_epr)
        g=g*np.exp(-dt*h_glia)
        i=i*np.exp(-dt*h_interno)
        if t in TEMPOS:
            # Componentes de recuperação são frações do espaço vago em cada avaliação.
            # O termo assistido não adiciona fotorreceptores.
            ganho=potencia if perfil!='nulo' else 0.
            if perfil=='transitório':ganho*=2**(-t/2)
            novos=enxerto=assistido=0.
            if 8 in ids:
                novos=ganho*g*p['destino']*p['conexao']*(1-np.exp(-t/2))
            if 9 in ids:
                enxerto=ganho*p['sobrevida']*p['conexao']*(1-np.exp(-t/2))
            if 10 in ids:
                assistido=ganho*p['conversao']*p['banda']/(1+p['ruido'])
            reposicao=c+(1-c)*(novos+enxerto)
            if alternativa=='sem sobreposição':
                sinal=np.minimum(1.,reposicao+(1-c)*assistido)
            else:
                sinal=reposicao+(1-reposicao)*assistido
            saida[int(t)]=np.column_stack([100*i*sinal,b,c,e,g,i,reposicao])
    return saida


def resumir(delta):
    q=np.quantile(delta,[.025,.5,.975])
    return dict(n=len(delta),mediana=q[1],p025=q[0],p975=q[2],
                positivo=np.mean(delta>1e-10),negativo=np.mean(delta < -1e-10),
                media=np.mean(delta),erro_mc=np.std(delta,ddof=1)/np.sqrt(len(delta)))


def executar(n,etapa,perfil,**opts):
    # Um mesmo estado de referência para todas as comparações, inclusive de pares.
    p=amostrar(n,etapa)
    ref=curso(p,**opts)
    diffs={}
    cenarios=[]
    interacoes=[]
    corr=[]
    for ids in ALVOS:
        tr=curso(p,ids,perfil,**opts)
        for ano in TEMPOS:
            y=tr[ano][:,0]
            assert np.all((0<=y)&(y<=100))
            delta=y-ref[ano][:,0]
            meta=dict(id=rotulo(ids),estagio=etapa,cenario=perfil,ano=ano)
            # Taxa contínua de dano adicional que consumiria eventual ganho.
            custo=np.log(y/ref[ano][:,0])/ano
            cenarios.append(dict(**meta,**resumir(delta),referencia=np.median(ref[ano][:,0]),
                                 com_acao=np.median(y),delta_cones=np.median(tr[ano][:,2]-ref[ano][:,2]),
                                 delta_bastonetes=np.median(tr[ano][:,1]-ref[ano][:,1]),
                                 delta_reposicao=np.median(tr[ano][:,6]-tr[ano][:,2]),
                                 margem_anual=np.median(custo)))
            if len(ids)==1:
                diffs[ids[0],ano]=delta
            else:
                a,b=[diffs[x,ano] for x in ids]
                interacoes.append(dict(**meta,**resumir(delta-a-b),
                                       supera_melhor=np.mean(delta-np.maximum(a,b)>1e-10)))
            if not opts and perfil=='persistente' and ano in (5,20):
                param_names=sorted(set(' '.join(PARAMS[j] for j in ids).split()))
                for name in ['k','B','C','E','G','I',*param_names]:
                    rho=float(spearmanr(p[name],delta).statistic)
                    low,high=np.quantile(p[name],[.25,.75])
                    corr.append(dict(**meta,parametro=name,rho=rho,
                                     mediana_quartil_inferior=np.median(delta[p[name]<=low]),
                                     mediana_quartil_superior=np.median(delta[p[name]>=high])))
    return cenarios,interacoes,corr


def main():
    out=[[],[],[]]
    alt=[]
    for fase in FASES:
        for perfil in PERFIS:
            for n in (10000,40000,100000):
                tables=executar(n,fase,perfil)
                err=max(r['erro_mc'] for z in tables[:2] for r in z)
                if err<=.10:break
            print(fase,perfil,n,'erro MC máx.',round(err,5),flush=True)
            for i,t in enumerate(tables):out[i].extend(t)
        for name,opts in [('referência',dict(dt=.5)),('passo trimestral',dict(dt=.25)),
                          ('potência 0,25',dict(potencia=.25)),('potência 0,75',dict(potencia=.75)),
                          ('retroalimentação',dict(feedback=1.)),('ambos os substratos',dict(alternativa='ambas')),
                          ('NAD independente',dict(alternativa='NAD independente')),
                          ('sem sobreposição',dict(alternativa='sem sobreposição'))]:
            cen,pares,_=executar(10000,fase,'persistente',**opts)
            efeito={(r['id'],r['ano']):r['mediana'] for r in pares}
            for r in cen:
                alt.append(dict(id=r['id'],estagio=fase,teste=name,ano=r['ano'],
                                mediana=r['mediana'],media=r['media'],positivo=r['positivo'],
                                interacao=efeito.get((r['id'],r['ano']),'')))
    for name,t in zip(['cenarios','interacoes','sensibilidade'],out):
        salvar(name+'.csv',t)
    salvar('alternativas.csv',alt)


if __name__=='__main__':
    main()
