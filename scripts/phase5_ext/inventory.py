"""Add catalogs and states without reclassifying historical entries."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/phase5'
D = BASE/'continuation'
M = ROOT/'manifests/phase5_ext'


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as file:
        rows = list(csv.DictReader(file))
    if not rows or any(None in r or None in r.values() for r in rows):
        raise ValueError(path)
    return rows


def save(name, rows):
    with (D/name).open('w',encoding='utf-8',newline='') as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(name,len(rows))


def join():
    states = []
    for r in read(BASE/'FINAL_STATUS.csv'):
        states.append(dict(id=r['id'],proposition=r['proposition'],phase4=r['status_phase4'],
            edition_initial=r['status_phase5'],status=r['status_phase5'],
            scope_or_input_minimum=r['scope_or_input_minimum'],source='../'+r['source']))
    for r in read(D/'STUDIES.csv'):
        states.append(dict(**r,phase4='',edition_initial=''))
    save('FINAL_STATUS.csv',states)
    print(Counter(r['status'] for r in states))
    paths = [dict(r,source='../'+r['source']) for r in read(BASE/'MECHANISMS.csv')]
    save('MECHANISMS.csv',paths + read(D/'ROUTES.csv'))
    sources = read(BASE/'SOURCES.csv')
    sources.extend(read(M/'energy_sources.csv') + read(M/'rho_clinical_sources.csv'))
    for r in read(M/'lysosome_sources.csv'):
        sources.append(dict(axis='5D',id=r['identifier'],author=r['version'].split(',')[0],
          version=r['version'],access=r['access_utc'],license=r['use_and_license'],file=r['artifact'],
          sha256=r['sha256'],transformation='Audit of RPE and comparators',finding=r['scope'],url=r['url']))
    for r in read(M/'rna_sources.csv'):
        sources.append(dict(axis=r['axis'],id=r['study'],author=r['author'],version=r['study']+' / PMID '+r['pmid'],
          access=r['access_utc'],license=r['license'],file=r['file'],sha256=r['sha256'],
          transformation=r['use'],finding='See RNA.md, '+r['study'],url=r['url']))
    for kind in ('pubmed','trials'):
        for r in read(M/(kind+'.csv')):
            is_pub = kind=='pubmed'
            sources.append(dict(axis='5A',id='PMID'+r['pmid'] if is_pub else r['nct'],
             author='PubMed' if is_pub else 'ClinicalTrials.gov',version=r['doi'] if is_pub else r['update'],
             access='2026-12-24 UTC',license='Public metadata. Text rights not presumed',
             file='',sha256='',transformation='Official connector, extract in manifests/phase5_ext/'+kind+'.csv',
             finding=r['title'] if is_pub else r['primary'],url=r['url']))
    save('SOURCES.csv',sources)


if __name__ == '__main__':
    join()
