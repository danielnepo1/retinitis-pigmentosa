"""Validate local, sealed pre-aggregation bundles before any ambient fit."""

import csv
from dataclasses import dataclass
import gzip
import hashlib
from pathlib import Path
import re

import numpy as np
from scipy import io, sparse

from .c4_common import G4, MARKERS, TARGETS, fields, is_digest, locked, require, sealed

SCHEMA = G4["input"]
IDS = locked("cycle3/singlecell.json",
             "499f29e4299025e4c3ffb4804a80b80486a78a6c9e502a8c77eeb7eac6a911d2")["feature_ids"]
BARCODE = re.compile("[ACGT]{16}-1")


@dataclass
class Library:
    features: tuple
    called: sparse.csc_matrix
    uncalled: sparse.csc_matrix
    blanks: sparse.csc_matrix | None
    labels: list | None


def identities(series):
    if series == "GSE183206":
        return G4["libraries"]
    require(series == "F1", "SERIES")
    return [dict(row, library_id=f"F1-{i}", gsm=f"F1-S{i}", srx=f"F1-X{i}")
            for i, row in enumerate(G4["libraries"], 1)]


def _paths(library, stem, fmt):
    prefix = f"{library}/{stem}"
    if fmt == "h5":
        return [prefix + ".h5"]
    return [prefix + "/" + name + (".gz" if fmt == "mtx.gz" else "")
            for name in ("matrix.mtx", "features.tsv", "barcodes.tsv")]


def _inventory(root, meta):
    fields(meta, SCHEMA["fields"])
    libs = identities(meta["series"])
    require(meta["libraries"] == libs and all(type(x["tag"]) is int for x in meta["libraries"]),
            "LIBRARY_OR_PAIRING")
    require(meta["design"] == G4["design"] and is_digest(meta["reference_sha256"]), "DESIGN")
    fmt, files = meta["format"], meta["files"]
    require(fmt in SCHEMA["formats"] and isinstance(files, dict), "FORMAT")
    required = {"aggr.csv", "barcodes.csv"}
    optional = {"labels.csv"}
    for lib in libs:
        for stem in SCHEMA["required_matrices"]:
            required.update(_paths(lib["library_id"], stem, fmt))
        optional.update(_paths(lib["library_id"], SCHEMA["optional_matrix"], fmt))
    require(required <= files.keys() <= required | optional, "FILE_INVENTORY")
    for name, expected in files.items():
        path = root / name
        require(path.resolve() == path and path.is_file(), "MISSING_OR_LINKED_FILE")
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == expected, "CHECKSUM")
    return libs


def _csv(root, name):
    with (root / name).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = SCHEMA[name]
        require(next(reader, None) == header, "CSV_HEADER")
        for row in reader:
            require(len(row) == len(header), "CSV_WIDTH")
            yield row


def _joins(root, libs, files):
    ids = {row["library_id"]: str(row["tag"]) for row in libs}
    require(list(_csv(root, "aggr.csv")) == [[key, key + "/molecule_info.h5"] for key in ids],
            "AGGR_ORDER")
    joins = {key: {} for key in ids}
    combined = set()
    for key, barcode, target in _csv(root, "barcodes.csv"):
        require(key in ids and BARCODE.fullmatch(barcode) and barcode not in joins[key]
                and target == barcode[:-1] + ids[key] and target not in combined, "BARCODE_MAP")
        combined.add(target)
        joins[key][barcode] = target
    labels = None
    if "labels.csv" in files:
        labels = {}
        for barcode, kind, positive, basis in _csv(root, "labels.csv"):
            require(basis == "orthogonal", "CIRCULAR_LABEL")
            require(barcode not in labels and kind in ("rod", "cone", "other", "doublet")
                    and positive in ("0", "1") and (positive == "0" or kind in ("rod", "cone")),
                    "LABEL_SCHEMA")
            labels[barcode] = (kind, positive == "1")
        require(labels.keys() == combined, "LABEL_MAP")
    return joins, labels


def _values(data):
    # Bound the sum over the whole sparse matrix below signed int64.
    require(data.dtype.kind in "iu" and data.ndim == 1 and len(data)
            and data.min() > 0 and int(data.max()) * len(data) < 2**63, "UMI_COUNTS")
    return data.astype(np.int64, copy=False)


def _h5(path):
    import h5py

    with h5py.File(path, "r") as h:
        def child(parent, key):
            require(isinstance(parent, h5py.Group)
                    and isinstance(parent.get(key, getlink=True), h5py.HardLink), "H5_LINK")
            return parent[key]

        matrix = child(h, "matrix")
        features = child(matrix, "features")

        def vector(parent, key, strings=False):
            item = child(parent, key)
            require(isinstance(item, h5py.Dataset) and item.ndim == 1 and not item.is_virtual
                    and not item.external, "H5_DATASET")
            if strings:
                return item.asstr()[:].tolist()
            require(item.dtype.kind in "iu", "H5_INTEGER")
            return item[:]

        attrs = [vector(features, k, True) for k in ("id", "name", "feature_type")]
        rows = tuple(zip(*attrs, strict=True))
        barcodes = vector(matrix, "barcodes", True)
        shape = (len(rows), len(barcodes))
        require(tuple(vector(matrix, "shape")) == shape, "DIMENSIONS")
        values = _values(vector(matrix, "data"))
        idx = vector(matrix, "indices")
        ptr = vector(matrix, "indptr")
        require(len(ptr) == shape[1]+1 and ptr[0] == 0 and ptr[-1] == len(values) == len(idx)
                and (ptr[1:] >= ptr[:-1]).all() and idx.min() >= 0 and idx.max() < shape[0],
                "CSC_SCHEMA")
        return rows, barcodes, sparse.csc_matrix((values, idx, ptr), shape=shape)


def _mtx(matrix, features, barcodes):
    opener = gzip.open if matrix.suffix == ".gz" else open
    with opener(matrix, "rb") as stream:
        require(stream.readline().lower().split() ==
                b"%%matrixmarket matrix coordinate integer general".split(), "MTX_HEADER")
        stream.seek(0)
        coords = io.mmread(stream)
    with opener(features, "rt", encoding="utf-8") as stream:
        rows = tuple(tuple(row) for row in csv.reader(stream, delimiter="\t"))
    with opener(barcodes, "rt", encoding="utf-8") as stream:
        keys = stream.read().splitlines()
    coords.data = _values(coords.data)
    counts = coords.tocsc()
    require(counts.nnz == coords.nnz, "DUPLICATE_COORDINATE")
    return rows, keys, counts


def _matrix(root, key, stem, fmt):
    paths = [root / name for name in _paths(key, stem, fmt)]
    rows, keys, counts = _h5(*paths) if fmt == "h5" else _mtx(*paths)
    counts.sort_indices()
    require(counts.has_canonical_format, "DUPLICATE_COORDINATE")
    require(counts.shape == (len(rows), len(keys)) and all(len(r) == 3 and r[0] and r[1]
            and r[2] == "Gene Expression" for r in rows), "FEATURE_SCHEMA")
    require(len(keys) == len(set(keys)) and all(BARCODE.fullmatch(x) for x in keys), "BARCODE_SCHEMA")
    return rows, keys, counts


def _symbols(rows):
    ids, names, _ = zip(*rows)
    require(len(set(ids)) == len(rows) and any(g.lower().startswith("mt-") for g in names),
            "FEATURE_SCHEMA")
    for g in MARKERS.union(TARGETS):
        require(names.count(g) == 1 and ids[names.index(g)] == IDS[g], "FEATURE_ID")
    return names


def load(directory, expected_sha256):
    """Reject a bad last library before returning any library to the estimator."""
    root = Path(directory).resolve()
    meta = sealed((root / "input.json").read_bytes(), expected_sha256)
    libs = _inventory(root, meta)
    joins, labels = _joins(root, libs, meta["files"])
    common = None
    validated = []
    for info in libs:
        key, fmt = info["library_id"], meta["format"]
        raw, filtered = SCHEMA["required_matrices"]
        rows, raw_keys, counts = _matrix(root, key, raw, fmt)
        if common is None:
            common = rows
            names = _symbols(rows)
        features, keys, called = _matrix(root, key, filtered, fmt)
        require(common == rows == features, "FEATURE_MISMATCH")
        require(set(keys) == joins[key].keys(), "BARCODE_MAP")
        index = {b: i for i, b in enumerate(raw_keys)}
        require(all(b in index for b in keys), "RAW_BARCODE")
        selected = [index[b] for b in keys]
        require((counts[:, selected] != called).nnz == 0, "RAW_FILTERED_COUNTS")
        require(len(index) > len(keys), "NO_UNCALLED")
        keep = np.ones(len(index), dtype=bool)
        keep[selected] = False
        other = np.array([g not in TARGETS for g in names])
        uncalled = counts[:, keep][other]
        del counts, index, raw_keys
        blanks = None
        stem = SCHEMA["optional_matrix"]
        paths = _paths(key, stem, fmt)
        if any(name in meta["files"] for name in paths):
            require(all(name in meta["files"] for name in paths), "BLANK_INCOMPLETE")
            features, _, blank = _matrix(root, key, stem, fmt)
            require(features == rows, "FEATURE_MISMATCH")
            blanks = blank[other]
        annotations = [labels[joins[key][b]] for b in keys] if labels is not None else None
        validated.append(Library(names, called, uncalled, blanks, annotations))
    return meta["series"], validated
