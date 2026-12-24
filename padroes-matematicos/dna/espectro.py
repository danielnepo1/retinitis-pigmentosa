"""Testes de estresse motivados pelo pico na borda da faixa. Exploratórios."""
import sys
from testar import D,A,write,read,np,B,chance
from collections import defaultdict
sys.path.insert(0,str(D.parent/'proteinas'))
import rho

rng=np.random.default_rng(8082026)
periods=np.arange(2,81)
def waves(p):return np.exp(2j*np.pi*p[:,None]/periods)

def scan(tag,n,obs,null):
    for maximum in (40,80):
        bins=periods<=maximum
        peak=periods[np.argmax(obs[bins])]
        yield dict(amostra=tag,n=n,limite=maximum,pico=peak,
           valor_pico=round(float(obs[bins].max()),6),p_maximo=round(chance(null[:,bins].max(1),obs[bins].max()),9),
           p_40_dirigido=round(chance(null[:,38],obs[38]),9))

def positions(a,b,collapse):
    if not collapse:
        fa,fb=waves(a),waves(b)
        diff=((fa-fb)*(fa+fb).sum(0).conj()).real/len(a)
        obs=abs(diff.sum(0))
        null=np.vstack([abs((1.-2.*rng.integers(0,2,size=(2000,len(a))))@diff) for _ in range(B//2000)])
        yield from scan('alelos_pareados',len(a),obs,null)
        return
    a,b=np.unique(a),np.unique(b)
    both=np.intersect1d(a,b)
    x=np.concatenate([np.setdiff1d(a,b),np.setdiff1d(b,a)])
    n=len(a)-len(both)
    matrix=waves(x)
    shared=waves(both).sum(0)
    def statistic(z):
        return abs(abs(shared+z@matrix)**2/len(a)-abs(shared+(1.-z)@matrix)**2/len(b))
    obs=statistic((np.arange(len(x))<n).astype(float))
    null=[]
    for _ in range(B//2000):
        rank=rng.random((2000,len(x)))
        cut=np.partition(rank,n,axis=1)[:,n]
        null.append(statistic((rank<cut[:,None]).astype(float)))
    yield from scan('residuos_unicos',len(a),obs,np.vstack(null))

def function():
    rho.read_input()
    table=read(rho.CACHE/'supplementary-table-1.csv')
    bypos=defaultdict(list)
    for r in table:
        if r['consequence']=='missense':
            bypos[int(r['protein'][1:-1])].append(float(r['composite_score']))
    assert len(bypos)==348 and all(len(v)==19 for v in bypos.values())
    y=np.array([np.mean(bypos[k]) for k in range(1,349)])
    matrix=waves(np.arange(1,349))
    groups=[np.where(rho.TYPES==k)[0] for k in sorted(set(rho.TYPES))]
    for ix in groups:y[ix]-=y[ix].mean()
    def statistic(z):return abs(z@matrix)**2/(y@y)
    obs=statistic(y)
    null=[]
    for _ in range(B//1000):
        z=np.empty((1000,348))
        for ix in groups:z[:,ix]=y[ix][np.argsort(rng.random((1000,len(ix))),axis=1)]
        null.append(statistic(z))
    yield from scan('trafego_medio_por_residuo',348,obs,np.vstack(null))

if __name__=='__main__':
    rows=[r for r in read(D/'pares.csv') if r['gene']=='RHO' and r['painel']=='principal']
    a,b=[np.array([int(r[tag+'_pos']) for r in rows]) for tag in ('rp','ref')]
    results=list(positions(a,b,False))+list(positions(a,b,True))+list(function())
    write(D/'rho_espectro.csv',results)
    print('Posições distintas',len(set(a)),len(set(b)))
