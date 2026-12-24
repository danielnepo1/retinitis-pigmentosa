"""Junta catálogos e estados sem reclassificar as entradas históricas."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/fase5'
D = BASE/'continuidade'
M = ROOT/'manifests/fase5_ext'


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
    for r in read(BASE/'ESTADO_FINAL.csv'):
        states.append(dict(id=r['id'],proposicao=r['proposicao'],fase4=r['estado_fase4'],
            edicao_inicial=r['estado_fase5'],estado=r['estado_fase5'],
            escopo_ou_entrada_minima=r['escopo_ou_entrada_minima'],fonte='../'+r['fonte']))
    for r in read(D/'ESTUDOS.csv'):
        states.append(dict(**r,fase4='',edicao_inicial=''))
    save('ESTADO_FINAL.csv',states)
    print(Counter(r['estado'] for r in states))
    paths = [dict(r,fonte='../'+r['fonte']) for r in read(BASE/'MECANISMOS.csv')]
    save('MECANISMOS.csv',paths + read(D/'ROTAS.csv'))
    sources = read(BASE/'FONTES.csv')
    sources.extend(read(M/'energia_fontes.csv') + read(M/'rho_clinica_fontes.csv'))
    for r in read(M/'liso_fontes.csv'):
        sources.append(dict(eixo='5D',id=r['identificador'],autor=r['versao'].split(',')[0],
          versao=r['versao'],acesso=r['acesso_utc'],licenca=r['uso_e_licenca'],arquivo=r['artefato'],
          sha256=r['sha256'],transformacao='Auditoria de EPR e comparadores',achado=r['escopo'],url=r['url']))
    for r in read(M/'rna_fontes.csv'):
        sources.append(dict(eixo=r['eixo'],id=r['estudo'],autor=r['autor'],versao=r['estudo']+' / PMID '+r['pmid'],
          acesso=r['acesso_utc'],licenca=r['licenca'],arquivo=r['arquivo'],sha256=r['sha256'],
          transformacao=r['uso'],achado='Ver RNA.md, '+r['estudo'],url=r['url']))
    for kind in ('pubmed','ensaios'):
        for r in read(M/(kind+'.csv')):
            is_pub = kind=='pubmed'
            sources.append(dict(eixo='5A',id='PMID'+r['pmid'] if is_pub else r['nct'],
             autor='PubMed' if is_pub else 'ClinicalTrials.gov',versao=r['doi'] if is_pub else r['atualizacao'],
             acesso='2026-12-24 UTC',licenca='Metadados públicos. Direitos do texto não presumidos',
             arquivo='',sha256='',transformacao='Conector oficial, extrato em manifests/fase5_ext/'+kind+'.csv',
             achado=r['titulo'] if is_pub else r['primario'],url=r['url']))
    save('FONTES.csv',sources)


if __name__ == '__main__':
    join()
