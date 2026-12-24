"""Análises exploratórias adicionais posteriores à inspeção das tabelas M04 e M05."""
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata
from fontes import HERE, SEED, read, save
from m04 import MODULES


def breakpoint_model(x,y):
    """Um único degrau crescente. Pelo menos 2 observações por lado."""
    overall=float(np.mean(y))
    best=dict(soma=float(np.sum((y-overall)**2)),limiar='',antes=overall,depois=overall)
    positions=sorted(set(x))
    for lo,hi in zip(positions[:-1],positions[1:]):
        cut=(lo+hi)/2
        mask=x<=cut
        if min(mask.sum(),(~mask).sum())<2:continue
        left,right=float(y[mask].mean()),float(y[~mask].mean())
        if left>=right:continue
        err=float(np.sum((np.where(mask,left,right)-y)**2))
        if err<best['soma']:
            best.update(soma=err,limiar=cut,antes=left,depois=right)
    return best


def challenge(markers):
    """Ajuste só em PDE6B, confronto descritivo em PRPF31 e RP2."""
    out=[]
    for k in (1,.5,5):
        omit=['']+MODULES['metabolismo'].split()+MODULES['cones'].split() if k==1 else ['']
        for gene in omit:
            grouped=defaultdict(lambda:defaultdict(list))
            for r in markers:
                if r['modelo']=='RDH12' or r['gene']==gene:continue
                a,b=float(r['mediana_modelo']),float(r['mediana_referencia'])
                grouped[(r['modelo'],r['contraste'])][r['modulo']].append(np.log2((a+k)/(b+k)))
            x,y=np.array([[np.median(g[key]) for key in ('metabolismo','cones')]
                          for g in grouped.values()]).T
            train=np.array([m=='PDE6B' for m,t in grouped])
            assert train.sum()==5 and (~train).sum()==4
            fit=breakpoint_model(x[train],y[train])
            threshold=fit['limiar']
            prediction=np.where(x<=threshold,fit['antes'],fit['depois']) if threshold!='' else np.full(len(y),fit['antes'])
            base=y[train].mean()
            for j,(m,t) in enumerate(grouped):
                out.append(dict(pseudocontagem_cpm=k,omitido=gene,modelo=m,contraste=t,
                                grupo='ajuste' if train[j] else 'confronto',metabolismo=x[j],cones=y[j],
                                limiar=threshold,previsto=prediction[j],referencia=base,
                                erro_absoluto_degrau=abs(y[j]-prediction[j]),erro_absoluto_media=abs(y[j]-base)))
    return out


def rank_correlation(x,y):
    a=rankdata(x,axis=1)
    b=rankdata(y,axis=1)
    a-=a.mean(axis=1,keepdims=True)
    b-=b.mean(axis=1,keepdims=True)
    with np.errstate(divide='ignore',invalid='ignore'):
        return (a*b).sum(axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))


def inspect_network(nets,cohort):
    groups={c:{r['gene']:r for r in nets if r['corte']==c and r['status']=='incluído'
               and r['gene'] in cohort} for c in ('400','700')}
    common=groups['400'].keys() & groups['700'].keys()
    result=[]
    for c,names in [('400',groups['400']),('400',common),('700',common)]:
        names=sorted(names)
        y=np.array([-float(cohort[g]['erg_baseline_uv']) for g in names])
        boot=np.random.default_rng(SEED+2_000).integers(0,len(y),size=(10_000,len(y)))
        leave=np.array([[j for j in range(len(y)) if j!=i] for i in range(len(y))])
        for axis in ('H01','H03','H06','M04'):
            x=np.array([float(groups[c][g][axis]) for g in names])
            corr=rank_correlation(x[None,:],y[None,:])[0]
            corr_boot=rank_correlation(x[boot],y[boot])
            lo,hi=np.nanpercentile(corr_boot,[2.5,97.5])
            sensitivity=rank_correlation(x[leave],y[leave])
            result.append(dict(corte=c,modulo=axis,n=len(names),rho=corr,
                               minimo_sem_um=sensitivity.min(),maximo_sem_um=sensitivity.max(),
                               bootstrap_validos=int(np.isfinite(corr_boot).sum()),p025=lo,p975=hi))
    return result


def contrasts(results):
    groups=defaultdict(list)
    for r in results:
        if r['grupo']=='confronto':groups[(r['pseudocontagem_cpm'],r['omitido'])].append(r)
    for (k,g),block in groups.items():
        yield dict(pseudocontagem_cpm=k,omitido=g,limiar=block[0]['limiar'],
                   mae_degrau=np.mean([float(x['erro_absoluto_degrau']) for x in block]),
                   mae_media=np.mean([float(x['erro_absoluto_media']) for x in block]))


if __name__=='__main__':
    responses=challenge(read(HERE/'marcadores.csv'))
    save('degrau.csv',responses)
    save('desempenho.csv',contrasts(responses))
    save('robustez.csv',inspect_network(read(HERE/'distancias.csv'),{r['gene']:r for r in read(HERE/'coorte.csv')}))
