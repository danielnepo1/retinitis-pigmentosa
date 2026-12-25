"""Verify English files and historical input receipts offline."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT))
from retina_english import source

MAN = ROOT/'manifests/phase4'


def check(file, expected, root=ROOT):
    path = root/file
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(f'Missing or modified file: {file}')


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    frozen = rows(MAN/'integrity.csv')
    for r in frozen:
        check(r['file'], r['sha256'])
    original = source()
    for name, file in json.loads((MAN/'base.json').read_text())['inputs'].items():
        check(name, file['sha256'])
    for name, file in json.loads((original/'manifests/fase4/base.json').read_text())['entradas'].items():
        check(name, file['sha256'], original)
    for r in rows(ROOT/'results/phase4/rna/reproducibility.csv'):
        check(r['file'], r['sha256'], original)
    sources = rows(ROOT/'docs/phase4/SOURCES.csv')
    for r in sources:
        file = r['file']
        if file.startswith(('cache:', '../rhocache/', '/workspace/', 'cache externo ')):
            continue
        if file and r['sha256']:
            check(file, r['sha256'], original)
    print(f'OK · {len(frozen)} frozen files, {len(sources)} source records. '
          'Generators verify external caches when used.')


if __name__ == '__main__':
    main()
