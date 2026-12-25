"""Offline audit of the follow-up study. The published hashes are read-only."""
import csv
import hashlib
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
D = ROOT/'docs/phase5/continuation'
M = ROOT/'manifests/phase5_ext'
OUT = ROOT/'results/phase5_ext'
MANIFEST = M/'integrity.csv'


def check(ok, target):
    if not ok:
        raise ValueError(str(target))


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        table = csv.DictReader(f)
        rows = list(table)
        check(table.fieldnames and len(table.fieldnames)==len(set(table.fieldnames)),path)
        check(rows and all(None not in r and None not in r.values() for r in rows),path)
        return rows


def files():
    paths = [ROOT/'Dashboard-phase5.html', ROOT/'reports/Phase5-continuation.pdf']
    for folder in [D, OUT, M, ROOT/'scripts/phase5_ext',ROOT/'tests/phase5_ext']:
        for p in folder.rglob('*'):
            # Exclude the manifest itself and the execution log naming the tested revision.
            if p.is_file() and '__pycache__' not in p.parts and p not in (MANIFEST,M/'execution.txt'):
                paths.append(p)
    return sorted(paths)


def hashes():
    for p in files():
        check(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),p)
        with p.open('rb') as stream:
            yield dict(file=p.relative_to(ROOT).as_posix(),bytes=str(p.stat().st_size),
                       sha256=hashlib.file_digest(stream,'sha256').hexdigest())


def verify_files():
    old = read(MANIFEST)
    new = list(hashes())
    changes = set(tuple(r.values()) for r in old) ^ set(tuple(r.values()) for r in new)
    check(old==new,'Check the SHA-256 or inventory for '+str(sorted({x[0] for x in changes})))
    return len(old)


def check_links():
    for p in D.rglob('*.md'):
        for url in re.findall(r'\]\(([^\s)]+)\)',p.read_text()):
            if url.startswith(('https://','http://','#')):
                continue
            dest = (p.parent / url.split('#')[0]).resolve()
            check(dest.is_relative_to(ROOT) and dest.exists(),(p,url))


def check_data():
    for p in files():
        if p.suffix=='.csv':
            read(p)
    atlas = [r for r in read(ROOT/'mathematical-patterns/dna/pairs.csv') if r['dashboard']=='primary']
    check(len(atlas)==480 and len({r['gene'] for r in atlas})==46,'Historical matching')
    src = read(D/'SOURCES.csv')
    check(src[:168]==read(D.parent/'SOURCES.csv') and len(src)==267,'Source history')
    check(len(set(r['url'] for r in src))==236,'URLs')
    for r in src:
        check(all(v for k,v in r.items() if k not in ('file','sha256')), r['id'])
        check((not r['file'] and not r['sha256']) or
              (r['file'] and re.fullmatch('[0-9a-f]{64}',r['sha256'])), r['id'])
    rows = read(D/'FINAL_STATUS.csv')
    check(len({r['id'] for r in rows}) == len(rows) == 70, 'Identifiers')
    expected = {'COMPLETED':13, 'PARTIALLY COMPLETED':9, 'INCONCLUSIVE':17,
                'REFUTED WITHIN SCOPE':12,'BLOCKED BY DATA':9,'UNTESTED':10}
    check(Counter(r['status'] for r in rows)==expected, 'Evidence states')
    for a,b in zip(rows[:53],read(D.parent/'FINAL_STATUS.csv'),strict=True):
        check((a['id'],a['proposition'],a['phase4'],a['edition_initial'],a['status'])==
              (b['id'],b['proposition'],b['status_phase4'],b['status_phase5'],b['status_phase5']),a)
    pending = (D/'PENDING_ACCESS.md').read_text()
    for r in rows:
        check((D/r['source']).is_file() and r['scope_or_input_minimum'],r['id'])
        if r['status']=='BLOCKED BY DATA':
            check(pending.count('| '+r['id']+' |')==1,r['id'])
    routes=read(D/'MECHANISMS.csv')
    check(len({r['context'] for r in routes})==len(routes)==15,'Pathways')
    for r in routes:
        check((D/r['source']).is_file(), r['context'])
        for k in ('defect','status','degeneration','reserve','test'):
            check(re.match(r'^(ED|AS|HP|EX|SIM) · .+',r[k]),(k,r))
    for path,n in [('rho/predictions',800),('energy/predictions',31),('lysosome/contrasts',48),
                   ('rna/contrasts',352),('clinical/limits',3)]:
        check(len(read(OUT/(path+'.csv')))==n,path)
    print('OK · 480 pairs, 267 source records, 70 items, nine data blocks, 15 pathways and five research areas.')


if __name__ == '__main__':
    check_data()
    check_links()
    print('OK ·',verify_files(),'follow-up files verified by SHA-256.')
