"""Contagens por classe e pool, e decomposição simétrica da diferença de CPM."""
import argparse
import sys
from collections import defaultdict
import numpy as np

from glia_obter import ROOT, OUT
import glia_rds

sys.path.insert(0, str(ROOT / 'scripts/fase4'))
from rna import MARKERS, SC, classify, cpm, load_sc, rows, save

GENES = 'CLRN1 STAT3 GLUL RLBP1 SLC1A3 GFAP VIM TXNIP LDHA LDHB SLC2A1 RHO GNAT1 PDE6B SAG'.split()
MARKER_GENES = sorted(set(sum(MARKERS.values(), [])))
WANTED = set(MARKER_GENES + GENES)
PUBLISHED = {
    'Rods': 'Bastonetes', 'Cones': 'Cones', 'Muller cells': 'Glia_de_Muller',
    'Amacrine cells': 'Amacrinas', 'Bipolar cells': 'Bipolares', 'Ganglion cells': 'Ganglionares',
    'Horizontal cells': 'Horizontais', 'Photoreceptor precursors': 'Precursores_fotorreceptores',
    'early RPC': 'RPC_iniciais', 'late RPC': 'RPC_tardios'
}


def markers(x, genes, lib):
    positions = {gene: i for i, gene in enumerate(genes)}
    cols = [positions[g] for g in MARKER_GENES]
    return classify(cpm(x[:, cols], lib[:, None]), MARKER_GENES)


def aggregate(dataset, sample, day, affected, filter_name, labels, x, genes, lib):
    """Inclui grupos pequenos no balanço, mas não no contraste entre classes."""
    positions = {gene: i for i, gene in enumerate(genes)}
    if len(labels) != len(lib) or not np.all(lib > 0) or len(set(genes)) != len(genes):
        raise ValueError('Dimensão, biblioteca ou genes inválidos')
    cols = [positions[g] for g in GENES]
    for cell in sorted(set(labels)):
        keep = labels == cell
        n = int(keep.sum())
        total = int(lib[keep].sum())
        sub = x[keep][:, cols]
        for j, gene in enumerate(GENES):
            count = int(sub[:, j].sum())
            yield dict(etiologia=dataset, amostra=sample, dia=day,
                       condicao='afetada' if affected else 'controle', anotacao=filter_name,
                       classe=cell, gene=gene, celulas=n, total_celulas=len(lib),
                       fracao_celulas=n/len(lib), biblioteca=total, umi_pool=int(lib.sum()),
                       fracao_umi=total/int(lib.sum()), contagem=count,
                       cpm=count*1e6/total, com_sinal=int(np.count_nonzero(sub[:, j])))


def rpgr():
    x, genes, lib, groups, labels = glia_rds.read(WANTED)
    metadata = rows(ROOT / 'manifests/fase4/rna_unidades_rpgr.csv')
    marker_labels = markers(x, genes, lib)
    published = np.array([PUBLISHED[name] for name in labels])
    units, overlap = [], []
    for row in metadata:
        affected = row['condicao'] == 'RPGR'
        day = int(row['tempo'])
        key = f'{"RPGR" if affected else "control"}-D{day}'
        keep = groups == key
        if keep.sum() != glia_rds.SAMPLES[key]:
            raise ValueError('Inconsistência de células entre artigo e depósito')
        row.update(tipo_celular='organoide, anotação original ano e marcadores F4', id_objeto=key,
                   celulas=int(keep.sum()), umi=int(lib[keep].sum()), classes=len(set(labels[keep])))
        units.append(row)
        # Diagnóstico exploratório após observar sinais sensíveis ao rótulo.
        for label in ('Glia_de_Muller', 'Cones', 'Bastonetes'):
            left = keep & (published == label)
            right = keep & (marker_labels == label)
            union = int((left | right).sum())
            shared = int((left & right).sum())
            overlap.append(dict(id_objeto=key, classe=label, publicada=int(left.sum()),
                                painel=int(right.sum()), intersecao=shared, uniao=union,
                                jaccard=shared/union if union else ''))
        for name, annotation in [('publicada', published), ('painel', marker_labels)]:
            yield from aggregate('RPGR', row['amostra'], day, affected, name,
                                 annotation[keep], x[keep], genes, lib[keep])
    if {r['id_objeto'] for r in units} != set(glia_rds.SAMPLES) or len(units) != 8:
        raise ValueError('Duplicação ou ausência de uma biblioteca')
    save(ROOT / 'manifests/fase5/glia_rpgr_unidades.csv', units)
    save(OUT / 'rpgr_sobreposicao_exploratoria.csv', overlap)


def prpf31():
    for sample in SC:
        gsm, _, day, group, _ = sample
        features, counts = load_sc(sample)
        index = {row[1]: i for i, row in enumerate(features)}
        lib = np.asarray(counts.sum(axis=0)).ravel()
        detected = counts.getnnz(axis=0)
        mito = [i for i, row in enumerate(features) if row[1].startswith('MT-')]
        mt = np.asarray(counts[mito].sum(axis=0)).ravel() / np.maximum(lib, 1)
        genes = sorted(WANTED)
        for filt, ng, limit in [('painel', 200, .10), ('estrito', 500, .05)]:
            keep = np.flatnonzero((detected >= ng) & (mt <= limit) & (lib > 0))
            sub = counts[[index[g] for g in genes]][:, keep].toarray().T
            labels = markers(sub, genes, lib[keep])
            yield from aggregate('PRPF31', gsm, day, group == 'MUT', filt,
                                 labels, sub, genes, lib[keep])


def decompose(data):
    """Contribuições simétricas condicionais às classes observadas nos dois pools."""
    groups = defaultdict(dict)
    keys = ('etiologia', 'dia', 'anotacao', 'gene')
    for row in data:
        key = tuple(row[k] for k in keys)
        cell = (row['classe'], row['condicao'])
        if cell in groups[key]:
            raise ValueError('Classe duplicada')
        groups[key][cell] = row
    results, balance = [], []
    for key, tab in sorted(groups.items()):
        base = dict(zip(keys, key))
        summary = dict(**base, cpm_controle=0., cpm_afetada=0., composicao=0., expressao=0.,
                       nao_classificadas=0., cobertura_insuficiente=0.)
        for cond in ('controle', 'afetada'):
            matched = [r for (_, c), r in tab.items() if c == cond]
            if not matched or sum(r['biblioteca'] for r in matched) != matched[0]['umi_pool']:
                raise ValueError('Pool incompleto ou denominador incorreto')
            summary['cpm_' + cond] = 1e6 * sum(r['contagem'] for r in matched)/matched[0]['umi_pool']
        for cell in sorted({k[0] for k in tab}):
            a, b = tab.get((cell, 'afetada')), tab.get((cell, 'controle'))
            eligible = bool(a and b and min(a['celulas'], b['celulas']) >= 20)
            contribution = ((a['fracao_umi'] * a['cpm'] if a else 0)
                            - (b['fracao_umi'] * b['cpm'] if b else 0))
            if cell == 'Nao_classificada':
                summary['nao_classificadas'] += contribution
                continue
            if not eligible:
                summary['cobertura_insuficiente'] += contribution
                continue
            within = (a['fracao_umi'] + b['fracao_umi']) * (a['cpm'] - b['cpm']) / 2
            mix = (a['fracao_umi'] - b['fracao_umi']) * (a['cpm'] + b['cpm']) / 2
            summary['expressao'] += within
            summary['composicao'] += mix
            results.append(dict(**base, classe=cell, n_afetada=a['celulas'], n_controle=b['celulas'],
                                cpm_afetada=a['cpm'], cpm_controle=b['cpm'],
                                log2_razao=np.log2((a['cpm']+1) / (b['cpm']+1)),
                                elegivel=int(min(a['cpm'], b['cpm']) >= 1),
                                composicao=mix, expressao=within))
        summary['delta_cpm'] = summary['cpm_afetada'] - summary['cpm_controle']
        total = sum(summary[k] for k in ('composicao', 'expressao', 'nao_classificadas',
                                         'cobertura_insuficiente'))
        if not np.isclose(total, summary['delta_cpm'], atol=1e-8, rtol=0):
            raise ArithmeticError('Decomposição inconsistente')
        balance.append(summary)
    return results, balance


def check_previous(data):
    hist = ROOT / 'resultados/fase4/rna'
    idx = {(r['amostra'], r['anotacao'], r['classe'], r['gene']): r
           for r in data if r['etiologia'] == 'PRPF31' and r['celulas'] >= 20}
    expected = {}
    for r in rows(hist / 'expressao_pseudobulk.csv'):
        if r['gene'] not in GENES:
            continue
        filt = 'painel' if r['filtro'] == 'principal' else r['filtro']
        key = (r['amostra'], filt, r['tipo'], r['gene'])
        expected[key] = r
        for field in ['celulas', 'contagem', 'biblioteca']:
            if int(float(r[field])) != idx[key][field]:
                raise ValueError('Falha de regressão em PRPF31')
    if any(key not in expected for key in idx if key[-1] in ('CLRN1', 'STAT3')):
        raise ValueError('Novas classes na reprodução histórica')
    dedup, = rows(hist / 'rdh12_duplicatas.csv')
    if (dedup['colunas_comuns'], dedup['genes_comuns'], dedup['valores_identicos']) != ('20', '21862', '1'):
        raise ValueError('Rever deduplicação RDH12')
    return len(expected)


def add_bulk(contrasts):
    for row in contrasts:
        if row['gene'] in ('CLRN1', 'STAT3') and row['elegivel']:
            yield dict(etiologia=row['etiologia'], dia=row['dia'], tipo=row['classe'],
                       anotacao=row['anotacao'], gene=row['gene'], efeito=row['log2_razao'],
                       escala='log2_CPM_mais1', sinal=np.sign(row['log2_razao']))
    for row in rows(ROOT / 'resultados/fase4/rna/contrastes_bulk.csv'):
        if row['dataset'] == 'RDH12_deduplicado' and row['gene'] in ('CLRN1', 'STAT3'):
            yield dict(etiologia=row['etiologia'], dia=row['tempo'], tipo=row['tipo'],
                       anotacao='bulk', gene=row['gene'], efeito=row['efeito'], escala=row['escala'],
                       sinal=np.sign(float(row['efeito'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--piloto', action='store_true')
    if parser.parse_args().piloto:
        matrix, names, depth, groups, labels = glia_rds.read(set(['STAT3', 'GLUL', 'CLRN1']), pilot=True)
        save(OUT / 'rpgr_piloto.csv', [dict(celulas=len(depth), id_objeto=groups[0],
                                           genes_teste='|'.join(sorted(names)), conferidos='UMI, nFeature, ordem')])
    else:
        pools = list(rpgr()) + list(prpf31())
        print('PRPF31, linhas reproduzidas:', check_previous(pools))
        contrasts, balance = decompose(pools)
        save(OUT / 'organoides_pseudobulk.csv', pools)
        save(OUT / 'organoides_contrastes.csv', contrasts)
        save(OUT / 'organoides_composicao.csv', balance)
        save(OUT / 'alvos_entre_estudos.csv', add_bulk(contrasts))
