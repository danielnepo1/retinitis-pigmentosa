"""Contrastes descritivos de expressão em matrizes de modelos humanos do GEO."""
import csv
import gzip
from hashlib import sha256
import io
from itertools import chain
from statistics import median
from math import log2
from ampliar import BASE, CACHE, rows, save
from fontes_fase2 import download

OUT=BASE/'expressao-genica'
META=OUT/'geo.csv'


def contrasts(labels):
    # Cada linha define duas seleções de colunas. Réplicas não são pessoas.
    for name,exposed,reference in labels:
        yield name,list(exposed),list(reference)


def compare(meta, genes, checks):
    data=download('geo/'+meta['arquivo'],meta['url'])
    assert sha256(data).hexdigest()==meta['sha256']
    t=csv.reader(io.StringIO(gzip.decompress(data).decode()),delimiter=meta['separador'].replace('tab','\t'))
    header=next(t)
    short=meta['matriz']
    if short=='RP2':
        labels=header[1:]
        assert [c.split('.')[0] for c in labels]==['Control']*3+['RP2-KO']*2+['RP2-R120X']*3
        groups=[('KO vs controle · D150',range(3,5),range(3)),('R120X vs controle · D150',range(5,8),range(3))]
    elif short=='PRPF31':
        # O cabeçalho do arquivo omite a coluna de numeração das linhas.
        labels=header[2:]
        assert len(labels)==33 and all(('D100' if i<17 else 'D130') in x for i,x in enumerate(labels))
        groups=[]
        for day,k,stop in [(100,0,14),(130,17,30)]:
            cases=range(k+9,stop)
            for label,ref in [('isogênico',range(stop,stop+3)),('assintomático',range(k+6,k+9)),('controle',range(k,k+6))]:
                groups.append((f'Cys247X vs {label} · D{day}',cases,ref))
    elif short=='PRPF31-EPR':
        labels=header[2:]
        assert [c.split('-')[0] for c in labels]==['Control']*3+['Cys247X.AS']*3+['Cys247X']*3
        groups=[('Cys247X vs controle',range(6,9),range(3)),('Cys247X vs assintomático',range(6,9),range(3,6))]
    else:
        assert short=='CEP290'
        labels=header[1:]
        groups=[('HAL vs veículo · mesma linhagem', [i for i,c in enumerate(labels) if '.HAL.' in c],
                 [i for i,c in enumerate(labels) if i>=5 and '.DMSO.' in c])]
        assert len(labels)==15 and len(groups[0][1])==len(groups[0][2])==5
    sums=[0.]*len(labels)
    values={}
    for row in t:
        ens=row[int(short=='PRPF31')]
        v=list(map(float,row[-len(labels):]))
        assert ens.startswith('ENSG') and min(v)>=0 and len(v)==len(labels)
        sums=[x+y for x,y in zip(sums,v)]
        if ens in genes:
            assert genes[ens] not in values
            values[genes[ens]]=v
    data_cpm={gene:(v if short=='CEP290' else [x*1e6/s for x,s in zip(v,sums)])
              for gene,v in values.items()}
    for gene,cpms in sorted(data_cpm.items()):
        for name,a,b in contrasts(groups):
            left,right=([cpms[i] for i in group] for group in (a,b))
            x,y=median(left),median(right)
            drop=chain((median(left[:i]+left[i+1:])-y for i in range(len(a))),
                       (x-median(right[:i]+right[i+1:]) for i in range(len(b))))
            if gene=='CLRN1' and short in ('RP2','PRPF31'):
                for marker in ('GLUL','RLBP1'):
                    ratios=[log2((c+1)/(m+1)) for c,m in zip(cpms,data_cpm[marker])]
                    u,w=([ratios[i] for i in grp] for grp in (a,b))
                    checks.append(dict(matriz=short,contraste=name,marcador=marker,
                                       log2_bruto=round(log2((x+1)/(y+1)),5),
                                       delta_log2_relativo=round(median(u)-median(w),5)))
            yield dict(geo=meta['geo'],matriz=short,contraste=name,gene=gene,n_a=len(a),n_b=len(b),
                       mediana_a=round(x,5),mediana_b=round(y,5),log2_razao=round(log2((x+1)/(y+1)),5),
                       ambas_ge_1=int(min(x,y)>=1),sinal_estavel=int(all(d*(x-y)>0 for d in drop)))


if __name__=='__main__':
    (CACHE/'geo').mkdir(exist_ok=True)
    mapping={x['ensembl']:x['gene'] for x in rows(BASE/'mecanismos/genes.csv') if x['ensembl']}
    checks=[]
    save(OUT/'modelos.csv',(x for m in rows(META) for x in compare(m,mapping,checks)))
    save(OUT/'sensibilidade_clrn1.csv',checks)
