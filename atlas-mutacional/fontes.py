"""Dados públicos de referência. Downloads e cache fora do Git."""
import csv, gzip, hashlib, urllib.request
from pathlib import Path

D=Path(__file__).resolve().parent
BASE=D.parent
C=BASE.parent/'fase3cache'
MANE='MANE.GRCh38.v1.5.'
NCBI='https://ftp.ncbi.nlm.nih.gov/'
V='variant_summary.txt.gz'
S='submission_summary.txt.gz'

def read(path,sep=','):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=sep))

def write(path,rows):
    rows=list(rows)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def genes():
    return {r['gene']:r for r in read(BASE/'mecanismos/genes.csv') if r['relacao'].startswith('Disease-causing')}

def files():
    for file in [V,S]+[MANE+x for x in ['summary.txt.gz','refseq_rna.fna.gz','refseq_genomic.gff.gz']]:
        url=NCBI+('refseq/MANE/MANE_human/current/' if file.startswith(MANE) else 'pub/clinvar/tab_delimited/')+file
        dest=C/file
        if not dest.exists():
            print('Baixando',file,flush=True)
            urllib.request.urlretrieve(url,dest)
        with dest.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        yield dict(arquivo=file,url=url,bytes=dest.stat().st_size,sha256=digest)

def subset():
    names={k.encode() for k in genes()}
    ids=set()
    with gzip.open(C/V) as src,(C/'var.tsv').open('wb') as out:
        out.write(next(src))
        for line in src:
            gene=line.split(b'\t',5)[4]
            if gene in names or (b';' in gene and names.intersection(gene.split(b';'))):
                fields=line.split(b'\t')
                if fields[16]==b'GRCh38':
                    ids.add(fields[30])
                    out.write(line)
    print(len(ids),'IDs',flush=True)
    with gzip.open(C/S) as src,(C/'scv.tsv').open('wb') as out:
        for line in src:
            if line.startswith(b'#VariationID\t') or line.split(b'\t',1)[0] in ids:out.write(line)

if __name__=='__main__':
    C.mkdir(exist_ok=True)
    actual=list(files())
    path=D/'fontes.csv'
    if path.exists():
        assert [(x['arquivo'],x['sha256']) for x in read(path)]==[(x['arquivo'],x['sha256']) for x in actual], 'Versão da fonte mudou. Revise antes de reprocessar.'
    else:write(path,actual)
    subset()
