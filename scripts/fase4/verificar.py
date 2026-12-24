"""Verificador offline da edição congelada da Fase 4. Não atualiza hashes."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT/'manifests/fase4'


def check(file, expected):
    path = ROOT/file
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(f'Arquivo divergente ou ausente: {file}')


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    frozen = rows(MAN/'integridade.csv')
    for r in frozen:
        check(r['arquivo'], r['sha256'])
    for name, file in json.loads((MAN/'base.json').read_text())['entradas'].items():
        check(name, file['sha256'])
    for r in rows(ROOT/'resultados/fase4/rna/reproducibilidade.csv'):
        check(r['arquivo'], r['sha256'])
    sources = rows(ROOT/'docs/fase4/FONTES.csv')
    for r in sources:
        file = r['arquivo']
        if file.startswith(('cache:', '../rhocache/', '/workspace/', 'cache externo ')):
            continue
        if file and r['sha256']:
            check(file, r['sha256'])
    print(f'OK · {len(frozen)} arquivos congelados, {len(sources)} registros de fontes. '
          'Os caches externos são conferidos pelos respectivos geradores quando usados.')


if __name__ == '__main__':
    main()
