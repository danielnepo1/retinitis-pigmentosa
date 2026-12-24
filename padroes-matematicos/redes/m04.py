"""M04. Contrastes de expressão em organoides, sem inferir metabolismo a partir de RNA."""
import csv
import numpy as np
from scipy.stats import false_discovery_control
from fontes import REP, SEED, source, save

GENES={
    'HK2':'ENSG00000159399','LDHA':'ENSG00000134333','PKM':'ENSG00000067225',
    'SLC6A6':'ENSG00000131389','ARR3':'ENSG00000120500','GNAT2':'ENSG00000134183',
    'CNGB3':'ENSG00000170289','PDE6C':'ENSG00000095464','RHO':'ENSG00000163914',
    'SAG':'ENSG00000130561','PDC':'ENSG00000116703'}
MODULES={'metabolismo':'HK2 PKM LDHA SLC6A6','cones':'ARR3 GNAT2 CNGB3 PDE6C',
         'bastonetes':'RHO SAG PDC'}
STUDIES={'PDE6B':('pde6b.gz','GSE141531'), 'PRPF31':('PRPF31','GSE206529'),
         'RP2':('RP2','GSE148300'), 'RDH12':('GSE283720','GSE283720')}


def extract(name):
    """Cada grupo usa os rótulos do GEO na ordem congelada pela assinatura SHA-256."""
    key,geo=STUDIES[name]
    raw={}
    vst=name=='RDH12'
    with source(key) as stream:
        table=csv.reader(stream,delimiter=',' if vst else '\t',quoting=csv.QUOTE_NONE if name=='PDE6B' else csv.QUOTE_MINIMAL)
        header=next(table)
        if name=='PDE6B':
            fields=[i for i,h in enumerate(header) if h.endswith('_count')]
            assert len(fields)==10
            groups=[(f'D{ca} × D{cb}',[fields.index(header.index(f'P-D{ca}_count'))],
                                         [fields.index(header.index(f'C-D{cb}_count'))])
                    for ca,cb in [(90,90),(123,120),(151,150),(180,180),(230,230)]]
        elif name=='PRPF31':
            assert len(header)==35
            fields=list(range(3,36))  # As linhas trazem uma coluna de numeração a mais.
            groups=[('D100 × isogênico',list(range(9,14)),list(range(14,17))),
                    ('D130 × isogênico',list(range(26,30)),list(range(30,33)))]
        elif name=='RP2':
            fields=list(range(1,9))
            assert len(header)==9
            groups=[('D150 KO × controle',[3,4],[0,1,2]),('D150 R120X × controle',[5,6,7],[0,1,2])]
        else:
            fields=list(range(1,25))
            assert len(header)==25
            groups=[('Dominante × controle',list(range(8,20)),list(range(8))),
                    ('Recessiva × controle',list(range(20,24)),list(range(8)))]
        for row in table:
            ens=row[int(name=='PRPF31')]
            if ens in raw:raise ValueError(ens)
            raw[ens]=[float(row[i]) for i in fields]
    mat=np.array(list(raw.values()))
    idx={g:j for j,g in enumerate(raw)}
    genes={g:idx[ens] for g,ens in GENES.items()}
    if not vst:
        assert np.min(mat)>=0 and np.all(mat==mat.round())
        mat=1e6*mat/mat.sum(axis=0)
    assert np.isfinite(mat).all()
    return geo,mat,genes,groups,vst


def score(values,controls,selected,blocked,rng):
    """Nulo descritivo. Parear cada marcador com 300 genes de expressão de referência próxima."""
    obs=float(np.median(values[selected]))
    choices=[]
    for i in selected:
        distance=np.linalg.norm(controls-controls[i],axis=1)
        distance[blocked]=np.inf
        pool=np.argsort(distance,kind='stable')[:300]
        choices.append(pool)
    picked=np.empty((len(selected),REP),dtype=int)
    for j,pool in enumerate(choices):
        picked[j]=rng.choice(pool,REP)
        if j==0:continue
        bad=(picked[:j]==picked[j]).any(axis=0)
        while bad.any():
            picked[j,bad]=rng.choice(pool,int(bad.sum()))
            bad=(picked[:j]==picked[j]).any(axis=0)
    null=np.median(values[picked],axis=0)
    low,mid,high=np.percentile(null,[2.5,50,97.5])
    p=min(1.,2*(1+min(np.sum(null>=obs),np.sum(null<=obs)))/(REP+1))
    return dict(mediana=obs,nulo_p025=float(low),nulo_p50=float(mid),nulo_p975=float(high),p=float(p),q_bh='')


def calculate():
    summary=[]
    detail=[]
    for name in STUDIES:
        geo,mat,genes,groups,vst=extract(name)
        units='diferença VST' if vst else 'log2 de razão (CPM + 1)'
        base=[]
        for label,a,b in groups:
            control=np.median(mat[:,b],axis=1)
            case=np.median(mat[:,a],axis=1)
            delta=case-control if vst else np.log2((case+1)/(control+1))
            m=control if vst else np.log2(control+1)
            base.append((label,delta,m[:,None]))
            for module,symbols in MODULES.items():
                for symbol in symbols.split():
                    i=genes[symbol]
                    detail.append(dict(geo=geo,modelo=name,contraste=label,modulo=module,gene=symbol,
                        n_modelo=len(a),n_referencia=len(b),escala='VST' if vst else 'CPM',
                        mediana_modelo=case[i],mediana_referencia=control[i],efeito=delta[i]))
        if name in ('PDE6B','PRPF31'):
            # Uma diferença temporal por gene, antes de agregar os marcadores.
            base.append(('Variação final menos inicial',base[-1][1]-base[0][1],
                         np.hstack([base[0][2],base[-1][2]])))
        for label,delta,controls in base:
            for module,symbols in MODULES.items():
                selected=[genes[x] for x in symbols.split()]
                rng=np.random.default_rng(SEED+1000+len(summary))
                result=score(delta,controls,selected,list(genes.values()),rng)
                summary.append(dict(geo=geo,modelo=name,contraste=label,modulo=module,
                        medida=units,marcadores=len(selected),em_queda=int((delta[selected]<0).sum()),
                        **result))
    for row,q in zip(summary,false_discovery_control([r['p'] for r in summary])):
        row['q_bh']=float(q)
    return detail,summary


if __name__=='__main__':
    a,b=calculate()
    save('marcadores.csv',a)
    save('temporal.csv',b)
