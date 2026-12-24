"""Comparação externa em RDH12. Preserva a escala VST de origem."""
from statistics import median
from hashlib import sha256
from pathlib import Path
import csv
import io
import gzip
from ampliar import BASE,CACHE,rows,save
from fontes_fase2 import download

F=BASE/'expressao-genica'


def load(meta):
    data=download('geo/'+Path(meta['url']).name,meta['url'])
    assert sha256(data).hexdigest()==meta['sha256']
    table=csv.reader(io.StringIO(gzip.decompress(data).decode()))
    names=next(table)[1:]
    vals={x[0]:list(map(float,x[1:])) for x in table}
    return names,vals


def main():
    (CACHE/'geo').mkdir(exist_ok=True)
    (a,m),(b,n)=map(load,rows(F/'rdh12_fontes.csv'))
    assert a==b[:20] and len(b)==24 and len(a)==20
    assert [x[:2] for x in b]==['WT']*8+['AD']*12+['AR']*4
    common=m.keys()&n.keys()
    assert common and all(m[ens]==n[ens][:20] for ens in common)
    print(len(common),'linhas conferidas nos dois arquivos')
    result=[]
    for row in rows(BASE/'mecanismos/genes.csv'):
        ens=row['ensembl']
        if ens not in common:continue
        vals=n[ens]
        ref=median(vals[:8])
        record=dict(gene=row['gene'],wt=round(ref,5))
        for label,i,j in [('ad',8,20),('a1',8,14),('a2',14,20),('ar',20,24)]:
            record['delta_'+label]=round(median(vals[i:j])-ref,5)
        result.append(record)
    save(F/'rdh12.csv',result)


if __name__=='__main__':
    main()
