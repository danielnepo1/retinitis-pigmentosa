"""Checar a edição depositada usando só a biblioteca padrão, sem atualizar hashes."""
import csv
import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / 'manifests/fase5'
D = ROOT / 'docs/fase5'
OUT = ROOT / 'resultados/fase5'


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        data = list(csv.DictReader(stream))
    if not data or any(None in r or None in r.values() for r in data):
        raise ValueError(f'CSV vazio ou desalinhado em {file}')
    return data


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def main():
    frozen = read(M/'integridade.csv')
    names = set()
    for row in frozen:
        p = ROOT/row['arquivo']
        check(p.is_file() and p.resolve().is_relative_to(ROOT) and p not in names, p)
        with p.open('rb') as f:
            check(hashlib.file_digest(f, 'sha256').hexdigest() == row['sha256'], p)
        names.add(p)
    for base in (OUT, D/'PROTOCOLOS', ROOT/'scripts/fase5', ROOT/'tests/fase5'):
        for p in base.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                check(p in names, f'Fora do manifesto: {p}')
    for p in OUT.rglob('*.csv'):
        read(p)
    src = read(D/'FONTES.csv')
    check(src == [r for p in sorted(M.glob('*_fontes.csv')) for r in read(p)], 'fontes')
    check(len(src) == 168 and len({r['url'] for r in src}) == 157, 'catálogo')
    for r in src:
        check(all(v for k, v in r.items() if k not in ('arquivo', 'sha256')), r['id'])
        if r['arquivo']:
            check(re.fullmatch('[a-f0-9]{64}', r['sha256']), r['arquivo'])
        else:
            check(r['eixo'] == '5E' and r['id'].startswith('PMID') and not r['sha256'], r['id'])
    text = '\n'.join((D/p).read_text() for p in ['IDUA.md', 'PENDENCIAS_ACESSO.md'])
    refs = re.findall(r'PMID (\d+)\]\(https://doi.org/([^)]+)\)', text)
    check(len(set(refs)) == 7, refs)
    for pmid, doi in refs:
        check(any(r['id'] == 'PMID'+pmid and r['versao'] == doi for r in src), pmid)
    state = read(D/'ESTADO_FINAL.csv')
    prior = read(ROOT/'docs/fase4/ESTADO_FINAL.csv')
    check(len(state) == len({r['id'] for r in state}) == 53, 'inventário')
    check([(r['id'], r['proposicao'], r['estado_fase4']) for r in state if r['estado_fase4']] ==
          [(r['id'], r['proposicao'], r['estado_final']) for r in prior], 'histórico')
    check({r['estado_fase5'] for r in state} == {
        'CONCLUÍDO', 'PARCIALMENTE CONCLUÍDO', 'REFUTADO NO ESCOPO TESTADO',
        'INCONCLUSIVO', 'BLOQUEADO POR DADOS', 'NÃO TESTADO'}, 'categorias')
    for r in state:
        check((D/r['fonte']).is_file() and r['escopo_ou_entrada_minima'], r['id'])
        if r['estado_fase5'] == 'BLOQUEADO POR DADOS':
            check('PENDENCIAS_ACESSO.md' in r['escopo_ou_entrada_minima'], r['id'])
    paths = read(D/'MECANISMOS.csv')
    check(len(paths) == len({r['contexto'] for r in paths}) == 8, 'mecanismos')
    for r in paths:
        check((D/r['fonte']).is_file(), r['contexto'])
        for k in ['defeito', 'estado', 'degeneracao', 'reserva', 'teste']:
            check(re.match(r'^(ED|AS|HP|EX|SIM) · .+', r[k]), r['contexto'])
    check(len(read(OUT/'clinica/matriz.csv')) == 11, 'domínios clínicos')
    check(len(read(OUT/'rho/predicoes.csv')) == 4350, 'linhas de previsão')
    check(len(read(OUT/'idua/contrastes.csv')) == 96, 'contrastes de atlas')
    print(f'OK · {len(names)} hashes, 168 fontes, 53 itens, oito percursos, 11 domínios, '
          '4.350 previsões e 96 contrastes. Conferência offline da edição depositada.')


if __name__ == '__main__':
    main()
