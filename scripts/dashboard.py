"""Build the offline English editions from the frozen Portuguese research tables.

The same input is used for both dashboards. The translation table addresses
project-authored text by SHA-256. Original titles, identifiers, measurements
and primary source metadata remain unchanged. No network access is needed.
"""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
from collections import defaultdict
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = ROOT / 'archive/pt-9dd0de9.zip'
CATALOG = json.loads((HERE / 'dashboard_translations.json').read_text(encoding='utf8'))


def rows(name):
    source = Path(os.environ.get('RETINA_ARCHIVE', ARCHIVE))
    if source.is_dir():
        raw = (source / name).read_bytes()
    else:
        with ZipFile(source) as archive:
            raw = archive.read(name)
    text = io.StringIO(raw.decode('utf-8-sig'), newline='')
    return list(csv.DictReader(text, delimiter='\t' if name.endswith('.tsv') else ','))


def english(item):
    if isinstance(item, dict):
        translated = {CATALOG['fields'].get(k, k): english(v) for k, v in item.items()}
        if len(translated) != len(item):
            raise ValueError("Two fields map to the same English name")
        return translated
    if isinstance(item, list):
        return [english(v) for v in item]
    if isinstance(item, str) and item and not item.isnumeric():
        return CATALOG['values'].get(hashlib.sha256(item.encode()).hexdigest(), item)
    return item


def pack(item):
    # Escape less-than signs even in script blocks carrying JSON only.
    return json.dumps(english(item), ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def template(name):
    return (HERE / name).read_text(encoding='utf8')


FIELDS = 'pmid ano online titulo primeiro_autor revista tipos doi conjunto retratado nct pmc'.split()


def initial():
    def table(name):
        return rows('dados/' + name + '.csv')
    papers, trials, links, genes, modules, evidence = map(
        table, ('publicacoes', 'estudos', 'vinculos', 'atlas', 'mecanismos', 'evidencias'))
    for gene in genes:
        module = next(m for m in modules if m['modulo'] == gene['modulo'])
        gene.update({k: module[k] for k in ['hipotese', 'limite', 'leituras']})
    for trial in trials:
        trial['pmid'] = ' '.join(r['pmid'] for r in links
                                 if r['nct'] == trial['nct'] and r['vinculo'] != 'CT_BACKGROUND')
        trial['evidencia'] = ' '.join(e['id'] for e in evidence if trial['nct'] in e['nct'].split())
    return [evidence, genes, trials, [[row[k] for k in FIELDS] for row in papers]]


def extra(base):
    papers = rows('literatura/indice.csv')
    known = {t['nct'] for t in base[2]}
    refs = [x for x in rows('outras-doencas/ensaios.csv') if x['nct'] not in known]
    for x in refs:
        x.update(tipo='External comparator', inscritos=x['participantes'])
    hypotheses, compounds, comparisons, controls = map(rows, (
        'hipoteses/perguntas.tsv', 'substancias/catalogo.tsv',
        'outras-doencas/pontes.tsv', 'resultados-negativos/controles.tsv'))
    ids = {x['consulta']: x for x in rows('substancias/identificadores.csv')}
    for x in compounds:
        x.update(ids.get(x['consulta'], {}))
    expression = defaultdict(list)
    for r in rows('expressao-genica/expressao.csv'):
        if r['regiao'] == 'Conjunto':
            expression[r['gene']].append([r[k] for k in (
                'geo', 'celula', 'mediana_cpm', 'doadores_com_sinal', 'doadores')])
    models = defaultdict(list)
    for r in rows('expressao-genica/modelos.csv'):
        models[r['gene']].append([r[k] for k in (
            'matriz', 'contraste', 'log2_razao', 'ambas_ge_1', 'sinal_estavel')])
    test = {r['gene']: r for r in rows('expressao-genica/rdh12.csv')}
    genes = rows('mecanismos/genes.csv')
    for r in genes:
        g = r['gene']
        r.update(expr=expression[g], models=models[g], rdh=test.get(g, {}))
    nodes = rows('cruzamentos/nos.csv')
    nodes.sort(key=lambda n: (n['tipo'] != 'Pergunta', n['tipo'], n['nome']))
    return dict(pubs=[[dict(x, conjunto='expansion')[k] for k in FIELDS]
                      for x in papers if x['base_original'] == 'nao'],
                themes={x['pmid']: x['temas'] for x in papers}, trials=refs,
                collections=[hypotheses, compounds, comparisons, genes, controls, nodes],
                edges=rows('cruzamentos/arestas.csv'))


def phase3():
    hypotheses = rows('hipoteses/perguntas.tsv')
    variants = rows('atlas-mutacional/rp.csv')
    data = dict(genes=rows('atlas-mutacional/cobertura.csv'),
                controls={x['gene']: x for x in rows('atlas-mutacional/gnomad.csv')},
                sites=[[x['gene'], x['id'], x['efeito'] or x['tipo'],
                        x['proteina'][1:-1], x['proteina']] for x in variants],
                titles={x['id']: x['titulo'] for x in hypotheses},
                rationales={x['id']: x['motivo'] for x in rows('simulacoes/criterios.csv')},
                spatial=rows('padroes-matematicos/dna/espaco.csv'),
                stats=rows('padroes-matematicos/dna/testes.csv')
                + rows('padroes-matematicos/dna/sensibilidade.csv'),
                **{k: rows('simulacoes/' + k + '.csv')
                   for k in ('cenarios', 'interacoes', 'prioridades')})
    return template('phase3.html').replace('__DATA3__', pack(data))


def phase5():
    data = dict(pathways=rows('docs/fase5/MECANISMOS.csv'),
                questions=rows('docs/fase5/ESTADO_FINAL.csv'))
    return template('phase5/dashboard.html').replace('__DATA5__', pack(data))


def html():
    base = initial()
    return (template('dashboard.html').replace('__PHASE5__', phase5())
            .replace('__PHASE3__', phase3()).replace('__MAP__', template('map.js'))
            .replace('__EXTRA__', pack(extra(base))).replace('__DATA__', pack(base)))


if __name__ == '__main__':
    (ROOT / 'Dashboard.html').write_text(html(), encoding='utf8')
