"""Additional exploratory analyses after inspection of the M04 and M05 tables."""
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata
from sources import HERE, SEED, read, save
from m04 import MODULES


def breakpoint_model(x,y):
    """One rising step with at least two observations on each side."""
    overall=float(np.mean(y))
    best=dict(soma=float(np.sum((y-overall)**2)),threshold='',antes=overall,depois=overall)
    positions=sorted(set(x))
    for lo,hi in zip(positions[:-1],positions[1:]):
        cut=(lo+hi)/2
        mask=x<=cut
        if min(mask.sum(),(~mask).sum())<2:continue
        left,right=float(y[mask].mean()),float(y[~mask].mean())
        if left>=right:continue
        err=float(np.sum((np.where(mask,left,right)-y)**2))
        if err<best['soma']:
            best.update(soma=err,threshold=cut,antes=left,depois=right)
    return best


def challenge(markers):
    """Adjust only in PDE6B, descriptive confrontation in PRPF31 and RP2."""
    out=[]
    for k in (1,.5,5):
        omit=['']+MODULES['metabolism'].split()+MODULES['cones'].split() if k==1 else ['']
        for gene in omit:
            grouped=defaultdict(lambda:defaultdict(list))
            for r in markers:
                if r['model']=='RDH12' or r['gene']==gene:continue
                a,b=float(r['median_model']),float(r['median_reference'])
                grouped[(r['model'],r['contrast'])][r['module']].append(np.log2((a+k)/(b+k)))
            x,y=np.array([[np.median(g[key]) for key in ('metabolism','cones')]
                          for g in grouped.values()]).T
            train=np.array([m=='PDE6B' for m,t in grouped])
            assert train.sum()==5 and (~train).sum()==4
            fit=breakpoint_model(x[train],y[train])
            threshold=fit['threshold']
            prediction=np.where(x<=threshold,fit['antes'],fit['depois']) if threshold!='' else np.full(len(y),fit['antes'])
            base=y[train].mean()
            for j,(m,t) in enumerate(grouped):
                out.append(dict(pseudocount_cpm=k,omitted=gene,model=m,contrast=t,
                                group='fit' if train[j] else 'confronto',metabolism=x[j],cones=y[j],
                                threshold=threshold,predicted=prediction[j],reference=base,
                                error_absolute_step=abs(y[j]-prediction[j]),error_absolute_mean=abs(y[j]-base)))
    return out


def rank_correlation(x,y):
    a=rankdata(x,axis=1)
    b=rankdata(y,axis=1)
    a-=a.mean(axis=1,keepdims=True)
    b-=b.mean(axis=1,keepdims=True)
    with np.errstate(divide='ignore',invalid='ignore'):
        return (a*b).sum(axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))


def inspect_network(nets,cohort):
    groups={c:{r['gene']:r for r in nets if r['cutoff']==c and r['status']=='included'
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
            result.append(dict(cutoff=c,module=axis,n=len(names),rho=corr,
                               minimum_without_um=sensitivity.min(),maximum_without_um=sensitivity.max(),
                               bootstrap_valid=int(np.isfinite(corr_boot).sum()),p025=lo,p975=hi))
    return result


def contrasts(results):
    groups=defaultdict(list)
    for r in results:
        if r['group']=='confronto':groups[(r['pseudocount_cpm'],r['omitted'])].append(r)
    for (k,g),block in groups.items():
        yield dict(pseudocount_cpm=k,omitted=g,threshold=block[0]['threshold'],
                   mae_step=np.mean([float(x['error_absolute_step']) for x in block]),
                   mae_mean=np.mean([float(x['error_absolute_mean']) for x in block]))


if __name__=='__main__':
    responses=challenge(read(HERE/'markers.csv'))
    save('step.csv',responses)
    save('performance.csv',contrasts(responses))
    save('robustness.csv',inspect_network(read(HERE/'distances.csv'),{r['gene']:r for r in read(HERE/'cohort.csv')}))
