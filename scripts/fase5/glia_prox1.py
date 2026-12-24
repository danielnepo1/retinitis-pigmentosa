"""Perfis de linhagem glial e contraste de lesão por GSM. PMID 40133314."""
import gzip
import io
import re
import sys
import tarfile
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
from scipy.io import mmread

from glia_obter import ROOT, OUT, GEO_FILES, checked
sys.path.insert(0, str(ROOT / 'scripts/fase4'))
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
    'GSM8815025': ('controle', 0), 'GSM8815026': ('anti_Prox1', 0),
    'GSM8815027': ('controle', 4), 'GSM8815028': ('controle', 4),
    'GSM8815029': ('anti_Prox1', 4),
    'GSM8809048': ('cKO', 0), 'GSM8809049': ('cKO', 4),
    'GSM8809050': ('controle', 0), 'GSM8809051': ('controle', 4)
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
            raise ValueError('Poço duplicado no mesmo arquivo')
        depth = np.zeros(len(cells))
        nfeat = np.zeros(len(cells), dtype=int)
        for row in stream:
            gene, values = row.split(',', 1)
            x = np.fromstring(values, sep=',')
            if len(x) != len(cells) or np.any(x < 0) or not np.isfinite(x).all():
                raise ValueError('TPM inválido')
            depth += x
            nfeat += x > 0
            if gene.split('_')[0] in GENES:
                symbol = gene.split('_')[0]
                if gene != f'{symbol}_{symbol}' or symbol in genes:
                    raise ValueError('Símbolo ambíguo')
                genes[symbol] = x
    return cells, genes, nfeat, depth


def whole(path):
    # Ler em memória só os membros necessários do TAR, sem extração no disco.
    with tarfile.open(path, mode='r|gz') as tf:
        for entry in tf:
            if entry.name.endswith('features.tsv.gz'):
                with gzip.open(io.BytesIO(tf.extractfile(entry).read()), 'rt') as f:
                    names = [line.split('\t')[1] for line in f]
            if entry.name.endswith('matrix.mtx.gz'):
                with gzip.open(io.BytesIO(tf.extractfile(entry).read()), 'rb') as f:
                    counts = mmread(f).tocsr()
    if len(names) != counts.shape[0] or np.any(counts.data < 0):
        raise ValueError('Matriz 10x inválida')
    mt = [i for i, name in enumerate(names) if name.lower().startswith('mt-')]
    if not mt or any(names.count(g) != 1 for g in GENES):
        raise ValueError('Anotação gênica incompatível')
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
            variants = {'principal': (depth > 0, 0), 'estrito': (nfeat >= 500, 1)}
            # Identificadores placa/poço são locais a cada GSM. Sinalizar possível reuso.
            for i, cell in enumerate(cells):
                if nfeat[i] >= 500:
                    duplicates.append((cell, nfeat[i], depth[i], *(genes[g][i] for g in sorted(genes))))
        else:
            genes, nfeat, mt = whole(checked(name))
            series = 'GSE290239'
            variants = {'principal': ((nfeat >= 100) & (mt <= .2), 0),
                        'estrito': ((nfeat >= 200) & (mt <= .1), 0)}
        print(sample, len(nfeat), flush=True)
        for filt, (keep, threshold) in variants.items():
            states = detect(genes, threshold)
            data = dict(serie=series, gsm=sample, grupo=group, dia=day, filtro=filt)
            qc.append(dict(**data, colunas=len(keep), retidas=int(keep.sum()),
                           genes_mediana=float(np.median(nfeat[keep])),
                           genes_painel=len(genes), genes_esperados=len(GENES)))
            masks = {'linhagem': keep} if series == 'GSE290470' else {
                'retina': keep, 'glia_putativa': keep & states['suporte']}
            for label, mask in masks.items():
                n = int(mask.sum())
                for key, positive in states.items():
                    k = int(np.sum(mask & positive))
                    rows.append(dict(**data, selecao=label, marcador=key, positivas=k,
                                     total=n, percentual=100 * k / n if n >= 20 else ''))
    if len(set(duplicates)) != len(duplicates):
        raise ValueError('Verificar poços potencialmente repetidos entre bibliotecas')
    save(OUT / 'prox1_qc.csv', qc)
    save(OUT / 'prox1_perfis.csv', rows)
    return rows


def interactions(rows):
    fields = ('serie', 'filtro', 'selecao', 'marcador')
    for key in sorted({tuple(r[k] for k in fields) for r in rows}):
        group = [r for r in rows if tuple(r[k] for k in fields) == key]
        def get(day, control):
            return [r['percentual'] for r in group
                    if r['dia'] == day and (r['grupo'] == 'controle') == control]
        a0, b0, a4, b4 = get(0, False), get(0, True), get(4, False), get(4, True)
        expected = 2 if key[0] == 'GSE290470' else 1
        if [len(a0), len(b0), len(a4), len(b4)] != [1, 1, 1, expected]:
            raise ValueError('Cobertura incompleta')
        eligible = all(r['percentual'] != '' for r in group)
        uninjured = a0[0] - b0[0] if eligible else ''
        injured = a4[0] - np.mean(b4) if eligible else ''
        yield dict(zip(fields, key), sem_lesao_pp=uninjured, com_lesao_pp=injured,
                   interacao_pp=injured-uninjured if eligible else '',
                   por_controle_d4_pp='|'.join(f'{a4[0]-x-uninjured:.6f}' for x in b4) if eligible else '')


def optomotry():
    """Usar somente células numéricas dos dados-fonte. Não contar linhas como animais."""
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
    row = dict(painel=panel, modelo='rd10' if panel == '7i' else 'Rp1',
               unidade_idade='dias' if panel == '7i' else 'meses', idade_inicial=age, idade_medida=time)
    for condition, col, (start, end), formula in zip(('controle', 'anti'), cols, bounds, cached):
        data = [values[col, i] for i in range(start, end+1) if (col, i) in values]
        row['linhas_' + condition] = len(data)
        row['media_' + condition] = np.mean(data) if data else ''
        if data and not np.isclose(np.mean(data), values[col, formula]):
            raise ValueError('Média e fórmula divergentes')
    row['diferenca'] = (row['media_anti'] - row['media_controle']
                        if min(row['linhas_anti'], row['linhas_controle']) else '')
    return row


if __name__ == '__main__':
    save(OUT / 'prox1_acuidade.csv', optomotry())
    save(OUT / 'prox1_interacoes.csv', interactions(profiles()))
