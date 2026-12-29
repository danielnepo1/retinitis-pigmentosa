"""Independent D03 replay and exploratory label sensitivity on external GEO files."""

import argparse
import csv
import gzip
import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/discovery"
LOCK = DATA / "cycle3/singlecell_protocol.json"
LOCK_SHA = "a46cf822d5e2663dbf33ef1dbff3753d80459901bf23be9e870c2815212f9245"
PLAN = json.loads(LOCK.read_text())
CLASSES = PLAN["genes"]
GROUPS = {"rd10": (1, 2), "WT": (3, 4)}
MARKERS = {"rod": ["Nrl", "Nr2e3", "Gngt1"], "cone": ["Arr3", "Rxrg", "Opn1mw", "Opn1sw"]}
FEATURES = {
    "Gnat1": "34837", "Cnga1": "67220", "Pde6a": "24575",
    "Gnat2": "09108", "Cnga3": "26114", "Pde6c": "24992",
    "Nrl": "40632", "Nr2e3": "32292", "Gngt1": "29663",
    "Arr3": "60890", "Rxrg": "15843", "Opn1mw": "31394", "Opn1sw": "58831",
    "Gngt2": "38811", "Pde6h": "64330", "Cngb3": "56494",
    "Glul": "26473", "Rlbp1": "39194", "Slc1a3": "05360"
}
IDS = {symbol: "ENSMUSG000000" + suffix for symbol, suffix in FEATURES.items()}
OUTCOMES = CLASSES["rod"] + CLASSES["cone"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_metadata(path, attrs):
    with gzip.open(path, "rt") as stream:
        records = list(csv.reader(stream, delimiter="\t"))
    expected = {
        "!Series_geo_accession": ["GSE183206"],
        "!Sample_title": ["rd10_m", "rd10_f", "wt_m", "wt_f"],
        "!Sample_geo_accession": [f"GSM555330{i}" for i in range(4, 8)],
        "!Sample_description": [
            f'Barcodes originating from this sample end with the tag "_{i}" in aggr_filtered_counts_matrix.h5'
            for i in range(1, 5)
        ],
        "!Sample_organism_ch1": ["Mus musculus"] * 4,
        "!Sample_source_name_ch1": ["Retina"] * 4
    }
    for key, row in expected.items():
        require([r[1:] for r in records if r and r[0] == key] == [row], f"Unexpected {key}")
    for row in [["age: Postnatal day 21"] * 4, ["genotype: rd10"] * 2 + ["genotype: wild type"] * 2]:
        require(records.count(["!Sample_characteristics_ch1", *row]) == 1, "Age or genotype mismatch")
    require(list(attrs["library_ids"]) == [b"rd10_1_M", b"rd10_2_F", b"wt_3_M", b"wt_4_F"],
            "GEO and aggregate assignments disagree")
    require(list(attrs["condition"]) == [b"rd", b"rd", b"wt", b"wt"], "Genotype mismatch")
    require(list(attrs["original_gem_groups"]) == [1] * 4, "Unexpected original groups")


def tags(barcodes):
    require(len(set(barcodes)) == len(barcodes), "Repeated barcode")
    require(all(re.fullmatch(rb"[ACGT]{16}-[1-4]", b) for b in barcodes), "Unexpected barcode format")
    lib = np.array([int(b[-1:]) for b in barcodes])
    require(set(lib) == {1, 2, 3, 4}, "Incomplete library coverage")
    return lib


def project(matrix):
    """Use integer scatter sums in bounded blocks, without assuming sorted input."""
    features = matrix["features"]
    names = features["name"].asstr()[:]
    ids = features["id"].asstr()[:]
    n, size = map(int, matrix["shape"][:])
    require(len(names) == len(ids) == n and len(matrix["barcodes"]) == size, "Bad dimensions")
    require(np.all(features["feature_type"][:] == b"Gene Expression"), "Non-expression feature")
    idx = {}
    for symbol, ensembl in IDS.items():
        row = np.flatnonzero(names == symbol)
        require(len(row) == 1 and np.array_equal(row, np.flatnonzero(ids == ensembl)),
                f"Unexpected identity for {symbol}")
        idx[symbol] = row[0]
    mt = np.array([g.lower().startswith("mt-") for g in names])
    require(mt.any(), "Missing mitochondrial features")
    ptr = matrix["indptr"][:]
    require(len(ptr) == size + 1 and ptr[0] == 0 and np.all(np.diff(ptr) >= 0)
            and ptr[-1] == len(matrix["indices"]) == len(matrix["data"]), "Malformed sparse pointers")
    selected = np.full(n, -1)
    selected[list(idx.values())] = np.arange(len(idx))
    rows = np.zeros((len(idx), size), dtype=np.int64)
    total = np.zeros(size, dtype=np.int64)
    mito = np.zeros_like(total)
    for start in range(0, size, 1024):
        end = min(start + 1024, size)
        sl = slice(ptr[start], ptr[end])
        feature, value = matrix["indices"][sl], matrix["data"][sl]
        require(value.dtype.kind in "iu" and (value > 0).all(), "Invalid UMI counts")
        require(((feature >= 0) & (feature < n)).all(), "Out-of-range feature")
        col = np.repeat(np.arange(start, end), np.diff(ptr[start:end+1]))
        require(np.all(np.diff(np.sort(n * col + feature)) != 0), "Duplicate sparse entry")
        np.add.at(total, col, value)
        np.add.at(mito, col, mt[feature] * value)
        keep = selected[feature] >= 0
        rows[selected[feature[keep]], col[keep]] = value[keep]
    signals = dict(zip(idx, rows))
    other = total - sum(signals[g] for g in OUTCOMES)
    detected = np.diff(ptr) - sum(signals[g] > 0 for g in OUTCOMES)
    return signals, total, other, detected, mito


def select(signals, other, detected, mito, variant):
    hit = {g: v > 0 for g, v in signals.items() if g not in OUTCOMES}
    strict = variant == "strict"
    qc = (detected >= (500 if strict else 200)) & (mito * (20 if strict else 10) <= other)
    opsin = hit["Opn1mw"] | hit["Opn1sw"]
    r = sum(hit[g] for g in MARKERS["rod"])
    c = sum([hit["Arr3"], hit["Rxrg"], opsin])
    primary = {"rod": r >= 2, "cone": c >= 2}
    other_labels = {k: sum(hit[g] for g in PLAN["alternate"][k]) >= PLAN["alternate"]["votes_required"]
                    for k in CLASSES}
    mixed = primary["rod"] & primary["cone"]
    mixed_alt = other_labels["rod"] & other_labels["cone"]
    use = primary
    if variant == "alternate":
        use, mixed = other_labels, mixed_alt
    elif variant == "agreement":
        use = {k: primary[k] & other_labels[k] for k in CLASSES}
        mixed = mixed | mixed_alt
    elif variant == "assignment":
        use = {"rod": primary["rod"] & hit["Gngt1"], "cone": primary["cone"] & hit["Arr3"] & opsin}
    elif variant == "veto":
        use = {"rod": primary["rod"] & (c == 0), "cone": primary["cone"] & (r == 0)}
    else:
        require(variant in ("primary", "scaling", "strict"), "Unknown variant")
    chosen = {k: qc & use[k] & ~mixed for k in CLASSES}
    return dict(qc=qc, mixed=qc & mixed, **chosen,
                unassigned=qc & ~(chosen["rod"] | chosen["cone"] | mixed))


def estimate(counts, genes, floor):
    """Each row is (captures, denominator, Gnat, Cnga, Pde6) for one mouse."""
    require(len(counts) == 4, "Expected all four libraries")
    passed = [row[0] >= floor and min(row[2:]) > 0 for row in counts]
    covered = {group: sum(passed[i-1] for i in libs) for group, libs in GROUPS.items()}
    if not all(passed):
        reason = "below cell floor" if min(row[0] for row in counts) < floor else "zero pooled count"
        return dict(status=reason, covered=covered, delta=None, S=None, genes=None, sex_check=None)
    require(all(row[1] > 0 for row in counts), "Invalid denominator")
    # Form exact same-sex ratios. The factor 10^6 cancels before taking logs.
    ratios = [[Fraction(mut[g] * wt[1], wt[g] * mut[1]) for g in range(2, 5)]
              for mut, wt in zip(counts[:2], counts[2:])]
    products = [math.prod(row) for row in ratios]
    direction = ("both negative" if max(products) < 1 else "both positive" if min(products) > 1
                 else "includes a tie" if 1 in products else "discordant")
    a, b, c = [math.prod(pair) for pair in zip(*ratios)]
    shifts = dict(zip(genes, (math.log2(x)/2 for x in (a, b, c))))
    return dict(status="available", covered=covered, delta=math.log2(a*b*c)/6,
                S=math.log2(a*a/(b*c))/4, genes=shifts, sex_check=direction)


def aggregate(lib, signals, total, other, detected, mito):
    variants, masks, opposing, context = {}, {}, {}, {}
    for v in ("primary", "strict", "assignment", "scaling", "veto", "alternate", "agreement"):
        chosen = masks[v] = select(signals, other, detected, mito, v)
        floor, denominator = (50 if v == "strict" else 20), (other if v == "scaling" else total)
        row = variants[v] = {"flow": {}}
        for k, genes in CLASSES.items():
            counts = []
            for i in range(1, 5):
                take = chosen[k] & (lib == i)
                counts.append([int(take.sum()), int(denominator[take].sum()),
                               *(int(signals[g][take].sum()) for g in genes)])
            row[k] = estimate(counts, genes, floor)
        a, b = row["rod"]["delta"], row["cone"]["delta"]
        row["rod_minus_cone"] = None if a is None or b is None else a-b
        for group, libs in GROUPS.items():
            pick = np.isin(lib, libs)
            flow = {k: int(mask[pick].sum()) for k, mask in chosen.items()}
            row["flow"][group] = dict(total=int(pick.sum()), **flow)
    baseline = masks["primary"]
    assay = baseline["qc"] & np.logical_and.reduce([signals[g] > 0 for g in PLAN["context"]["markers"]])
    for group, libs in GROUPS.items():
        pick = np.isin(lib, libs)
        active = assay & pick
        context[group] = {
            "total": int(active.sum()),
            "libraries_at_floor": sum(int((active & (lib == i)).sum()) >= 20 for i in libs),
            "primary_overlap": {k: int(baseline[k][active].sum()) for k in CLASSES},
            "detected": {g: int((signals[g][active] > 0).sum()) for g in [*OUTCOMES, "Gngt1", "Nrl"]}
        }
        for k, rival in (("rod", "cone"), ("cone", "rod")):
            opposing.setdefault(k, {})[group] = {
                g: int((signals[g][pick & baseline[k]] > 0).sum()) for g in MARKERS[rival]}
    sensitivity = {}
    for k in CLASSES:
        row = variants["primary"][k]
        omit = {g: sum(x for h, x in row["genes"].items() if h != g)/2 for g in CLASSES[k]}
        values = [*omit.values(), *(variants[v][k]["delta"] for v in ("primary", "strict", "assignment", "scaling"))]
        complete = None not in values
        stable = complete and ((max(values) < 0 and row["sex_check"] == "both negative")
                               or (min(values) > 0 and row["sex_check"] == "both positive"))
        sensitivity[k] = dict(omit=omit, complete=complete, stable=stable)
    return dict(variants=variants, opposing=opposing, context=context, sensitivity=sensitivity)


def compare(expected, actual):
    """Require exact fields, types and missingness. Return maximum log2 discrepancy."""
    require(type(expected) is type(actual), "Historical result type or coverage changed")
    if isinstance(expected, dict):
        require(expected.keys() == actual.keys(), "Historical result fields changed")
        return max((compare(x, actual[k]) for k, x in expected.items()), default=0.0)
    if isinstance(expected, float):
        error = abs(expected - actual)
        require(error <= 1e-12, "Historical numerical discrepancy")
        return error
    require(expected == actual, "Historical category or count changed")
    return 0.0


def replay(result):
    old = json.loads((DATA / "d03_result.json").read_text())
    e1 = json.loads((DATA / "selectivity.json").read_text())
    rows = result["variants"]
    errors = [compare(old["sensitivity"], result["sensitivity"])]
    for v in ("primary", "assignment", "scaling", "strict", "veto"):
        row = rows[v]
        errors.append(compare(e1["scores"][v], {k: row[k]["S"] for k in CLASSES}))
        for k in CLASSES:
            summary = {g: x for g, x in row[k].items() if g not in ("covered", "S") and x is not None}
            if v == "veto":
                summary.update(opposing=result["opposing"][k],
                               retained={group: row["flow"][group][k] for group in GROUPS})
                errors.append(compare(e1["veto"][k], summary))
            else:
                errors.append(compare(old["variants"][v][k], summary))
        if v != "veto":
            for key in ("flow", "rod_minus_cone"):
                errors.append(compare(old["variants"][v][key], row[key]))
    return max(errors)


def run(directory):
    require(digest(LOCK) == LOCK_SHA, "Plan digest mismatch")
    source = ROOT / PLAN["input"]
    require(digest(source) == PLAN["input_sha256"], "Source receipt mismatch")
    record = json.loads(source.read_text())
    paths = {}
    for name in ("matrix", "metadata"):
        info = record[name]
        paths[name] = directory / Path(info["url"]).name
        require(digest(paths[name]) == info["sha256"], f"Wrong {name} digest")
    with h5py.File(paths["matrix"], "r") as h5:
        check_metadata(paths["metadata"], h5.attrs)
        matrix = h5["matrix"]
        result = aggregate(tags(matrix["barcodes"][:]), *project(matrix))
    return dict(id=PLAN["id"], version=PLAN["version"], level="F2", scope="post_hoc",
                analysis_utc="2026-12-28", input_sha256={k: digest(p) for k, p in paths.items()},
                base=PLAN["base"], clinical_n=0, eligible=False, n_per_group=2,
                unit="log2 relative RNA, rd10 minus WT", protocol_sha256=LOCK_SHA,
                correction="BLOCKED", feature_ids=IDS, replay_max_error=replay(result), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="External directory with the two D03 files")
    print(json.dumps(run(parser.parse_args().directory), indent=2, sort_keys=True, allow_nan=False))
