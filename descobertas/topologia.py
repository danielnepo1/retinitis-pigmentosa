"""Pergunta gerada após ver as janelas de RHO e PRPH2. Uso apenas descritivo."""
from cruzar import BASE,D,read,write
import hashlib,json
from collections import Counter

def build():
    source=BASE/'atlas-mutacional'
    meta={r['gene']:r for r in read(source/'uniprot.csv')}
    pairs=read(BASE/'padroes-matematicos/dna/pares.csv')
    regions=[]
    result=[]
    for x in read(source/'gnomad.csv'):
        g=x['gene']
        if x['uniprot_identico']!='1' or not int(x['pares_principal']):continue
        raw=(BASE.parent/'fase3cache'/'uni'/(g+'.json')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==meta[g]['sha256']
        domains={}
        for f in json.loads(raw)['features']:
            if f['type']!='Topological domain': continue
            a,b=[f['location'][k]['value'] for k in ('start','end')]
            domain=f['description']
            assert domain in ('Extracellular','Lumenal','Cytoplasmic')
            if domain=='Cytoplasmic':continue
            regions.append(dict(gene=g,uniprot=meta[g]['uniprot'],regiao=domain,inicio=a,fim=b))
            for p in range(a,b+1):domains[p]=domain
        if not domains:continue
        sample=[r for r in pairs if r['gene']==g and r['painel']=='principal']
        def inside(r,side):
            return int(r[side+'_pos']) in domains
        label='origem' if g in ('RHO','PRPH2') else 'outros'
        contrast=Counter((inside(r,'rp'),inside(r,'ref')) for r in sample)
        result.append(dict(gene=g,grupo=label,pares=len(sample),
            rp=sum(inside(r,'rp') for r in sample),ref=sum(inside(r,'ref') for r in sample),
            somente_rp=contrast[(True,False)],somente_ref=contrast[(False,True)]))
    write(D/'segmentos.csv',regions)
    write(D/'topologia.csv',result)

if __name__=='__main__':build()
