"""Leitura de matrizes públicas da extensão, sem transportar células para os resultados."""
import gzip
import os
import sys
import urllib.request
from pathlib import Path

import h5py
import numpy as np
from scipy.io import mmread
from scipy.sparse import csc_matrix

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/fase4"))
from rna import MARKERS, classify, cpm, digest, rows, save

CACHE = Path(os.getenv("RNA_EXT_CACHE", ROOT.parent / "scratch/rna_ext")).resolve()
MAN = ROOT / "manifests/fase5_ext"
OUT = ROOT / "resultados/fase5_ext/rna"


def inputs(fetch=False):
    """O manifesto congelado é a referência. Impedir troca automática de versões."""
    if CACHE.is_relative_to(ROOT):
        raise ValueError("O cache deve ficar fora do repositório")
    data = [r for r in rows(MAN / "rna_fontes.csv") if r["uso"] == "matriz"]
    if len(data) != 19 or len({r["arquivo"] for r in data}) != 19:
        raise ValueError("Inventário incompleto ou repetido")
    for record in data:
        path = CACHE / record["arquivo"]
        expected = int(record["bytes"])
        if not path.exists() and fetch:
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(path.suffix + ".part")
            with urllib.request.urlopen(record["url"], timeout=120) as response, part.open("wb") as stream:
                size = 0
                while buf := response.read(1024**2):
                    size += len(buf)
                    if size > expected:
                        raise ValueError(f"Excesso de bytes em {path.name}")
                    stream.write(buf)
            if size != expected or digest(part) != record["sha256"]:
                raise ValueError(f"Download divergente em {path.name}")
            part.replace(path)
        if path.stat().st_size != expected or digest(path) != record["sha256"]:
            raise ValueError(f"Arquivo divergente em {path.name}")
    return data


def qc_counts(matrix):
    if matrix.dtype.kind not in "ui" or matrix.nnz == 0 or matrix.data.min() <= 0:
        raise ValueError("Esperados UMI positivos inteiros nos elementos armazenados")
    if not matrix.has_canonical_format:
        raise ValueError("Entradas repetidas ou fora de ordem")
    matrix.check_format(full_check=True)


def read_hashing():
    """Inspecionar formato misto. Pré-filtro necessário de 500 genes antes da seleção de RNA."""
    base = CACHE / "GSE290344"
    with gzip.open(str(base) + "_features.tsv.gz", "rt") as stream:
        features = [r.rstrip().split("\t") for r in stream]
    tags = [r[1] for r in features if r[2] == "Antibody Capture"]
    check = {f"{name}.{i + 1}" for name, n in zip(("4.10", "B7", "E11", "G8"), (4, 3, 4, 3)) for i in range(n)}
    if set(tags) != check or len(tags) != 14 or any(r[2] != "Gene Expression" for r in features[:-14]):
        raise ValueError("Identidades HTO incompatíveis")
    with gzip.open(str(base) + "_barcodes.tsv.gz") as stream:
        codes = np.fromiter((r.strip() if len(r.strip()) == 18 and r.strip().endswith(b"-1")
                             else b"" for r in stream), dtype="S18")
    if np.any(codes == b"") or len(np.unique(codes)) != len(codes):
        raise ValueError("Códigos de barras inválidos ou repetidos")
    with gzip.open(str(base) + "_matrix.mtx.gz") as stream:
        data = mmread(stream)
    if data.shape != (len(features), len(codes)):
        raise ValueError("Dimensões incompatíveis")
    n = data.nnz
    data = data.tocsc()
    if data.nnz != n:
        raise ValueError("Entrada repetida")
    qc_counts(data)
    # Cada coluna excluída tem menos de 500 linhas não vazias inclusive HTO.
    small = data[:, np.diff(data.indptr) >= 500]
    del data
    return [r[1] for r in features[:-14]], small[:-14], len(codes), tags, small[-14:].toarray().T


def read_h5(name):
    """GSE337805, GSE246169 e GSE322628. Retirar ATAC antes do QC e dos denominadores."""
    with h5py.File(CACHE / name, "r") as f:
        m = f["matrix"]
        genes = m["features/name"].asstr()[:]
        keep = m["features/feature_type"].asstr()[:] == "Gene Expression"
        codes = m["barcodes"][:]
        x = csc_matrix((m["data"][:], m["indices"][:], m["indptr"][:]), shape=tuple(m["shape"][:]))
        if x.shape != (len(genes), len(codes)) or len(np.unique(codes)) != len(codes):
            raise ValueError("Códigos repetidos ou dimensões incompatíveis")
        qc_counts(x)
        return [g.upper() for g in genes[keep]], x[keep, :], len(codes)


def reduce_rna(genes, x, panel):
    if not set(panel).issubset(genes) or any(genes.count(g) != 1 for g in panel):
        raise ValueError("Símbolo repetido ou ausente. Verificar painel e sondas.")
    mt = [i for i, g in enumerate(genes) if g.startswith("MT-")]
    totals = np.asarray(x.sum(axis=0, dtype=np.int64)).ravel()
    mito = np.asarray(x[mt].sum(axis=0)).ravel() / np.maximum(1, totals)
    return x[[genes.index(g) for g in panel]].toarray().T, totals, np.diff(x.indptr), mito, len(mt)


def assignments(hto, strict):
    values = np.asarray(hto, dtype=np.int64)
    if values.ndim != 2 or values.shape[1] < 2 or np.any(values < 0):
        raise ValueError("Contagens HTO inválidas")
    second, first = np.sort(values, axis=1)[:, -2:].T
    factor, pct = (8, 75) if strict else (4, 60)
    ok = (first >= 30) & (first >= factor * second) & (100 * first >= pct * values.sum(axis=1))
    return np.where(ok, values.argmax(axis=1), -1)


def quality(detected, lib, mito, hashing, strict):
    if hashing:
        return (detected >= 500) & (detected <= 7000) & (lib < 30000) & (mito < 0.12)
    return (detected >= (500 if strict else 200)) & (mito <= (0.05 if strict else 0.10))
