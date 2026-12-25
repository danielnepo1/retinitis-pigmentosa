"""Annotations of domains and transmembrane segments of UniProt."""
import json,urllib.request,time,hashlib
from sources import C, BASE, D, read, write, genes

def main():
    (C/'uni').mkdir(exist_ok=True)
    out=[]
    for row in read(BASE/'data/atlas.csv'):
        g,u=row['symbol'],row['uniprot']
        if g not in genes() or not u:continue
        url=f'https://rest.uniprot.org/uniprotkb/{u}.json'
        path=C/'uni'/(g+'.json')
        if not path.exists():
            try:
                with urllib.request.urlopen(url,timeout=30) as r:b=r.read()
                json.loads(b)
                path.write_bytes(b)
            except Exception as e:
                print(g,e,flush=True)
                continue
            time.sleep(.28)
        raw=path.read_bytes()
        doc=json.loads(raw)
        assert doc['primaryAccession']==u
        out.append(dict(gene=g,uniprot=u,url=url,version=doc['entryAudit']['entryVersion'],sha256=hashlib.sha256(raw).hexdigest()))
    write(D/'uniprot.csv',out)
    print('UniProt',len(out))
if __name__=='__main__':main()
