"""Gloial lineage and contrast profiles of GSM lesion. PMID 40133314."""
import gzip
import io
import re
import sys
import tarfile
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
from scipy.io import mmread

from glia_fetch import ROOT, OUT, GEO_FILES, checked
sys.path.insert(0, str(ROOT / 'scripts/phase4'))
from rna import save

PANELS = {
    'ciclo': ['Mki67', 'Top2a', 'Cdk1', 'Pcna'],
    'suporte': ['Glul', 'Rlbp1', 'Slc1a3'],
    'reatividade': ['Gfap', 'Vim', 'Stat3'],
    'progenitor': ['Ascl1', 'Vsx2', 'Sox2'],
    'NFI': ['Nfia', 'Nfib', 'Nfix'],
    'Notch': ['Notch1', 'Hes1', 'Hes5'],
    'Hippo': ['Yap1', 'Wwtr1', 'Tead1'],
    'fotorreceptor': ['Crx', 'Nrl', 'Rcvrn', 'Rho'],
    'Prox1': ['Prox1'],
}
GENES = set(sum(PANELS.values(), []))
SAMPLES = {
    'GSM8815025': ('control', 0), 'GSM8815026': ('anti_Prox1', 0),
    'GSM8815027': ('control', 4), 'GSM8815028': ('control', 4),
    'GSM8815029': ('anti_Prox1', 4),
    'GSM8809048': ('cKO', 0), 'GSM8809049': ('cKO', 4),
    'GSM8809050': ('control', 0), 'GSM8809051': ('control', 4)
}


def detect(genes, threshold):
    states = {}
    for key, names in PANELS.items():
        mapped = [genes[g] for g in names if g in genes]
        if len(mapped) < min(len(names), 3):
            raise ValueError('Painel incompleto: ' + key)
        states[key] = np.sum(np.array(mapped) > threshold, axis=0) >= min(2, len(names))
    for a, b in [('ciclo', 'progenitor'), ('ciclo', 'suporte'), ('progenitor', 'suporte')]:
        states[a + '_e_' + b] = states[a] & states[b]
    return states


def smart(path):
    genes = {}
    with gzip.open(path, 'rt') as stream:
        cells = stream.readline().strip().split(',')[1:]
        if len(set(cells)) != len(cells):
            raise ValueError("Duplicate well in same file")
        depth = np.zeros(len(cells))
        nfeat = np.zeros(len(cells), dtype=int)
        for row in stream:
            gene, values = row.split(',', 1)
            x = np.fromstring(values, sep=',')
            if len(x) != len(cells) or np.any(x < 0) or not np.isfinite(x).all():
                raise ValueError("Invalid MPT")
            depth += x
            nfeat += x > 0
            if gene.split('_')[0] in GENES:
                symbol = gene.split('_')[0]
                if gene != f'{symbol}_{symbol}' or symbol in genes:
                    raise ValueError("Ambition symbol")
                genes[symbol] = x
    return cells, genes, nfeat, depth


def whole(path):
    # Read in memory only the necessary members of the TAR, without extraction on disk.
    with tarfile.open(path, mode='r|gz') as tf:
        for entry in tf:
            if entry.name.endswith('features.tsv.gz'):
                with gzip.open(io.BytesIO(tf.extractfile(entry).read()), 'rt') as f:
                    names = [line.split('\t')[1] for line in f]
            if entry.name.endswith('matrix.mtx.gz'):
                with gzip.open(io.BytesIO(tf.extractfile(entry).read()), 'rb') as f:
                    counts = mmread(f).tocsr()
    if len(names) != counts.shape[0] or np.any(counts.data < 0):
        raise ValueError("Invalid 10x Matrix")
    mt = [i for i, name in enumerate(names) if name.lower().startswith('mt-')]
    if not mt or any(names.count(g) != 1 for g in GENES):
        raise ValueError("Incompatible gene annotation")
    genes = {g: counts[names.index(g)].toarray().ravel() for g in GENES}
    depth = np.asarray(counts.sum(axis=0)).ravel()
    percent = np.asarray(counts[mt].sum(axis=0)).ravel() / np.maximum(depth, 1)
    return genes, counts.getnnz(axis=0), percent


def profiles():
    rows, qc, duplicates = [], [], []
    for name, _ in GEO_FILES:
        sample = name.split('_')[0]
        group, day = SAMPLES[sample]
        if name.endswith('.csv.gz'):
            cells, genes, nfeat, depth = smart(checked(name))
            series = 'GSE290470'
            variants = {'primary': (depth > 0, 0), 'strict': (nfeat >= 500, 1)}
            # Plate/well identifiers are local to each GSM. Signal possible reuse.
            for i, cell in enumerate(cells):
                if nfeat[i] >= 500:
                    duplicates.append((cell, nfeat[i], depth[i], *(genes[g][i] for g in sorted(genes))))
        else:
            genes, nfeat, mt = whole(checked(name))
            series = 'GSE290239'
            variants = {'primary': ((nfeat >= 100) & (mt <= .2), 0),
                        'strict': ((nfeat >= 200) & (mt <= .1), 0)}
        print(sample, len(nfeat), flush=True)
        for filt, (keep, threshold) in variants.items():
            states = detect(genes, threshold)
            data = dict(series=series, gsm=sample, group=group, day=day, filter=filt)
            qc.append(dict(**data, columns=len(keep), retained=int(keep.sum()),
                           genes_median=float(np.median(nfeat[keep])),
                           genes_dashboard=len(genes), genes_expected=len(GENES)))
            masks = {'lineage': keep} if series == 'GSE290470' else {
                'retina': keep, 'glia_putativa': keep & states['suporte']}
            for label, mask in masks.items():
                n = int(mask.sum())
                for key, positive in states.items():
                    k = int(np.sum(mask & positive))
                    rows.append(dict(**data, selection=label, marker=key, positive=k,
                                     total=n, percentage=100 * k / n if n >= 20 else ''))
    if len(set(duplicates)) != len(duplicates):
        raise ValueError("Check potentially repeated wells between libraries")
    save(OUT / 'prox1_qc.csv', qc)
    save(OUT / 'prox1_profiles.csv', rows)
    return rows


def interactions(rows):
    fields = ('series', 'filter', 'selection', 'marker')
    for key in sorted({tuple(r[k] for k in fields) for r in rows}):
        group = [r for r in rows if tuple(r[k] for k in fields) == key]
        def get(day, control):
            return [r['percentage'] for r in group
                    if r['day'] == day and (r['group'] == 'control') == control]
        a0, b0, a4, b4 = get(0, False), get(0, True), get(4, False), get(4, True)
        expected = 2 if key[0] == 'GSE290470' else 1
        if [len(a0), len(b0), len(a4), len(b4)] != [1, 1, 1, expected]:
            raise ValueError("Incomplete coverage")
        eligible = all(r['percentage'] != '' for r in group)
        uninjured = a0[0] - b0[0] if eligible else ''
        injured = a4[0] - np.mean(b4) if eligible else ''
        yield dict(zip(fields, key), without_injury_pp=uninjured, with_injury_pp=injured,
                   interaction_pp=injured-uninjured if eligible else '',
                   by_control_d4_pp='|'.join(f'{a4[0]-x-uninjured:.6f}' for x in b4) if eligible else '')


def optomotry():
    """Use only source data numeric cells. Do not count lines like animals."""
    with zipfile.ZipFile(checked('lee_source')) as workbook:
        for sheet in (7, 8):
            doc = ET.fromstring(workbook.read(f'xl/worksheets/sheet{sheet}.xml'))
            values = {}
            for cell in doc.iterfind('.//{*}c'):
                num = cell.findtext('{*}v')
                if num is None or cell.get('t', 'n') != 'n':
                    continue
                col, row = re.fullmatch(r'([A-Z]+)([0-9]+)', cell.get('r')).groups()
                j = 0
                for digit in col:
                    j = 26*j + ord(digit)-64
                values[j, int(row)] = float(num)
            if sheet == 7:
                for i, day in enumerate([25, 35, 45, 60]):
                    col = 48 + i*3
                    yield acuity(values, '7i', 10, day, [col, col+1], [(19, 44), (19, 44)], (10, 10))
            else:
                for panel, start, end, bounds in [('8g', 41, 67, [(30, 51), (54, 80)]),
                                                  ('8h', 72, 88, [(24, 33), (36, 45)])]:
                    for col in range(start, end+1):
                        yield acuity(values, panel, values[start, 4] if panel == '8h' else 2,
                                     values[col, 4], [col, col], bounds, (6, 7))


def acuity(values, panel, age, time, cols, bounds, cached):
    row = dict(dashboard=panel, model='rd10' if panel == '7i' else 'Rp1',
               unit_age='dias' if panel == '7i' else 'meses', age_initial=age, age_measure=time)
    for condition, col, (start, end), formula in zip(('control', 'anti'), cols, bounds, cached):
        data = [values[col, i] for i in range(start, end+1) if (col, i) in values]
        row['linhas_' + condition] = len(data)
        row['media_' + condition] = np.mean(data) if data else ''
        if data and not np.isclose(np.mean(data), values[col, formula]):
            raise ValueError("Mean and divergent formula")
    row['difference'] = (row['mean_anti'] - row['mean_control']
                        if min(row['lines_anti'], row['lines_control']) else '')
    return row


if __name__ == '__main__':
    save(OUT / 'prox1_acuity.csv', optomotry())
    save(OUT / 'prox1_interactions.csv', interactions(profiles()))
