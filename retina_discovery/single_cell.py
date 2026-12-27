"""D03. Public aggregate summaries only. The HTTP route never loads a cell matrix."""

import csv
import gzip
from hashlib import sha256
from io import BytesIO, StringIO
from os.path import abspath
from pathlib import Path
import re
from statistics import mean

import numpy as np

from retina_matrix.validation import check, digest, exact, number
from . import DATA, DOCS, ROOT, read
from .extract import GENES

TARGETS = {"rod": ("Gnat1", "Cnga1", "Pde6a"), "cone": ("Gnat2", "Cnga3", "Pde6c")}
LABELS = ("Nrl", "Nr2e3", "Gngt1", "Arr3", "Rxrg", "Opn1mw", "Opn1sw")
VARIANTS = ("primary", "strict", "assignment", "scaling")
GROUPS = {"rd10": (1, 2), "WT": (3, 4)}
SIZE = (26078, 35264)


def sources():
    record = read("d03_sources")
    for key, path in (("protocol", DOCS / "D03_PROTOCOL.md"),
                      ("question", DATA / "d03_question.json")):
        check(sha256(path.read_bytes()).hexdigest() == record[key + "_sha256"],
              "D03 protocol or question changed")
    check(record["series"] == "GSE183206" and record["scope"] == "exploratory",
          "Unknown D03 source")
    return record


def _bytes(path, record):
    check(not Path(abspath(path)).is_relative_to(ROOT), "Keep GEO inputs outside the repository")
    path = Path(path).resolve()
    check(not path.is_relative_to(ROOT), "Keep GEO inputs outside the repository")
    check(path.stat().st_size == record["bytes"], "Unexpected GEO release size")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == record["sha256"], "Unexpected GEO digest")
    return raw


def metadata(raw):
    rows = list(csv.reader(StringIO(gzip.decompress(raw).decode("utf-8-sig")), delimiter="\t"))

    def field(name):
        return [row[1:] for row in rows if row and row[0] == "!" + name]

    info = field("Sample_characteristics_ch1")
    check(field("Series_geo_accession") == [["GSE183206"]]
          and field("Series_pubmed_id") == [["35413909"]]
          and field("Sample_title") == [["rd10_m", "rd10_f", "wt_m", "wt_f"]]
          and field("Sample_geo_accession") == [[f"GSM555330{i}" for i in range(4, 8)]]
          and ["tissue: Retina"] * 4 in info and ["age: Postnatal day 21"] * 4 in info
          and ["genotype: rd10"] * 2 + ["genotype: wild type"] * 2 in info,
          "GEO sample design mismatch")
    tags = field("Sample_description")
    check(len(tags) == 1 and [re.findall(r'tag "_(\d+)"', v) for v in tags[0]]
          == [["1"], ["2"], ["3"], ["4"]], "GEO tag mismatch")


def animals(codes):
    check(len(set(codes)) == len(codes)
          and all(re.fullmatch("[ACGT]{16}-[1-4]", x) for x in codes),
          "Unexpected or duplicate barcode")
    tags = np.fromiter((int(x[-1]) for x in codes), dtype=int)
    check(set(tags) == {1, 2, 3, 4}, "Missing animal")
    return tags


def load(path, meta=None):
    """Authenticate external bytes before decoding. Verify HDF5 and GEO keys together."""
    import h5py
    from scipy.sparse import csc_matrix
    from scripts.phase5_ext.rna_matrices import qc_counts

    src = sources()
    meta = meta or Path(path).with_name(src["metadata"]["url"].split("/")[-1])
    metadata(_bytes(meta, src["metadata"]))
    with h5py.File(BytesIO(_bytes(path, src["matrix"])), "r") as handle:
        check(list(handle.attrs["library_ids"]) == [b"rd10_1_M", b"rd10_2_F", b"wt_3_M", b"wt_4_F"]
              and list(handle.attrs["condition"]) == [b"rd", b"rd", b"wt", b"wt"],
              "Matrix library order mismatch")
        m = handle["matrix"]
        names = list(m["features/name"].asstr()[:])
        ids = list(m["features/id"].asstr()[:])
        symbols = dict(zip(ids, names))
        tags = animals(m["barcodes"].asstr()[:])
        check(tuple(m["shape"][:]) == (len(names), len(tags)) == SIZE
              and len(ids) == len(symbols) == len(names)
              and list(m["features/feature_type"].asstr()[:]) == ["Gene Expression"] * len(ids)
              and all(symbols.get(k) == v for k, v in GENES.items()), "Matrix feature mismatch")
        values, indices, ptr = (m[key][:] for key in ("data", "indices", "indptr"))
        check(len(indices) == len(values) == ptr[-1] and len(ptr) == len(tags) + 1,
              "Matrix length mismatch")
        matrix = csc_matrix((values, indices, ptr), shape=SIZE)
        # This release stores rows out of order. Sort without combining any duplicates.
        matrix.sort_indices()
        qc_counts(matrix)
    return prepare(names, matrix, tags)


def prepare(names, matrix, tags):
    """Keep only the marker rows dense. Exclude all outcomes before any QC or voting."""
    check(matrix.shape == (len(names), len(tags)) and set(tags) == {1, 2, 3, 4},
          "Incomplete layout")
    required = (*GENES.values(), *LABELS)
    check(all(names.count(g) == 1 for g in required), "Absent or ambiguous marker")
    mt = np.array([s.lower().startswith("mt-") for s in names])
    check(mt.any(), "No mitochondrial genes")
    genes = {g: matrix[names.index(g)].toarray().ravel() for g in required}
    targets = np.stack([genes[g] for g in GENES.values()])
    lib = np.asarray(matrix.sum(axis=0, dtype=np.int64)).ravel()
    background = lib - targets.sum(axis=0, dtype=np.int64)
    detected = np.diff(matrix.indptr) - np.count_nonzero(targets, axis=0)
    mito = np.asarray(matrix[mt].sum(axis=0, dtype=np.int64)).ravel() / np.maximum(1, background)
    return dict(genes=genes, animals=tags, lib=lib, background=background, detected=detected, mito=mito)


def classify(genes, alternative=False):
    nrl, nr2, gng, arr, rxr, mw, sw = (genes[g] > 0 for g in LABELS)
    opsin = mw | sw
    rod = np.sum([nrl, nr2, gng], axis=0) >= 2
    cone = np.sum([arr, rxr, opsin], axis=0) >= 2
    # Exclude mixed candidates before applying the alternative rule.
    return dict(rod=rod & ~cone & (gng if alternative else True),
                cone=cone & ~rod & ((arr & opsin) if alternative else True), mixed=rod & cone)


def select(data, variant):
    from scripts.phase5_ext.rna_matrices import quality

    check(variant in VARIANTS, "Unknown D03 variant")
    qc = quality(data["detected"], data["background"], data["mito"], False, variant == "strict")
    labels = classify(data["genes"], variant == "assignment")
    masks = {k: x & qc for k, x in labels.items()}
    masks["unassigned"] = qc & ~np.logical_or.reduce(list(masks.values()))
    flow = {}
    for group, ids in GROUPS.items():
        part = np.isin(data["animals"], ids)
        flow[group] = dict(total=int(part.sum()), qc=int((part & qc).sum()),
                           **{k: int((v & part).sum()) for k, v in masks.items()})
    return masks, flow


def _direction(a, b):
    if a == 0 or b == 0:
        return "includes a tie"
    if a * b < 0:
        return "discordant"
    return "both negative" if a < 0 else "both positive"


def contrast(data, mask, genes, variant):
    """Pseudobulk within each mouse, then compare equal-weight mouse means."""
    pools = [mask & (data["animals"] == k) for k in (1, 2, 3, 4)]
    if min(int(p.sum()) for p in pools) < (50 if variant == "strict" else 20):
        return dict(status="below cell floor")
    totals = data["background" if variant == "scaling" else "lib"]
    counts = np.array([[data["genes"][g][p].sum(dtype=np.int64) for g in genes] for p in pools])
    denom = np.array([totals[p].sum(dtype=np.int64) for p in pools])
    if counts.min() <= 0 or denom.min() <= 0:
        return dict(status="zero pooled count")
    logs = np.log2(1e6 * counts / denom[:, None])
    effects = dict(zip(genes, (logs[:2].mean(axis=0) - logs[2:].mean(axis=0)).tolist()))
    scores = logs.mean(axis=1)
    return dict(status="available", genes=effects, delta=mean(effects.values()),
                sex_check=_direction(scores[0] - scores[2], scores[1] - scores[3]))


def difference(row):
    rod, cone = (row[k].get("delta") for k in TARGETS)
    return None if rod is None or cone is None else rod - cone


def sensitivity(variants):
    summary = {}
    for k in TARGETS:
        p = variants["primary"][k]
        omit = {g: mean(v for key, v in p["genes"].items() if key != g)
                for g in p.get("genes", {})}
        values = [variants[v][k].get("delta") for v in VARIANTS] + list(omit.values())
        complete = all(v is not None for v in values)
        stable = complete and ((min(values) > 0 and p["sex_check"] == "both positive")
                               or (max(values) < 0 and p["sex_check"] == "both negative"))
        summary[k] = dict(omit=omit, stable=stable, complete=complete)
    return summary


def analyze(data):
    variants = {}
    for v in VARIANTS:
        masks, flow = select(data, v)
        row = dict(flow=flow)
        for k, genes in TARGETS.items():
            row[k] = contrast(data, masks[k], genes, v)
        variants[v] = dict(row, rod_minus_cone=difference(row))
    return dict(study="D03", level="F2", clinical_n=0, eligible=False, scope="exploratory",
                source_sha256=digest(sources()), n_per_group=2, barcodes=len(data["animals"]),
                unit="log2 relative RNA, rd10 minus WT", variants=variants,
                sensitivity=sensitivity(variants))


def verify(result):
    """Check aggregate consistency. The history binds fields requiring a raw replay."""
    exact(result, "study level clinical_n eligible scope source_sha256 n_per_group barcodes unit variants sensitivity")
    check(result["study"] == "D03" and result["scope"] == "exploratory"
          and result["level"] == "F2" and result["clinical_n"] == 0 and result["eligible"] is False
          and result["n_per_group"] == 2 and result["barcodes"] == SIZE[1]
          and result["source_sha256"] == digest(sources()), "D03 evidence or source mismatch")
    variants = result["variants"]
    exact(variants, " ".join(VARIANTS))
    for v, row in variants.items():
        exact(row, "flow rod cone rod_minus_cone")
        exact(row["flow"], "rd10 WT")
        check(sum(x["total"] for x in row["flow"].values()) == SIZE[1], "Barcode count mismatch")
        for group, x in row["flow"].items():
            exact(x, "total qc rod cone mixed unassigned")
            base = variants["primary"]["flow"][group]
            check(all(type(i) is int and i >= 0 for i in x.values())
                  and x["qc"] == sum(x[t] for t in ("rod", "cone", "mixed", "unassigned"))
                  and x["qc"] <= base["qc"] <= base["total"] == x["total"]
                  and all(x[t] <= base[t] for t in ("rod", "cone", "mixed"))
                  and (v == "strict" or x["qc"] == base["qc"])
                  and (v != "scaling" or x == base), "Inconsistent capture flow")
        for k, genes in TARGETS.items():
            estimate = row[k]
            if estimate["status"] in ("below cell floor", "zero pooled count"):
                exact(estimate, "status")
                continue
            exact(estimate, "status genes delta sex_check")
            exact(estimate["genes"], " ".join(genes))
            check(estimate["status"] == "available"
                  and estimate["sex_check"] in ("both positive", "both negative", "includes a tie", "discordant")
                  and all(number(e) for e in estimate["genes"].values())
                  and estimate["delta"] == mean(estimate["genes"].values())
                  and all(x[k] >= 2 * (50 if v == "strict" else 20) for x in row["flow"].values()),
                  "Invalid D03 effect")
        check(row["rod_minus_cone"] == difference(row), "Invalid D03 difference")
    check(digest(result["sensitivity"]) == digest(sensitivity(variants)), "Invalid direction check")
