"""F1 synthetic challenges only. Generate with no arguments or compare with --verify."""

import argparse
from copy import deepcopy
import csv
from hashlib import sha256
import json
from math import log2
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy import io, sparse

from . import DATA
from . import c4_g4_ambient as ambient, c4_g6_external as external
from .c4_common import G4, G6, LOCKS, TARGETS
from .c4_inputs import IDS, identities

SEED = 401839
SYNTHETIC = "F1 synthetic"
REPORT = DATA / "cycle4/prereg_bench.json"


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def checksum(data):
    return sha256(data).hexdigest()


def _barcode(n):
    return "".join("ACGT"[(n >> i) & 3] for i in range(0, 32, 2)) + "-1"


def _matrix(path, fmt, names, counts):
    """Small F1 fixtures only. Never use study filenames or sample identifiers."""
    matrix = sparse.csc_matrix(counts, dtype=np.int32)
    attrs = {"id": [IDS.get(g, f"F1-{i}") for i, g in enumerate(names)],
             "name": names, "feature_type": ["Gene Expression"] * len(names)}
    keys = [_barcode(i) for i in range(matrix.shape[1])]
    if fmt == "h5":
        import h5py
        path.parent.mkdir(exist_ok=True)
        with h5py.File(path.with_suffix(".h5"), "w") as h:
            group = h.create_group("matrix")
            for key in ("shape", "data", "indices", "indptr"):
                group[key] = getattr(matrix, key)
            group["barcodes"] = np.array(keys, dtype="S")
            for k, values in attrs.items():
                group["features/" + k] = np.array(values, dtype="S")
    else:
        path.mkdir(parents=True, exist_ok=True)
        io.mmwrite(path / "matrix.mtx", matrix, symmetry="general")
        (path / "barcodes.tsv").write_text("".join(b + "\n" for b in keys))
        (path / "features.tsv").write_text("".join("\t".join(r) + "\n" for r in zip(*attrs.values())))
    return keys


def _droplets(rng, scenario, case):
    # F1 arbitrary UMI units. Heterogeneous depth and marker capture, two cone strata.
    names = [*IDS, "mt-F1", *(f"F1g{i}" for i in range(210))]
    values = np.zeros((len(names), 240), dtype=np.int32)
    v = dict(zip(names, values))
    values[-210:, :120] = rng.poisson(4, (210, 120)) + 1
    v["mt-F1"][:120] = rng.poisson(10, 120)
    for gene in ("Nrl", "Nr2e3", "Gngt1"):
        v[gene][:60] = rng.integers(2, 11, 60)
    for gene in ("Arr3", "Rxrg", "Gngt2", "Pde6h", "Cngb3"):
        v[gene][60:120] = rng.integers(2, 11, 60)
    for gene in ("Gnat1", "Cnga1", "Pde6a"):
        v[gene][:60] = 20
    for gene in ("Gnat2", "Cnga3", "Pde6c"):
        v[gene][60:120] = 20
    cone = np.arange(60, 120)
    mw = cone % 2 == 0
    if scenario == "composition":
        mw = cone % 5 < (4 if case else 1)
        v["Gnat2"][cone] = np.where(mw, 5, 25)
    elif scenario == "selective":
        v["Gnat2"][cone] = rng.poisson(10 if case else 20, len(cone))
    v["Opn1mw"][cone[mw]] = 4
    v["Opn1sw"][cone[~mw]] = 4

    # Variable empty depth. The held-out negatives have the same intended proportions.
    empty = slice(120, None)
    units = (1 + np.arange(120) % 3)
    v["Gngt1"][empty], v["Arr3"][empty], v["F1g0"][empty] = 5*units, units, 19*units
    blanks = np.zeros((len(names), 48), dtype=np.int32)
    for marker, count in (("Gngt1", 120), ("Arr3", 24), ("F1g0", 456)):
        blanks[names.index(marker)] = count
    if scenario in ("rod_bleed", "comparator_bleed"):
        high = 18 if case else 0
    elif scenario == "composition":
        high = 20 if case else 10
    else:
        high = 6
        v["Gngt1"][cone[:42]] = rng.integers(0, 4, 42)
        v["Gngt1"][cone[42:54]] = np.repeat([7, 16], 6)
        # Modest carryover and dropout in addition to the high-exposure tail.
        small = v["Gngt1"][cone[:54]]
        v["F1g0"][cone[:54]] += 4 * small
        for gene in ("Gnat1", "Cnga1", "Pde6a"):
            v[gene][cone[:54]] += rng.poisson(small / 5)
    if high:
        affected = cone[-high:]
        v["Gngt1"][affected] = 130
        v["F1g0"][affected] += 520
        for gene in ("Gnat1", "Cnga1", "Pde6a"):
            v[gene][affected] += 25
        if scenario == "comparator_bleed":
            for gene in ("Cnga3", "Pde6c"):
                v[gene][affected] += 60
    if scenario == "doublets":
        v["Arr3"][:20] = v["Rxrg"][:20] = 5
    return names, values, blanks


def seal_bundle(root, meta):
    files = {p.relative_to(root).as_posix(): checksum(p.read_bytes())
             for p in root.rglob("*") if p.is_file() and p.name != "input.json"}
    manifest = encode(dict(meta, files=files))
    (root / "input.json").write_bytes(manifest)
    return checksum(manifest)


def bundle(root, scenario, rng, fmt="h5"):
    libs = identities("F1")
    schema = G4["input"]
    tables = {k: [schema[k]] for k in ("aggr.csv", "barcodes.csv", "labels.csv")}
    for lib in libs:
        key, tag = lib["library_id"], lib["tag"]
        names, raw, blank = _droplets(rng, scenario, lib["genotype"] == "rd10")
        folder = root / key
        _matrix(folder / "raw_feature_bc_matrix", fmt, names, raw)
        if scenario == "features" and tag == 4:
            names[-1] = "F1-mismatch"
        keys = _matrix(folder / "filtered_feature_bc_matrix", fmt, names, raw[:, :120])
        _matrix(folder / "negative_feature_bc_matrix", fmt, names, blank)
        tables["aggr.csv"].append([key, key + "/molecule_info.h5"])
        for i, barcode in enumerate(keys):
            combined = barcode[:-1] + str(tag)
            tables["barcodes.csv"].append([key, barcode, combined])
            label = "rod" if i < 60 else "cone"
            if scenario == "swap" and tag == 2:
                label = "cone" if i < 60 else "rod"
            basis = "Gnat2" if scenario == "circular" else "orthogonal"
            tables["labels.csv"].append([combined, label, int(i % 60 < 30), basis])
    for name, rows in tables.items():
        with (root / name).open("w", newline="") as stream:
            csv.writer(stream).writerows(rows)
    if scenario == "missing":
        libs.pop()
    meta = dict(series="F1", libraries=libs, design=G4["design"], format=fmt,
                reference_sha256=checksum(b"F1 synthetic reference"))
    seal = seal_bundle(root, meta)
    if scenario == "tampered":
        with (root / "barcodes.csv").open("a") as stream:
            stream.write("\n")
    return seal


def cohort(scenario="selective"):
    """A separate F1 design. No archived mice, barcodes or project identifiers."""
    animals, rows = [], []
    for i in range(6):
        for case in (False, True):
            index = 2*i + int(case)
            key = f"A{index:04d}"
            animals.append(dict(animal=key, litter=f"L{index:04d}", genotype="rd10" if case else "WT",
                                sex="MF"[i % 2], batch=f"B{i//2:04d}", pair=f"P{i:04d}", called=90, qc=80,
                                false_removal_ppm=10000, blank_residual_ppm=5000, bias_millilog2=50))
            for kind, detected in (("rod", ["Nrl", "Nr2e3", "Gngt1"]),
                                   ("cone", ["Rxrg", "Arr3", "Gngt2", "Pde6h"])):
                outcomes = {g: 800 if g in G4["genes"][kind] else 0 for g in TARGETS}
                if scenario == "composition" and kind == "cone":
                    for mw, count in ((True, 32 if case else 8), (False, 8 if case else 32)):
                        targets = {g: v*count//40 for g, v in outcomes.items()}
                        targets["Gnat2"] = (5 if mw else 25) * count
                        rows.append(dict(animal=key, cells=count, identity=kind,
                                         detected=detected + ["Opn1mw" if mw else "Opn1sw"],
                                         other_umi=1000*count, outcomes=targets))
                    continue
                if case and kind == "cone" and scenario != "null":
                    outcomes["Gnat2"] = 800 if scenario == "heterogeneous" and i % 2 else 400
                rows.append(dict(animal=key, cells=40, identity=kind, detected=detected,
                                 other_umi=40000, outcomes=outcomes))
    if scenario == "sex":
        animals[0]["sex"] = animals[1]["sex"] = "F"
    if scenario == "underpowered":
        animals = animals[:-4]
    if scenario == "bias":
        animals[0]["bias_millilog2"] = 101
    if scenario == "circular":
        rows[0]["detected"].append("Gnat1")
    raw = encode(rows)
    meta = dict(id="F1-01", project="F1-02", aliases=[], design=deepcopy(G6["design"]),
                attestations=G6["attestations"].copy(), animals=animals,
                counts_sha256=checksum(raw), resolution="stratum")
    return meta, raw


G4_CASES = {
    "rod_bleed": ("REFUTED_AMBIENT_ARTIFACT", "EXPOSURE_DEPENDENT"),
    "comparator_bleed": ("REFUTED_AMBIENT_ARTIFACT", "EXPOSURE_DEPENDENT"),
    "selective": ("PASS_SELECTIVE_RETAINED", "STABLE_ACROSS_GRID"),
    "composition": ("INDETERMINATE_NONIDENTIFIABLE", "COMPOSITION_RIVAL"),
    "swap": ("BLOCKED_INPUT_INCOMPLETE", "LABEL_CONFLICT"),
    "doublets": ("BLOCKED_INPUT_INCOMPLETE", "DOUBLET_EXCESS"),
    "circular": ("BLOCKED_INPUT_INCOMPLETE", "CIRCULAR_LABEL"),
    "missing": ("BLOCKED_INPUT_INCOMPLETE", "LIBRARY_OR_PAIRING"),
    "tampered": ("BLOCKED_INPUT_INCOMPLETE", "CHECKSUM"),
    "features": ("BLOCKED_INPUT_INCOMPLETE", "FEATURE_MISMATCH"),
}
G6_CASES = {
    "selective": "REPLICATED_SELECTIVITY", "null": "REFUTED_MINIMUM",
    "composition": "INDETERMINATE_NONIDENTIFIABLE",
    "heterogeneous": "INDETERMINATE_NONIDENTIFIABLE", "underpowered": "BLOCKED_INPUT_INCOMPLETE",
    "sex": "BLOCKED_INPUT_INCOMPLETE", "bias": "BLOCKED_INPUT_INCOMPLETE",
    "circular": "BLOCKED_INPUT_INCOMPLETE", "tampered": "BLOCKED_INPUT_INCOMPLETE",
}


def _entry(gate, name, result, expected):
    if result["status"] != expected:
        raise ValueError(f"{gate} {name} failed F1 truth check: {result}")
    return {"class": "F1", "source": SYNTHETIC, "gate": gate, "scenario": name,
            "expected": expected, "observed": result["status"]}


def run():
    rng = np.random.Generator(np.random.PCG64(SEED))
    rows = []
    for name, (expected, reason) in G4_CASES.items():
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = ambient.run(root, bundle(root, name, rng))
        row = _entry("G4", name, result, expected)
        if result["reason"] != reason:
            raise ValueError(f"Wrong G4 failure mode for {name}")
        row["reason"] = reason
        if "rules" in result:
            primary = result["rules"]["primary"]
            row["worst"] = result["worst"]
            row["primary"] = {cap: {k: round(score[k], 8) for k in ("S", "Gnat2", "D")}
                              for cap, score in primary.items()}
            target = {"selective": -1, "composition": log2(9/21)}.get(name, 0)
            row["true_adjusted_S"] = round(target, 8)
            if any(abs(r["S"] - target) > 0.15 for grid in result["rules"].values()
                   for cap, r in grid.items() if cap != "raw"):
                raise ValueError("G4 recovery outside F1 tolerance")
            if (name == "rod_bleed" and primary["raw"]["S"] != 0
                    or name == "comparator_bleed" and primary["raw"]["S"] > -0.5):
                raise ValueError("F1 contamination challenge missing")
        rows.append(row)
    for name, expected in G6_CASES.items():
        meta, raw = cohort(name)
        register = encode([meta])
        result = external.run(register, checksum(register),
                              lambda _: raw + b" " if name == "tampered" else raw)
        row = _entry("G6", name, result, expected)
        if "rules" in result:
            target = {"selective": -1, "null": 0, "heterogeneous": -0.5, "composition": log2(9/21)}[name]
            if (any(abs(r["S"] - target) > 1e-12 for r in result["rules"].values())
                    or result["composition_rival"] != (name == "composition")):
                raise ValueError("G6 recovery mismatch")
            row.update(true_S=round(target, 8), S=round(result["rules"]["primary"]["S"], 8),
                       composition_rival=result["composition_rival"], precision_passed=result["precision_passed"],
                       D=round(result["rules"]["primary"]["D"], 8),
                       ordering_agrees=result["ordering_agrees"])
        else:
            row["reason"] = result["reason"]
        rows.append(row)

    history = [external.eligibility(m) for m in external.HISTORY["candidates"]]
    if len(history) != 16 or any(x.get("reason") != "CYCLE3_OR_EXPOSED" for x in history):
        raise ValueError("Cycle 3 reserve mismatch")
    ledger = [{"id": i, "class": "BLOCKED"} for i in ("G4", "G6", "D02", "Chen S02", "OCT-980")]
    ledger.extend([{"id": "D01", "class": "REFUTED"}, {"id": "D03", "class": "F2"},
                   {"id": "C3-H01", "class": "HYPOTHESIS"}])
    return dict(id="C4-F1-v1", seed=SEED, generator="PCG64", protocols=LOCKS, clinical_n=0,
                CALIBRADO=0, ledger=ledger, history={"class": "BLOCKED", "screened": 16, "eligible": 0},
                scenarios=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = encode(run())
    if args.verify:
        if data != REPORT.read_bytes():
            raise SystemExit("Cycle 4 byte mismatch")
        print("PASS · F1 synthetic · G4 BLOCKED · G6 BLOCKED · 0/16 eligible")
    else:
        sys.stdout.buffer.write(data)
