"""Question generated after seeing the RHO and PRPH2 windows."""
from cross_reference import BASE,D,read,write
import hashlib,json
from collections import Counter

def build():
    source=BASE/'mutation-atlas'
    meta={r['gene']:r for r in read(source/'uniprot.csv')}
    pairs=read(BASE/'mathematical-patterns/dna/pairs.csv')
    regions=[]
    result=[]
    for x in read(source/'gnomad.csv'):
        g=x['gene']
        if x['uniprot_identical']!='1' or not int(x['pairs_primary']):continue
        raw=(BASE.parent/'fase3cache'/'uni'/(g+'.json')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==meta[g]['sha256']
        domains={}
        for f in json.loads(raw)['features']:
            if f['type']!='Topological domain': continue
            a,b=[f['location'][k]['value'] for k in ('start','end')]
            domain=f['description']
            assert domain in ('Extracellular','Lumenal','Cytoplasmic')
            if domain=='Cytoplasmic':continue
            regions.append(dict(gene=g,uniprot=meta[g]['uniprot'],region=domain,start=a,end=b))
            for p in range(a,b+1):domains[p]=domain
        if not domains:continue
        sample=[r for r in pairs if r['gene']==g and r['dashboard']=='primary']
        def inside(r,side):
            return int(r[side+'_pos']) in domains
        label='origin' if g in ('RHO','PRPH2') else 'outros'
        contrast=Counter((inside(r,'rp'),inside(r,'ref')) for r in sample)
        result.append(dict(gene=g,group=label,pairs=len(sample),
            rp=sum(inside(r,'rp') for r in sample),ref=sum(inside(r,'ref') for r in sample),
            only_rp=contrast[(True,False)],only_ref=contrast[(False,True)]))
    write(D/'segments.csv',regions)
    write(D/'topology.csv',result)

if __name__=='__main__':build()
