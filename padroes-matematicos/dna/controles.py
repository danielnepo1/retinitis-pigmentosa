"""Modelos de referência, distribuição por gene e teste de fase exploratório."""
import sys
from testar import np,read,write,D,A,Counter,B,false_discovery_control,chance
from collections import defaultdict
from math import log2
sys.path.insert(0,str(A))
from atlas import transcripts,CODONS
from espectro import rho
rng=np.random.default_rng(740018)

def entropy(count):
    return round(-sum((n/count.total())*log2(n/count.total()) for n in count.values()),6) if count else ''

def stats(ms):
    rows=read(A/'rp.csv')
    out=[]
    motifs=[]
    summary=[]
    for g,m in ms.items():
        changes=Counter()
        ctx=Counter()
        types=Counter()
        effects=Counter()
        for r in rows:
            if r['gene']!=g:continue
            types[r['tipo']]+=1
            if r['tipo']!='single nucleotide variant':continue
            if len(r['ref'])==len(r['alt'])==1:changes[r['ref']+r['alt']]+=1
            effects[r['efeito'] or 'sem_CDS']+=1
            if r['cds']:
                j=int(r['cds'])-1
                if 0<j<len(m['seq'])-1 and m['sites'][j-1][1]==m['sites'][j+1][1]:
                    ctx[m['seq'][j-1:j+2]]+=1
        for key,value in ctx.most_common():motifs.append(dict(gene=g,contexto=key,n=value))
        ti=sum(changes[k] for k in ('GA','AG','CT','TC'))
        out.append(dict(gene=g,rp=types.total(),transicoes=ti,transversoes=changes.total()-ti,
                   entropia_trocas=entropy(changes),entropia_contexto=entropy(ctx),
                   **{a+b:changes[a+b] for a in 'ACGT' for b in 'ACGT' if a!=b}))
        summary.append(dict(gene=g,**{k:effects[k] for k in ['missense','sinonima','stop_gain','stop_loss','inicio','sem_CDS']},
                    **{k:types[k] for k in ['Deletion','Duplication','Microsatellite','Indel','Insertion','Inversion','copy number loss']}))
    write(D/'substituicoes.csv',out)
    write(D/'contextos.csv',motifs)
    write(D/'classes.csv',summary)

def secondary(ms):
    # Com reposição. Para trocas possíveis cada alternativa missense tem peso igual.
    by=defaultdict(list)
    for r in read(D/'pares.csv'):
        if r['painel']=='principal':by[r['gene']].append(int(r['rp_pos']))
    table=[]
    def gaps(pos):return np.log1p(np.diff(np.sort(pos),axis=-1)).mean(axis=-1)
    for g,cases in sorted(by.items()):
        if len(cases)<10:continue
        m=ms[g]
        n=len(cases)
        spectrum=[]
        for i,a in enumerate(m['aa']):
            if i==0:continue
            cod=m['seq'][3*i:3*i+3]
            for k in range(3):
                for base in 'ACGT':
                    if CODONS[cod[:k]+base+cod[k+1:]] not in [a,'*']:spectrum.append(i+1)
        obs=gaps(cases)
        for label,pool in [('uniforme',np.arange(1,len(m['aa'])+1)),('missense_possivel',np.array(spectrum))]:
            null=np.concatenate([gaps(rng.choice(pool,(2000,n))) for _ in range(B//2000)])
            table.append(dict(gene=g,referencia=label,alelos=n,distintos=len(set(cases)),
                repetidos=n-len(set(cases)),observado=round(obs,6),media_nula=round(null.mean(),6),
                p_menor=round((1+(null<=obs).sum())/(1+B),9)))
    for r,q in zip(table,false_discovery_control([x['p_menor'] for x in table])):r['q']=round(q,8)
    write(D/'nulos.csv',table)

def check_phase():
    # Restringir a previsão aos resíduos fora tanto dos casos quanto dos controles.
    rho.read_input()
    rows=[r for r in read(D/'pares.csv') if r['gene']=='RHO' and r['painel']=='principal']
    cases,ctrl=[np.array([int(r[tag+'_pos']) for r in rows]) for tag in ('rp','ref')]
    pool=defaultdict(list)
    for r in read(rho.CACHE/'supplementary-table-1.csv'):
        if r['consequence']=='missense':pool[int(r['protein'][1:-1])].append(float(r['composite_score']))
    positions=np.array(sorted(set(pool)-set(cases)-set(ctrl)))
    loss=np.array([1.-np.mean(pool[p]) for p in positions])
    segments=rho.REGIONS[positions-1]
    groups=[np.where(segments==v)[0] for v in np.unique(segments)]
    out=[]
    for length in (40,55):
        angle=lambda p:2*np.pi*p/length
        phase=np.angle(np.exp(1j*angle(cases)).sum()-np.exp(1j*angle(ctrl)).sum())
        target=np.cos(angle(positions)-phase)
        y=loss.copy()
        for ix in groups:
            y[ix]-=y[ix].mean()
            target[ix]-=target[ix].mean()
        target/=np.linalg.norm(target)
        y/=np.linalg.norm(y)
        obs=y@target
        null=[]
        for _ in range(B//2000):
            z=np.zeros((2000,len(y)))
            for ix in groups:
                indices=(np.arange(len(ix))[None,:]+rng.integers(0,len(ix),(2000,1)))%len(ix)
                z[:,ix]=y[ix][indices]
            null.extend(z@target)
        out.append(dict(periodo=length,n=len(y),r=round(obs,6),p=round(chance(np.array(null),obs),9)))
    for r,q in zip(out,false_discovery_control([x['p'] for x in out])):r['q']=round(q,8)
    write(D/'rho_fase.csv',out)

if __name__=='__main__':
    ms=transcripts()
    stats(ms)
    secondary(ms)
    check_phase()
