"""Baixar apenas fontes numéricas públicas de Lee e Li. Conferir os caches por hash."""
import argparse
import concurrent.futures
import csv
import hashlib
import os
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen
import zlib

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get('GLIA_CACHE', ROOT.parent / 'scratch/fase5/glia'))
OUT = ROOT / 'resultados/fase5/glia'
MANIFEST = ROOT / 'manifests/fase5/glia_entradas.csv'
RDS = 'sc.final2.rds'
RDS_BYTES = 1480039867
RDS_MD5 = 'bd634e5a4efaf4d9b3627face45f93ce'
RDS_URL = 'https://ndownloader.figshare.com/files/49174195'
PILOT = 1024 * 1024
GEO_FILES = [
    ('GSM8815025_GCAM0_gene_TPM.csv.gz', 1330078),
    ('GSM8815026_GAM0_gene_TPM.csv.gz', 1708027),
    ('GSM8815027_GCAM4_rep1_gene_TPM.csv.gz', 1100915),
    ('GSM8815028_GCAM4_rep2_gene_TPM.csv.gz', 1053660),
    ('GSM8815029_GAM4_gene_TPM.csv.gz', 5665540),
    ('GSM8809048_cko_MNUd0.tar.gz', 44445634),
    ('GSM8809049_cko_MNUd4.tar.gz', 76973879),
    ('GSM8809050_wt_MNUd0.tar.gz', 47477181),
    ('GSM8809051_wt_MNUd4.tar.gz', 41292105),
]
SOURCE_DATA = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC11937340.1/41467_2025_58290_MOESM4_ESM.xlsx'


def url_geo(name):
    gsm = name.split('_')[0]
    return f'https://ftp.ncbi.nlm.nih.gov/geo/samples/{gsm[:-3]}nnn/{gsm}/suppl/{name}'


def digest(path, algorithm='sha256'):
    with path.open('rb') as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def checked(name):
    path = CACHE / name
    with MANIFEST.open() as f:
        row = next(r for r in csv.DictReader(f) if r['arquivo'] == name)
    if path.stat().st_size != int(row['bytes']) or digest(path) != row['sha256']:
        raise ValueError(f'Arquivo divergente do manifesto: {name}')
    return path


def fetch(url, size, start=None):
    headers = {}
    if start is not None:
        interval = f'{start}-{start+size-1}'
        headers['Range'] = 'bytes=' + interval
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=120) as resp:
                if start is not None and resp.getheader('Content-Range') != f'bytes {interval}/{RDS_BYTES}':
                    raise ValueError('Resposta sem a faixa de bytes solicitada')
                data = resp.read(size + 1)
                if len(data) != size:
                    raise ValueError(f'Tamanho inesperado em {url}')
                return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def get_geo(entry):
    name, size = entry
    path = CACHE / name
    url = SOURCE_DATA if name == 'lee_source' else url_geo(name)
    if not path.is_file():
        part = path.with_suffix(path.suffix + '.part')
        part.write_bytes(fetch(url, size))
        part.replace(path)
    if path.stat().st_size != size:
        raise ValueError(name)
    if MANIFEST.exists():
        checked(name)
    print('OK', name, size, flush=True)


def get_rds():
    """Obter via HTTP Range, no máximo três blocos em memória e retomada por bloco."""
    path = CACHE / RDS
    if not path.exists():
        part = CACHE / (RDS + '.part')
        pilot = CACHE / 'rpgr.pilot'
        if not pilot.is_file():
            pilot.write_bytes(fetch(RDS_URL, PILOT, 0))
        data = pilot.read_bytes()
        prefix = zlib.decompressobj(31).decompress(data, 4096)
        if len(data) != PILOT or not prefix.startswith(b'X\n') or not re.search(b'assays.+counts', prefix[:180], re.S):
            raise ValueError('Piloto incompatível com Seurat RDS XDR')
        if not part.exists():
            part.write_bytes(data)
        start = part.stat().st_size
        if start < PILOT or start > RDS_BYTES:
            raise ValueError('Parcial fora do intervalo esperado')
        step = 16 * PILOT
        with part.open('ab') as out, concurrent.futures.ThreadPoolExecutor(3) as workers:
            for batch in range(start, RDS_BYTES, 3 * step):
                jobs = [workers.submit(fetch, RDS_URL, min(step, RDS_BYTES - i), i)
                        for i in range(batch, min(batch + 3 * step, RDS_BYTES), step)]
                for job in jobs:
                    out.write(job.result())
                out.flush()
                print('Figshare', out.tell(), '/', RDS_BYTES, flush=True)
        if digest(part, 'md5') != RDS_MD5:
            raise ValueError('RDS diverge do MD5 publicado')
        part.replace(path)
    if MANIFEST.exists():
        checked(RDS)
    elif digest(path, 'md5') != RDS_MD5:
        raise ValueError('RDS diverge do MD5 publicado')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('eixo', choices=['lee', 'rpgr'])
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True, parents=True)
    if args.eixo == 'rpgr':
        get_rds()
    else:
        for pilot in (GEO_FILES[0], GEO_FILES[5]):
            get_geo(pilot)
        with concurrent.futures.ThreadPoolExecutor(2) as ex:
            list(ex.map(get_geo, GEO_FILES + [('lee_source', 730833)]))
