"""Reexecuta os testes pareados apenas com as tabelas publicadas."""
from pathlib import Path
import csv,os,math
from collections import Counter
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.stats import false_discovery_control
D=Path(__file__).resolve().parent
A=D.parents[1]/'atlas-mutacional'
B=100000
METRICS='dominio pausa codon grantham carga hidro cisteina juncao terceira'.split()
def read(f):
    with f.open(encoding='utf8') as src:return list(csv.DictReader(src))
def write(f,rows):
    with f.open('w',encoding='utf8',newline='') as dest:
        wr=csv.DictWriter(dest,fieldnames=rows[0],lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
def chance(x,obs):
    return (int((abs(x)>=abs(obs)-1e-10).sum())+1)/(len(x)+1)

def adjust(t):
    valid=[r for r in t if r['p']!='']
    q=false_discovery_control([r['p'] for r in valid])
    for r,v in zip(valid,q):r['q']=round(float(v),8)
def contrast(rows,panel,group,rng):
    def mat(prefix):
        return np.array([[float(r[prefix+'_'+k] or 'nan') for k in METRICS] for r in rows])
    x,y=mat('rp'),mat('ref')
    good=np.isfinite(x+y)
    n=good.sum(axis=0)
    delta=np.where(good,x-y,0)
    obs=delta.sum(axis=0)
    null=np.zeros((B,len(n)))
    for i in range(0,B,2500):
        null[i:i+2500]=(2.*rng.integers(0,2,size=(2500,len(rows)),dtype=np.int8)-1)@delta
    # Bootstrap por gene com reamostragem de blocos inteiros.
    ix=np.unique([r['gene'] for r in rows],return_inverse=True)[1]
    blocks=np.eye(ix.max()+1)[ix].T
    w=rng.multinomial(len(blocks),np.full(len(blocks),1/len(blocks)),size=10000)
    den=w@(blocks@good)
    boot=np.divide(w@(blocks@delta),den,out=np.full(den.shape,np.nan),where=den>0)
    for j,k in enumerate(METRICS):
        N=int(n[j])
        sel=good[:,j]
        ng=len(set(ix[sel]))
        r=dict(painel=panel,grupo=group,metrica=k,pares=N,genes=ng,media_rp='',media_ref='',delta='',ic025='',ic975='',p='',q='')
        if N:
            r.update(media_rp=round(float(x[sel,j].mean()),6),media_ref=round(float(y[sel,j].mean()),6),
                     delta=round(float(obs[j]/N),6))
        if N>=20:
            r['p']=round(chance(null[:,j],obs[j]),9)
            if ng>=5:r['ic025'],r['ic975']=np.nanpercentile(boot[:,j],[2.5,97.5]).round(6)
        yield r

def windows(pos,L):
    bounds=[(i/n,(i+2)/n) for n in (40,20,10) for i in range(n-1)]
    frac=(pos-.5)/L
    return np.stack([(frac>=a)&(frac<b) for a,b in bounds],axis=-1).astype(float),bounds

def spatial(g,rs,rng):
    a,b=[np.array([int(r[tag+'_pos']) for r in rs]) for tag in ('rp','ref')]
    L=int(rs[0]['tamanho'])
    n=len(rs)
    wa,bounds=windows(a,L)
    wb,_=windows(b,L)
    diff=wa-wb
    periods=np.arange(2,41)
    def phase(pos):return np.exp(2j*np.pi*pos[:,None]/periods)
    fa,fb=phase(a),phase(b)
    def gap(p):return np.log1p(np.diff(np.sort(p),axis=-1)).mean(axis=-1)
    def stats(z):
        # Para a potência espectral, |a|²−|b|² = Re[(a−b) * conj(a+b)].
        return np.max(abs(z),axis=-1)
    fourier=((fa-fb)*(fa+fb).sum(0).conj()).real/n
    obs=[stats(diff.sum(0))/n,gap(a)-gap(b),stats(fourier.sum(0))]
    null=[]
    for _ in range(B//2500):
        mask=rng.integers(0,2,size=(2500,n),dtype=np.int8)
        s=1.-2.*mask
        null.append(np.stack([stats(s@diff)/n,gap(np.where(mask,b,a))-gap(np.where(mask,a,b)),stats(s@fourier)],axis=1))
    baseline=np.vstack(null)
    win=bounds[np.argmax(abs(diff.sum(0)))]
    peak=periods[np.argmax(abs(fourier.sum(0)))]
    for j,(name,detail) in enumerate(zip(['janela','lacunas','espectro'],[f'{100*win[0]:g}–{100*win[1]:g}%','',str(peak)])):
        yield dict(gene=g,pares=n,teste=name,estatistica=round(float(obs[j]),6),extremo=detail,p=round(chance(baseline[:,j],obs[j]),9),q='')

def main():
    rows=read(D/'pares.csv')
    rng=np.random.default_rng(20261224)
    main=[]
    check=[]
    for panel in ['principal','3','5','7','aa','benignas']:
        sub=[r for r in rows if r['painel']==panel]
        for group in ['todos','descoberta','reserva']:
            chunk=[r for r in sub if group=='todos' or r['grupo']==group]
            if not chunk:continue
            target=main if panel=='principal' else check
            target.extend(contrast(chunk,panel,group,rng))
    pos=[]
    for g,n in sorted(Counter(r['gene'] for r in rows if r['painel']=='principal').items()):
        if n>=10:
            rs=[r for r in rows if r['painel']=='principal' and r['gene']==g]
            pos.extend(spatial(g,rs,rng))
    adjust(main+pos)
    adjust(check)
    write(D/'testes.csv',main)
    write(D/'espaco.csv',pos)
    write(D/'sensibilidade.csv',check)
    write(D.parent/'rna'/'traducao.csv',[r for r in main+check if r['metrica'] in ('pausa','codon','juncao','terceira')])
    for r in main+pos:
        if r['q']!='' and r['q']<.05:print(r,flush=True)
if __name__=='__main__':main()
