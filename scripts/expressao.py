"""Resume UMI por doador em atlas de retina humana e compara as duas coortes."""
from collections import defaultdict
import h5py
import numpy as np
from scipy.sparse import csr_matrix
from scipy.stats import spearmanr
from ampliar import BASE, CACHE, rows, save
from matrizes import MATRIZES

OUT=BASE/'expressao-genica'
CLASSES={
    'retinal cone cell':'Cones', 'retinal rod cell':'Bastonetes',
    'retinal ganglion cell':'Ganglionares', 'retina horizontal cell':'Horizontais',
    'retinal bipolar neuron':'Bipolares','ON-bipolar cell':'Bipolares','OFF-bipolar cell':'Bipolares',
    'amacrine cell':'Amácrinas','GABAergic amacrine cell':'Amácrinas','glycinergic amacrine cell':'Amácrinas',
    'microglial cell':'Micróglia','macroglial cell':'Macroglia',
    'endothelial cell':'Endotélio','retinal blood vessel endothelial cell':'Endotélio',
    'astrocyte':'Astrócitos','Mueller cell':'Glia de Müller'
}


def labels(obj):
    if isinstance(obj,h5py.Dataset):
        return obj.asstr()[:]
    codes=obj['codes'][:]
    assert np.all(codes>=0)
    return obj['categories'].asstr()[:][codes]


def count_matrix(h):
    part=h['raw'] if 'raw' in h else h
    x=part['X']
    assert x.attrs['encoding-type']=='csr_matrix'
    data=x['data'][:]
    if not (np.isfinite(data).all() and (data>=0).all() and (data==np.floor(data)).all()):
        raise ValueError('Contagens brutas esperadas')
    mat=csr_matrix((data,x['indices'][:],x['indptr'][:]),shape=x.attrs['shape'])
    ensembl=part['var'][part['var'].attrs['_index']].asstr()[:]
    return mat,{key:i for i,key in enumerate(ensembl)}


def aggregate(meta,targets):
    path=CACHE/meta['arquivo']
    with h5py.File(path,'r') as h:
        obs=h['obs']
        assert set(labels(obs['disease']))=={'normal'} and obs['is_primary_data'][:].all()
        donor=labels(obs['donor_id'])
        cohort=meta['geo']
        group=np.array([CLASSES[c] for c in labels(obs['cell_type'])])
        region=labels(obs['tissue'])
        mat,features=count_matrix(h)
        assert mat.shape[0]==int(meta['celulas'])
        cols={symbol:features[ens] for symbol,ens in targets.items() if ens in features}
        lib=np.asarray(mat.sum(axis=1,dtype=np.float64)).ravel()
        counts=mat[:,list(cols.values())].toarray()
    for label,mask in [('Conjunto',np.ones(len(group),bool)),('Periferia',region=='peripheral region of retina')]:
        for cell in sorted(set(group)):
            idx=(group==cell)&mask
            samples=[]
            for d in sorted(set(donor[idx])):
                sel=idx&(donor==d)
                if sel.sum()>=20 and lib[sel].sum()>0:
                    samples.append((sel.sum(),1e6*counts[sel].sum(axis=0,dtype=np.float64)/lib[sel].sum(),
                                    100*(counts[sel]>0).mean(axis=0)))
            n=len(samples)
            yield 'grupo',dict(geo=cohort,regiao=label,celula=cell,celulas_brutas=int(idx.sum()),
                               incluidas=sum(x[0] for x in samples),doadores=n,genes_mapeados=len(cols))
            if n<2:continue
            cpm=np.stack([x[1] for x in samples])
            fraction=np.stack([x[2] for x in samples])
            q25,med,q75=np.percentile(cpm,[25,50,75],axis=0)
            frac=np.median(fraction,axis=0)
            for j,gene in enumerate(cols):
                yield 'expr',dict(geo=cohort,regiao=label,celula=cell,gene=gene,
                                  doadores=n,doadores_com_sinal=int((cpm[:,j]>0).sum()),
                                  mediana_cpm=round(med[j],4),p25=round(q25[j],4),p75=round(q75[j],4),
                                  mediana_pct_detectado=round(frac[j],4))


def replicar(summary):
    data=defaultdict(dict)
    for row in summary:
        data[(row['regiao'],row['celula'],row['geo'])][row['gene']]=float(row['mediana_cpm'])
    for loc,cell in sorted({(r,c) for r,c,g in data}):
        a=data[(loc,cell,'GSE137537')]
        b=data[(loc,cell,'GSE148077')]
        genes=sorted(a.keys()&b.keys())
        if len(genes)<10:continue
        detected=[g for g in genes if a[g]>0 or b[g]>0]
        def corr(xs):
            return round(float(spearmanr([a[g] for g in xs],[b[g] for g in xs]).statistic),4)
        yield dict(regiao=loc,celula=cell,genes_comuns=len(genes),rho_spearman=corr(genes),
                   detectados_em_algum=len(detected),rho_sem_zeros_duplos=corr(detected))


def main():
    genes={r['gene']:r['ensembl'] for r in rows(BASE/'mecanismos/genes.csv')}
    samples=[]
    values=[]
    for meta in rows(MATRIZES):
        for kind,row in aggregate(meta,genes):
            (values if kind=='expr' else samples).append(row)
    save(OUT/'grupos.csv',samples)
    save(OUT/'expressao.csv',values)
    save(OUT/'concordancia.csv',replicar(values))
    print(len(values),'combinações de gene, região, estudo e classe')


if __name__=='__main__':
    main()
