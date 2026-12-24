"""Dados de entrada públicos. Cache fora do repositório, apenas resumos agregados no Git."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import csv, gzip, shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CACHE=ROOT.parent/'redescache'
REP=100_000
SEED=20261224


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def save(name,data):
    entries=list(data)
    with (HERE/name).open('w', encoding='utf-8-sig', newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(entries)


def source(name):
    if name in ('protein.info','protein.physical.links'):
        stem=name+'.v12.0'
        url=f'https://stringdb-downloads.org/download/{stem}/9606.{stem}.txt.gz'
        h={'protein.info':'144de4b0d98c6a7dfde6ddc2591cf88657f27b989eadff4f501450c3ed1f0f1c',
           'protein.physical.links':'1ca87209a93cf7685e9c2997fbcfbfc69fedc6a803ccc1df917318a651df0823'}[name]
    elif name=='pde6b.gz':
        url='https://ftp.ncbi.nlm.nih.gov/geo/series/GSE141nnn/GSE141531/suppl/GSE141531_PDE6B_retinal_organoid_ref_trans_full_table.txt.gz'
        h='13c88ca28f84a70cde27a390813ae8ddb5b2758e72c4fcf33b01692e2dac0531'
    else:
        tables=read(ROOT/'expressao-genica/geo.csv')+read(ROOT/'expressao-genica/rdh12_fontes.csv')
        item=next(x for x in tables if x.get('matriz',x['geo'])==name)
        url,h=item['url'],item['sha256']
        name=url.split('/')[-1]
    CACHE.mkdir(exist_ok=True)
    target=CACHE/name
    cached=ROOT.parent/'fase2cache'/'geo'/name
    if not target.exists() and cached.exists():
        target=cached
    if not target.exists():
        tmp=target.with_suffix('.tmp')
        with urlopen(url,timeout=120) as src,tmp.open('wb') as dst:
            shutil.copyfileobj(src,dst)
        tmp.replace(target)
    if sha256(target.read_bytes()).hexdigest()!=h:
        raise ValueError(f'Conteúdo de {url} diferente da versão congelada')
    return gzip.open(target,'rt',encoding='utf-8')
