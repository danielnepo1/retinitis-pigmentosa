"""Leitor seletivo do Seurat depositado em 10.6084/m9.figshare.26240633.v5.

Somente o formato XDR desta revisão, conferida por hash. Lê 'counts' e o
metadado publicado sem executar ou carregar código R. Descarta o espaço
normalizado e as reduções. O conteúdo descompactado tem vários GB.
"""
import gzip
import io
import struct
import numpy as np
from glia_obter import checked, RDS

FILTERED = {'control': [5392, 9084, 7117, 9243], 'RPGR': [9752, 7677, 5991, 10845]}
DAYS = (40, 90, 150, 200)
SAMPLES = {f'{group}-D{day}': n for group, numbers in FILTERED.items()
           for day, n in zip(DAYS, numbers)}
NCELL = sum(SAMPLES.values())
GENES = 31815
NONZERO = 226382241


def expect(observed, expected, field):
    if observed != expected:
        raise ValueError(f'Objeto RPGR incompatível em {field}')


def number(stream):
    return struct.unpack('>I', stream.read(4))[0]


def vector(stream, kind, length):
    expect(number(stream), kind, 'tipo de vetor')
    expect(number(stream), length, 'comprimento do vetor')
    if kind == 16:
        entries = []
        for _ in range(length):
            expect(number(stream) & 255, 9, 'string XDR')
            size = number(stream)
            if size > 2048:
                raise ValueError('String ausente ou excessiva')
            entries.append(stream.read(size).decode('utf-8'))
        return np.array(entries)
    dtype = np.dtype('>f8' if kind == 14 else '>i4')
    return np.frombuffer(stream.read(length * dtype.itemsize), dtype=dtype, count=length)


def slot(stream, name):
    expect(number(stream), 1026, 'par de atributos')
    expect(number(stream), 1, 'símbolo')
    expect(number(stream) & 255, 9, 'nome')
    expect(number(stream), len(name), 'tamanho do nome')
    expect(stream.read(len(name)), name.encode(), name)


def metadata(stream, barcodes):
    # Atributo exclusivo do objeto Seurat neste depósito após as matrizes transformadas.
    marker = b'\x00\x00\x00\x09meta.data'
    overlap = b''
    while block := stream.read(4_000_000):
        data = overlap + block
        pos = data.find(marker)
        if pos != -1:
            buf = io.BytesIO(data[pos + len(marker):] + stream.read(9_000_000))
            break
        overlap = data[-len(marker):]
    else:
        raise ValueError('Metadados ausentes')
    expect((number(buf), number(buf)), (0x313, 9), 'data.frame')
    groups = vector(buf, 16, NCELL)
    counts = vector(buf, 14, NCELL)
    detected = vector(buf, 13, NCELL)
    mt = vector(buf, 14, NCELL)
    singlet = vector(buf, 16, NCELL)
    days = vector(buf, 16, NCELL)
    groups_short = vector(buf, 16, NCELL)
    clusters = vector(buf, 0x30D, NCELL)
    slot(buf, 'levels')
    levels = vector(buf, 16, 12)
    expect((number(buf), number(buf)), (1026, 0x9ff), 'atributo factor')
    expect(vector(buf, 16, 1).tolist(), ['factor'], 'factor')
    expect(number(buf), 254, 'fim de atributos')
    annotation = vector(buf, 16, NCELL)
    expect((number(buf), number(buf)), (1026, 0x14ff), 'nomes')
    expect(vector(buf, 16, 9).tolist(),
           'orig.ident nCount_RNA nFeature_RNA percent.mt doublet_info time Ct seurat_clusters ano'.split(),
           'dicionário')
    expect((number(buf), number(buf)), (1026, 0x15ff), 'nomes de linha')
    expect(np.array_equal(vector(buf, 16, NCELL), barcodes), True, 'barcode/ordem')
    expect(set(singlet), {'Singlet'}, 'remoção de doublets')
    expect(np.all((mt >= 0) & (mt < 10) & (detected > 500) & (detected < 8000)), True, 'QC')
    expect(all(f'{g}-{d}' == name for g, d, name in zip(groups_short, days, groups)), True, 'grupos')
    expect(dict(zip(*np.unique(groups, return_counts=True))), SAMPLES, 'Tabela 2')
    expect(len(set(barcodes)), NCELL, 'barcodes únicos')
    expect(np.all((clusters >= 1) & (clusters <= len(levels))), True, 'clusters')
    return groups, counts, detected, annotation


def subset_counts(stream, indices, pointers, features, targets, end):
    """Agrega a biblioteca inteira, mas retém apenas genes pré-especificados."""
    expect((number(stream), number(stream)), (14, NONZERO), 'valores da dgCMatrix')
    selected = [i for i, name in enumerate(features) if name in targets]
    lookup = np.full(len(features), -1, dtype=np.int32)
    lookup[selected] = np.arange(len(selected))
    output = np.zeros((end, len(selected)), dtype=np.int64)
    library = np.zeros(end, dtype=np.int64)
    for first in range(0, end, 1000):
        last = min(first + 1000, end)
        pos = pointers[first:last + 1]
        rows = indices[pos[0]:pos[-1]]
        values = np.frombuffer(stream.read(len(rows) * 8), dtype='>f8', count=len(rows))
        if not np.all((values > 0) & (values == np.floor(values)) & np.isfinite(values)):
            raise ValueError('Contagens inválidas')
        if rows.min() < 0 or rows.max() >= len(lookup):
            raise ValueError('Índice de gene fora da matriz')
        ordered = np.diff(rows) > 0
        ordered[pos[1:-1] - pos[0] - 1] = True
        if not ordered.all():
            raise ValueError('Duplicata ou coordenadas não ordenadas')
        library[first:last] = np.add.reduceat(values, pos[:-1] - pos[0])
        target_rows = lookup[rows]
        hits = np.flatnonzero(target_rows >= 0)
        cell_index = first + np.searchsorted(pos[1:] - pos[0], hits, side='right')
        output[cell_index, target_rows[hits]] = values[hits]
    stream.seek(int(NONZERO - pointers[end]) * 8, 1)
    return output, features[selected], library


def read(targets, pilot=False):
    with gzip.open(checked(RDS), 'rb') as stream:
        header = stream.read(104)
        if not (header.startswith(b'X\n') and b'assays' in header and b'counts' in header
                and header.endswith(b'\x01i')):
            raise ValueError('Assay counts indisponível')
        indices = vector(stream, 13, NONZERO)
        slot(stream, 'p')
        pointers = vector(stream, 13, NCELL + 1)
        expect((pointers[0], pointers[-1], np.all(np.diff(pointers) > 0)), (0, NONZERO, True), 'colunas')
        slot(stream, 'Dim')
        expect(vector(stream, 13, 2).tolist(), [GENES, NCELL], 'dimensões')
        slot(stream, 'Dimnames')
        expect((number(stream), number(stream)), (19, 2), 'Dimnames')
        names = vector(stream, 16, GENES)
        barcodes = vector(stream, 16, NCELL)
        expect(len(set(names)), len(names), 'nomes de genes únicos')
        slot(stream, 'x')
        end = 1000 if pilot else NCELL
        sub, genes, library = subset_counts(stream, indices, pointers, names, targets, end)
        del indices
        groups, counts, detected, annotation = metadata(stream, barcodes)
        expect(np.array_equal(counts[:end], library), True, 'UMI por célula')
        expect(np.array_equal(detected, np.diff(pointers)), True, 'genes por célula')
        return sub, genes, library, groups[:end], annotation[:end]
