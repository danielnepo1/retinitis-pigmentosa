"""D03-E3. Independently replay E2 with sparse matrices, then restrict alternate cone labels."""

import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.sparse import csc_matrix

DATA = Path(__file__).resolve().parents[1] / "manifests/discovery"
RECEIPTS = {
    "d03_sources.json": "69560564ec5df9eba484ac518d91f6d4512f8ed8e6251744a359d7fc7a0b7ed9",
    "cycle3/singlecell_protocol.json": "a46cf822d5e2663dbf33ef1dbff3753d80459901bf23be9e870c2815212f9245",
    "cycle3/singlecell.json": "499f29e4299025e4c3ffb4804a80b80486a78a6c9e502a8c77eeb7eac6a911d2",
    "cycle3/discordance_protocol.json": "79be4562e7efe7c937c8a12899e7776248bc06a6b61a478db63dc7a8d6b13604",
}
PANELS = {"rod": ("Gnat1", "Cnga1", "Pde6a"), "cone": ("Gnat2", "Cnga3", "Pde6c")}
GROUPS = {"rd10": [1, 2], "WT": [3, 4]}


def verify(ok, reason):
    if not ok:
        raise ValueError(reason)


def authenticate(path, sha):
    with path.open("rb") as stream:
        verify(hashlib.file_digest(stream, "sha256").hexdigest() == sha, "Input checksum mismatch")


def load(matrix, expected):
    names = matrix["features/name"].asstr()[:]
    ids = matrix["features/id"].asstr()[:]
    rows = {}
    for gene, accession in expected.items():
        (index,) = np.flatnonzero(names == gene)
        verify(ids[index] == accession, f"Unexpected ID for {gene}")
        rows[gene] = index
    libs = np.array([int(b.split(b"-")[1]) for b in matrix["barcodes"][:]])
    verify(set(libs) == {1, 2, 3, 4}, "Unexpected library tags")
    x = csc_matrix((matrix["data"][:], matrix["indices"][:], matrix["indptr"][:]),
                   shape=(len(names), len(libs)))
    x.check_format(full_check=True)
    x.sort_indices()
    verify(x.has_canonical_format and np.all(x.data > 0), "Invalid counts or duplicate entries")
    masks = np.array([g.lower().startswith("mt-") for g in names])
    mt = np.asarray(x[masks, :].sum(axis=0)).ravel()
    all_umi = np.asarray(x.sum(axis=0)).ravel()
    other = np.ones(len(names), dtype=bool)
    other[[rows[g] for genes in PANELS.values() for g in genes]] = False
    subset = x[other, :]
    qc = (subset.getnnz(axis=0) >= 200) & (10 * mt <= np.asarray(subset.sum(axis=0)).ravel())
    signals = dict(zip(rows, x[list(rows.values()), :].toarray(), strict=True))
    return libs, qc, all_umi, signals


def assign(rod, cone, qc):
    return {"rod": rod & ~cone & qc, "cone": cone & ~rod & qc, "mixed": rod & cone & qc,
            "unassigned": ~(rod | cone) & qc}


def labels(qc, hit):
    def pair(a, b, c):
        return (a & b) | (a & c) | (b & c)

    primary = assign(pair(hit["Gngt1"], hit["Nrl"], hit["Nr2e3"]),
                     pair(hit["Rxrg"], hit["Arr3"], hit["Opn1mw"] | hit["Opn1sw"]), qc)
    alternate = assign(hit["Nrl"] & hit["Nr2e3"],
                       pair(hit["Cngb3"], hit["Gngt2"], hit["Pde6h"]), qc)
    return primary, alternate


def restrict(primary, alternate):
    candidate = alternate["cone"]
    return {
        "without_primary_rods": candidate & ~primary["rod"],
        "without_primary_rods_or_mixed": candidate & ~(primary["rod"] | primary["mixed"]),
    }


def summary(mask, genes, libs, denominators, signals):
    selectors = np.array([mask & (libs == i) for i in range(1, 5)], dtype=np.int64)
    counts = selectors @ np.column_stack([signals[g] for g in genes])
    total = selectors @ denominators
    number = selectors.sum(axis=1)
    covered = (number >= 20) & np.all(counts > 0, axis=1)
    result = {
        "retained": {group: int(number[start:start+2].sum()) for group, start in (("rd10", 0), ("WT", 2))},
        "covered": {group: int(covered[start:start+2].sum()) for group, start in (("rd10", 0), ("WT", 2))},
    }
    if not covered.all():
        status = "below cell floor" if min(number) < 20 else "zero pooled count"
        return dict(result, status=status, delta=None, S=None, genes=None)
    verify(np.all(total > 0), "Nonpositive denominator")
    log_cpm = np.log2(counts * 1e6 / total[:, None])
    shift = log_cpm[:2].mean(axis=0) - log_cpm[2:].mean(axis=0)
    return dict(result, status="available", delta=float(shift.mean()),
                S=float(shift[0] - shift[1:].mean()), genes=dict(zip(genes, shift.tolist(), strict=True)))


def difference(rod, cone):
    return None if rod is None or cone is None else rod - cone


def analyze(libs, qc, denominator, signals, parent):
    hit = {gene: values > 0 for gene, values in signals.items()}
    p, a = labels(qc, hit)
    context = qc & hit["Glul"] & hit["Rlbp1"] & hit["Slc1a3"]
    for group, ids in GROUPS.items():
        pick = np.isin(libs, ids) & context
        ref = parent["context"][group]
        observed = {
            "total": int(pick.sum()),
            "libraries_at_floor": sum(int((pick & (libs == i)).sum()) >= 20 for i in ids),
            "primary_overlap": {k: int((pick & p[k]).sum()) for k in PANELS},
            "detected": {g: int(hit[g][pick].sum()) for g in ref["detected"]},
        }
        verify(ref == observed, "E2 context mismatch")
    errors, scores = [], {}
    for name, masks in (("primary", p), ("alternate", a), ("agreement", {k: p[k] & a[k] for k in PANELS})):
        ref = parent["variants"][name]
        row = scores[name] = {}
        for k, genes in PANELS.items():
            r = row[k] = summary(masks[k], genes, libs, denominator, signals)
            verify(r["retained"] == {g: ref["flow"][g][k] for g in GROUPS}, "E2 count discrepancy")
            verify(r["covered"] == ref[k]["covered"] and r["status"] == ref[k]["status"], "E2 coverage")
            errors.extend(abs(ref[k][key] - r[key]) for key in ("delta", "S"))
            errors.extend(abs(ref[k]["genes"][g] - r["genes"][g]) for g in genes)
        row["rod_minus_cone"] = difference(row["rod"]["delta"], row["cone"]["delta"])
        errors.append(abs(row["rod_minus_cone"] - ref["rod_minus_cone"]))
    verify(max(errors) <= 1e-12, "E2 numerical discrepancy")
    cross = {}
    for group, ids in GROUPS.items():
        pick = np.isin(libs, ids) & a["cone"]
        cross[group] = {k: int(mask[pick].sum()) for k, mask in p.items()}
        verify(sum(cross[group].values()) == int(pick.sum()), "Primary labels do not partition alternate cones")
    for name, retained in restrict(p, a).items():
        rod = scores["alternate"]["rod"]
        cone = summary(retained, PANELS["cone"], libs, denominator, signals)
        scores[name] = dict(rod=rod, cone=cone, rod_minus_cone=difference(rod["delta"], cone["delta"]))
    return dict(replay_max_error=max(errors), context_matches=True, primary_among_alternate_cones=cross,
                variants=scores)


def run(directory):
    for filename, sha in RECEIPTS.items():
        authenticate(DATA / filename, sha)
    parent = json.loads((DATA / "cycle3/singlecell.json").read_text())
    sources = json.loads((DATA / "d03_sources.json").read_text())
    paths = {}
    for key in ("metadata", "matrix"):
        paths[key] = directory / Path(sources[key]["url"]).name
        authenticate(paths[key], sources[key]["sha256"])
    with h5py.File(paths["matrix"], "r") as h5:
        verify(list(h5.attrs["library_ids"]) == [b"rd10_1_M", b"rd10_2_F", b"wt_3_M", b"wt_4_F"],
               "Unexpected library order")
        result = analyze(*load(h5["matrix"], parent["feature_ids"]), parent)
    return dict(id="D03-E3", version=1, date_utc="2026-12-28", level="F2", clinical_n=0, eligible=False,
                scope="post_hoc", base=parent["base"], inputs_sha256=parent["input_sha256"],
                receipts_sha256=RECEIPTS, unit=parent["unit"], correction="BLOCKED", **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(run(parser.parse_args().directory), indent=2, sort_keys=True, allow_nan=False))
