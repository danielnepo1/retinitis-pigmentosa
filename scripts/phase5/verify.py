"""Check the deposited edition using only the default library without updating hashes."""
import csv
import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / 'manifests/phase5'
D = ROOT / 'docs/phase5'
OUT = ROOT / 'results/phase5'


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        data = list(csv.DictReader(stream))
    if not data or any(None in r or None in r.values() for r in data):
        raise ValueError(f'Empty or misaligned CSV at {file}')
    return data


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def main():
    frozen = read(M/'integrity.csv')
    names = set()
    for row in frozen:
        p = ROOT/row['file']
        check(p.is_file() and p.resolve().is_relative_to(ROOT) and p not in names, p)
        with p.open('rb') as f:
            check(hashlib.file_digest(f, 'sha256').hexdigest() == row['sha256'], p)
        names.add(p)
    for base in (OUT, D/'PROTOCOLS', ROOT/'scripts/phase5', ROOT/'tests/phase5'):
        for p in base.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                check(p in names, f'Outside the manifest: {p}')
    check_data()
    print(f'OK · verified {len(names)} hashes in the archived edition.')


def check_data():
    for p in OUT.rglob('*.csv'):
        read(p)
    src = read(D/'SOURCES.csv')
    check(src == [r for p in sorted(M.glob('*_sources.csv')) for r in read(p)], 'sources')
    check(len(src) == 168 and len({r['url'] for r in src}) == 157, 'catalog')
    for r in src:
        check(all(v for k, v in r.items() if k not in ('file', 'sha256')), r['id'])
        if r['file']:
            check(re.fullmatch('[a-f0-9]{64}', r['sha256']), r['file'])
        else:
            check(r['axis'] == '5E' and r['id'].startswith('PMID') and not r['sha256'], r['id'])
    text = '\n'.join((D/p).read_text() for p in ['IDUA.md', 'PENDING_ACCESS.md'])
    refs = re.findall(r'PMID (\d+)\]\(https://doi.org/([^)]+)\)', text)
    check(len(set(refs)) == 7, refs)
    for pmid, doi in refs:
        check(any(r['id'] == 'PMID'+pmid and r['version'] == doi for r in src), pmid)
    state = read(D/'FINAL_STATUS.csv')
    prior = read(ROOT/'docs/phase4/FINAL_STATUS.csv')
    check(len(state) == len({r['id'] for r in state}) == 53, 'inventory')
    check([(r['id'], r['proposition'], r['status_phase4']) for r in state if r['status_phase4']] ==
          [(r['id'], r['proposition'], r['final_status']) for r in prior], 'history')
    check({r['status_phase5'] for r in state} == {
        'COMPLETED', 'PARTIALLY COMPLETED', 'REFUTED WITHIN SCOPE',
        'INCONCLUSIVE', 'BLOCKED BY DATA', 'UNTESTED'}, 'categories')
    for r in state:
        check((D/r['source']).is_file() and r['scope_or_input_minimum'], r['id'])
        if r['status_phase5'] == 'BLOCKED BY DATA':
            check('PENDING_ACCESS.md' in r['scope_or_input_minimum'], r['id'])
    paths = read(D/'MECHANISMS.csv')
    check(len(paths) == len({r['context'] for r in paths}) == 8, 'mechanisms')
    for r in paths:
        check((D/r['source']).is_file(), r['context'])
        for k in ['defect', 'status', 'degeneration', 'reserve', 'test']:
            check(re.match(r'^(ED|AS|HP|EX|SIM) · .+', r[k]), r['context'])
    check(len(read(OUT/'clinical/matrix.csv')) == 11, 'clinical domains')
    check(len(read(OUT/'rho/predictions.csv')) == 4350, 'prediction rows')
    check(len(read(OUT/'idua/contrasts.csv')) == 96, 'atlas contrasts')
    print('OK · 168 sources, 53 items, eight pathways, 11 clinical domains, '
          '4,350 predictions and 96 contrasts.')


if __name__ == '__main__':
    main()
