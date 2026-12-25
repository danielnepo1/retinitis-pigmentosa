"""Class and pool counts, and symmetric breakdown of the difference of CPM."""
import argparse
import sys
from collections import defaultdict
import numpy as np

from glia_fetch import ROOT, OUT
import glia_rds

sys.path.insert(0, str(ROOT / 'scripts/phase4'))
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
    """It includes small groups in the balance, but not in the contrast between classes."""
    positions = {gene: i for i, gene in enumerate(genes)}
    if len(labels) != len(lib) or not np.all(lib > 0) or len(set(genes)) != len(genes):
        raise ValueError("Invalid size, library or genes")
    cols = [positions[g] for g in GENES]
    for cell in sorted(set(labels)):
        keep = labels == cell
        n = int(keep.sum())
        total = int(lib[keep].sum())
        sub = x[keep][:, cols]
        for j, gene in enumerate(GENES):
            count = int(sub[:, j].sum())
            yield dict(etiology=dataset, sample=sample, day=day,
                       condition='affected' if affected else 'control', annotation=filter_name,
                       **{"class": cell}, gene=gene, cells=n, total_cells=len(lib),
                       fraction_cells=n/len(lib), library=total, umi_pool=int(lib.sum()),
                       fraction_umi=total/int(lib.sum()), count=count,
                       cpm=count*1e6/total, with_signal=int(np.count_nonzero(sub[:, j])))


def rpgr():
    x, genes, lib, groups, labels = glia_rds.read(WANTED)
    metadata = rows(ROOT / 'manifests/phase4/rna_units_rpgr.csv')
    marker_labels = markers(x, genes, lib)
    published = np.array([PUBLISHED[name] for name in labels])
    units, overlap = [], []
    for row in metadata:
        affected = row['condition'] == 'RPGR'
        day = int(row['time'])
        key = f'{"RPGR" if affected else "control"}-D{day}'
        keep = groups == key
        if keep.sum() != glia_rds.SAMPLES[key]:
            raise ValueError("Cell inconsistency between article and deposit")
        row.update(type_cellular='organoide, anotação original ano e marcadores F4', id_object=key,
                   cells=int(keep.sum()), umi=int(lib[keep].sum()), classes=len(set(labels[keep])))
        units.append(row)
        # Exploratory diagnosis after observing label-sensitive signs.
        for label in ('Glia_de_Muller', 'Cones', 'Bastonetes'):
            left = keep & (published == label)
            right = keep & (marker_labels == label)
            union = int((left | right).sum())
            shared = int((left & right).sum())
            overlap.append(dict(id_object=key, **{"class": label}, published=int(left.sum()),
                                dashboard=int(right.sum()), intersection=shared, union=union,
                                jaccard=shared/union if union else ''))
        for name, annotation in [('published', published), ('dashboard', marker_labels)]:
            yield from aggregate('RPGR', row['sample'], day, affected, name,
                                 annotation[keep], x[keep], genes, lib[keep])
    if {r['id_object'] for r in units} != set(glia_rds.SAMPLES) or len(units) != 8:
        raise ValueError("Duplication or absence of a library")
    save(ROOT / 'manifests/phase5/glia_rpgr_units.csv', units)
    save(OUT / 'rpgr_overlap_exploratory.csv', overlap)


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
        for filt, ng, limit in [('dashboard', 200, .10), ('strict', 500, .05)]:
            keep = np.flatnonzero((detected >= ng) & (mt <= limit) & (lib > 0))
            sub = counts[[index[g] for g in genes]][:, keep].toarray().T
            labels = markers(sub, genes, lib[keep])
            yield from aggregate('PRPF31', gsm, day, group == 'MUT', filt,
                                 labels, sub, genes, lib[keep])


def decompose(data):
    """Conditional symmetric contributions to the classes observed in the two pools."""
    groups = defaultdict(dict)
    keys = ('etiology', 'day', 'annotation', 'gene')
    for row in data:
        key = tuple(row[k] for k in keys)
        cell = (row['class'], row['condition'])
        if cell in groups[key]:
            raise ValueError("Double class")
        groups[key][cell] = row
    results, balance = [], []
    for key, tab in sorted(groups.items()):
        base = dict(zip(keys, key))
        summary = dict(**base, cpm_control=0., cpm_affected=0., composition=0., expression=0.,
                       no_classified=0., coverage_insufficient=0.)
        for cond in ('control', 'affected'):
            matched = [r for (_, c), r in tab.items() if c == cond]
            if not matched or sum(r['library'] for r in matched) != matched[0]['umi_pool']:
                raise ValueError("Incomplete pool or incorrect denominator")
            summary['cpm_' + cond] = 1e6 * sum(r['count'] for r in matched)/matched[0]['umi_pool']
        for cell in sorted({k[0] for k in tab}):
            a, b = tab.get((cell, 'affected')), tab.get((cell, 'control'))
            eligible = bool(a and b and min(a['cells'], b['cells']) >= 20)
            contribution = ((a['fraction_umi'] * a['cpm'] if a else 0)
                            - (b['fraction_umi'] * b['cpm'] if b else 0))
            if cell == 'Nao_classificada':
                summary['no_classified'] += contribution
                continue
            if not eligible:
                summary['coverage_insufficient'] += contribution
                continue
            within = (a['fraction_umi'] + b['fraction_umi']) * (a['cpm'] - b['cpm']) / 2
            mix = (a['fraction_umi'] - b['fraction_umi']) * (a['cpm'] + b['cpm']) / 2
            summary['expression'] += within
            summary['composition'] += mix
            results.append(dict(**base, **{"class": cell}, n_affected=a['cells'], n_control=b['cells'],
                                cpm_affected=a['cpm'], cpm_control=b['cpm'],
                                log2_ratio=np.log2((a['cpm']+1) / (b['cpm']+1)),
                                eligible=int(min(a['cpm'], b['cpm']) >= 1),
                                composition=mix, expression=within))
        summary['delta_cpm'] = summary['cpm_affected'] - summary['cpm_control']
        total = sum(summary[k] for k in ('composition', 'expression', 'no_classified',
                                         'coverage_insufficient'))
        if not np.isclose(total, summary['delta_cpm'], atol=1e-8, rtol=0):
            raise ArithmeticError("Inconsistent decomposition")
        balance.append(summary)
    return results, balance


def check_previous(data):
    hist = ROOT / 'results/phase4/rna'
    idx = {(r['sample'], r['annotation'], r['class'], r['gene']): r
           for r in data if r['etiology'] == 'PRPF31' and r['cells'] >= 20}
    expected = {}
    for r in rows(hist / 'expression_pseudobulk.csv'):
        if r['gene'] not in GENES:
            continue
        filt = 'dashboard' if r['filter'] == 'primary' else r['filter']
        key = (r['sample'], filt, r['type'], r['gene'])
        expected[key] = r
        for field in ['cells', 'count', 'library']:
            if int(float(r[field])) != idx[key][field]:
                raise ValueError("Regression failure in PRPF31")
    if any(key not in expected for key in idx if key[-1] in ('CLRN1', 'STAT3')):
        raise ValueError("New classes in historical reproduction")
    dedup, = rows(hist / 'rdh12_duplicates.csv')
    if (dedup['columns_common'], dedup['genes_common'], dedup['values_identical']) != ('20', '21862', '1'):
        raise ValueError("RDH12 deduplication review")
    return len(expected)


def add_bulk(contrasts):
    for row in contrasts:
        if row['gene'] in ('CLRN1', 'STAT3') and row['eligible']:
            yield dict(etiology=row['etiology'], day=row['day'], type=row['class'],
                       annotation=row['annotation'], gene=row['gene'], effect=row['log2_ratio'],
                       scale='log2_CPM_mais1', signal=np.sign(row['log2_ratio']))
    for row in rows(ROOT / 'results/phase4/rna/contrasts_bulk.csv'):
        if row['dataset'] == 'RDH12_deduplicado' and row['gene'] in ('CLRN1', 'STAT3'):
            yield dict(etiology=row['etiology'], day=row['time'], type=row['type'],
                       annotation='bulk', gene=row['gene'], effect=row['effect'], scale=row['scale'],
                       signal=np.sign(float(row['effect'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--piloto', action='store_true')
    if parser.parse_args().piloto:
        matrix, names, depth, groups, labels = glia_rds.read(set(['STAT3', 'GLUL', 'CLRN1']), pilot=True)
        save(OUT / 'rpgr_pilot.csv', [dict(cells=len(depth), id_object=groups[0],
                                           genes_test='|'.join(sorted(names)), checked='UMI, nFeature, ordem')])
    else:
        pools = list(rpgr()) + list(prpf31())
        print('PRPF31, linhas reproduzidas:', check_previous(pools))
        contrasts, balance = decompose(pools)
        save(OUT / 'organoids_pseudobulk.csv', pools)
        save(OUT / 'organoids_contrasts.csv', contrasts)
        save(OUT / 'organoids_composition.csv', balance)
        save(OUT / 'targets_between_studies.csv', add_bulk(contrasts))
