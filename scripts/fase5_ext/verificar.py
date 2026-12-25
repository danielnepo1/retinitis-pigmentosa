"""Auditoria offline da continuidade. Só lê o arquivo de hashes publicado."""
import csv
import hashlib
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
D = ROOT/'docs/fase5/continuidade'
M = ROOT/'manifests/fase5_ext'
OUT = ROOT/'resultados/fase5_ext'
MANIFEST = M/'integridade.csv'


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
    paths = [ROOT/'Painel-fase5.html', ROOT/'relatorios/Fase5-continuidade.pdf']
    for folder in [D, OUT, M, ROOT/'scripts/fase5_ext',ROOT/'tests/fase5_ext']:
        for p in folder.rglob('*'):
            # Exclui o próprio manifesto e a ata de execução que identifica a revisão testada.
            if p.is_file() and '__pycache__' not in p.parts and p not in (MANIFEST,M/'execucao.txt'):
                paths.append(p)
    return sorted(paths)


def hashes():
    for p in files():
        check(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),p)
        with p.open('rb') as stream:
            yield dict(arquivo=p.relative_to(ROOT).as_posix(),bytes=str(p.stat().st_size),
                       sha256=hashlib.file_digest(stream,'sha256').hexdigest())


def verify_files():
    old = read(MANIFEST)
    new = list(hashes())
    changes = set(tuple(r.values()) for r in old) ^ set(tuple(r.values()) for r in new)
    check(old==new,'Conferir SHA-256 ou inventário de '+str(sorted({x[0] for x in changes})))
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
    atlas = [r for r in read(ROOT/'padroes-matematicos/dna/pares.csv') if r['painel']=='principal']
    check(len(atlas)==480 and len({r['gene'] for r in atlas})==46,'Pareamento histórico')
    src = read(D/'FONTES.csv')
    check(src[:168]==read(D.parent/'FONTES.csv') and len(src)==267,'Histórico de fontes')
    check(len(set(r['url'] for r in src))==236,'URLs')
    for r in src:
        check(all(v for k,v in r.items() if k not in ('arquivo','sha256')), r['id'])
        check((not r['arquivo'] and not r['sha256']) or
              (r['arquivo'] and re.fullmatch('[0-9a-f]{64}',r['sha256'])), r['id'])
    rows = read(D/'ESTADO_FINAL.csv')
    check(len({r['id'] for r in rows}) == len(rows) == 70, 'Identificadores')
    expected = {'CONCLUÍDO':13, 'PARCIALMENTE CONCLUÍDO':9, 'INCONCLUSIVO':17,
                'REFUTADO NO ESCOPO TESTADO':12,'BLOQUEADO POR DADOS':9,'NÃO TESTADO':10}
    check(Counter(r['estado'] for r in rows)==expected, 'Estados de evidência')
    for a,b in zip(rows[:53],read(D.parent/'ESTADO_FINAL.csv'),strict=True):
        check((a['id'],a['proposicao'],a['fase4'],a['edicao_inicial'],a['estado'])==
              (b['id'],b['proposicao'],b['estado_fase4'],b['estado_fase5'],b['estado_fase5']),a)
    pending = (D/'PENDENCIAS_ACESSO.md').read_text()
    for r in rows:
        check((D/r['fonte']).is_file() and r['escopo_ou_entrada_minima'],r['id'])
        if r['estado']=='BLOQUEADO POR DADOS':
            check(pending.count('| '+r['id']+' |')==1,r['id'])
    routes=read(D/'MECANISMOS.csv')
    check(len({r['contexto'] for r in routes})==len(routes)==15,'Percursos')
    for r in routes:
        check((D/r['fonte']).is_file(), r['contexto'])
        for k in ('defeito','estado','degeneracao','reserva','teste'):
            check(re.match(r'^(ED|AS|HP|EX|SIM) · .+',r[k]),(k,r))
    for path,n in [('rho/predicoes',800),('energia/previsoes',31),('liso/contrastes',48),
                   ('rna/contrastes',352),('clinica/limites',3)]:
        check(len(read(OUT/(path+'.csv')))==n,path)
    print('OK · 480 pares, 267 registros de fonte, 70 itens, nove bloqueios, 15 percursos e cinco eixos de dados.')


if __name__ == '__main__':
    check_data()
    check_links()
    print('OK ·',verify_files(),'arquivos da continuidade conferidos por SHA-256.')
