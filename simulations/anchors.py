"""Projections in observed units and direction verification in known controls."""
import numpy as np
from scipy.stats import truncnorm, beta
from model import HERE, SEED, ler, salvar

N=100000


def historia():
    rng=np.random.default_rng(SEED+2)
    for r in ler(HERE/'rates.csv'):
        taxa=float(r['loss_annual_pct'])/100
        if r['ic_inf_pct']:
            se=(float(r['ic_sup_pct'])-float(r['ic_inf_pct']))/(2*1.96*100)
            t=truncnorm.rvs(-taxa/se,(1-taxa)/se,loc=taxa,scale=se,size=N,random_state=rng)
        else:
            t=np.array([taxa])
        for year in (1,4,5,10,20):
            # The five-point goal on a normalized scale to 100 is hypothetical.
            reference=100*(1-t)**year
            preservado25=100*(1-t)**(.75*year)-reference
            possivel=reference<=95
            minimum=1-np.log((reference[possivel]+5)/100)/np.log(reference[possivel]/100)
            def intervalo(arr):
                if len(arr)==0:return '','',''
                p,q,u=np.quantile(arr,[.025,.5,.975])
                return (q,p,u) if len(arr)>1 else (q,'','')
            gain,g_inf,g_sup=intervalo(preservado25)
            limit,l_inf,l_sup=intervalo(100*minimum)
            yield dict(pmid=r['pmid'],gene=r['gene'],measure=r['measure'],subset=r['subset'],
                       year=year,n=len(t),reference=np.median(reference),gain25=gain,
                       gain25_p025=g_inf,gain25_p975=g_sup,fraction_meta_viable=possivel.mean(),
                       reduction_min_pct=limit,min_p025=l_inf,min_p975=l_sup)


def validar_contrastes():
    # It reproduces the interpretation of the CIs signal, without converting units between studies.
    data=ler(HERE.parent/'data/primary_outcomes.csv')
    jc=[r for r in data if r['nct']=='NCT03073733']
    estimativas=[('RPE65','NCT00999609','lighting levels',1.6,.72,2.41),
                 ('Valproato','NCT01233609','graus quadrados',-150.43,-290.5,-10.03)]
    for i,r in enumerate(jc,1):
        estimativas.append((f'jCell {i}',r['nct'],'letras',float(r['value']),
                            float(r['ic_inf']),float(r['ic_sup'])))
    for name,nct,unit,v,inf,sup in estimativas:
        sd=(sup-inf)/(2*1.96)
        yield dict(control=name,nct=nct,unit=unit,estimate=v,ic_inf=inf,ic_sup=sup,
                   category='favourable' if inf>0 else ('unfavourable' if sup<0 else 'inconclusive'),
                   normal_p025=v-1.96*sd,normal_p975=v+1.96*sd)
    # Bayesian brute contrast from XIRIUS responders numbers.
    # The official intervals of the other controls are kept separate.
    x=[r for r in ler(HERE.parent/'data/values_by_group.csv')
       if r['nct']=='NCT03116113' and r['number']=='3']
    rng=np.random.default_rng(SEED+3)
    post=[]
    for group in x:
        n=int(group['denominator'].split()[0])
        k=round(float(group['value'])*n/100)
        assert round(k*100/n,1)==float(group['value'])
        post.append(rng.beta(k+.5,n-k+.5,size=N))
    for i in (1,2):
        a,b,c=np.quantile((post[i]-post[0])*100,[.025,.5,.975])
        yield dict(control=f'XIRIUS {i}',nct='NCT03116113',unit='pontos percentuais',
                   estimate=b,ic_inf='',ic_sup='',category='inconclusive' if a<=0<=c else 'rever',
                   normal_p025='',normal_p975='',beta_p025=a,beta_p975=c)


def series():
    # The cuts from the same study are not replicas.
    for hid,pm,outcome,k,n in [
        ('H09',38065067,'Stable graft for two years',2,2),
        ('H09',38065067,'Serious adverse event at follow-up',0,2),
        ('H10',42842903,'Greater sensitivity to light',7,10),
        ('H10',42842903,'Post-hoc functional threshold',6,10),
        ('H10',42842903,'Algum evento adverso ocular',9,10)]:
        # Clopper-Pearson binomial intervals for series, not treatment effects.
        lo=beta.ppf(.025,k,n-k+1) if k else 0.
        hi=beta.ppf(.975,k+1,n-k) if k<n else 1.
        yield dict(id=hid,pmid=pm,outcome=outcome,k=k,n=n,proportion=k/n,ic_inf=lo,ic_sup=hi)


if __name__=='__main__':
    salvar('projections.csv',list(historia()))
    ctrl=[{'beta_p025':'','beta_p975':'',**r} for r in validar_contrastes()]
    salvar('controls.csv',ctrl)
    salvar('series.csv',list(series()))
