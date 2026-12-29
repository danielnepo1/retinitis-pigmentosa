"""D03-E4. Compute all eight pre-listed subsets with E2 and E3 arithmetic."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from retina_discovery import c3_singlecell as e2, c3_discordance as e3, read
from retina_matrix.validation import check

LOCK = "e52b9824a2d8e7828e99d2eba945768e6bd9b73bfcaa143d299812dcac1a100f"
CATEGORIES = ("unassigned", "mixed", "rod")


def discriminate(rows):
    subsets = {combo for n in range(4) for combo in combinations(CATEGORIES, n)}
    check(len(rows) == 8 and {tuple(r["added"]) for r in rows} == subsets, "Incomplete subset grid")
    if any(r["rod_minus_cone"] is None for r in rows):
        return None
    return all((r["rod_minus_cone"] > 0) == ("unassigned" in r["added"]) for r in rows)


def run(folder):
    check(e2.digest(e2.DATA/"cycle3/subsets_protocol.json") == LOCK, "Plan changed")
    for name, sha in e3.RECEIPTS.items():
        e3.authenticate(e3.DATA/name, sha)
    src = read("d03_sources")
    for k in ("matrix", "metadata"):
        e3.authenticate(folder/Path(src[k]["url"]).name, src[k]["sha256"])
    parent = read("cycle3/singlecell")
    with h5py.File(folder/Path(src["matrix"]["url"]).name) as f:
        e2.check_metadata(folder/Path(src["metadata"]["url"]).name, f.attrs)
        m = f["matrix"]
        lib = e2.tags(m["barcodes"][:])
        signals, total, other, detected, mito = e2.project(m)
        libs, qc, totals, sparse = e3.load(m, parent["feature_ids"])
    primary = e2.select(signals, other, detected, mito, "primary")
    alternate = e2.select(signals, other, detected, mito, "alternate")
    original, alt = e3.labels(qc, {g: counts > 0 for g, counts in sparse.items()})
    check(np.array_equal(lib, libs), "Group mismatch")
    rod = parent["variants"]["alternate"]["rod"]["delta"]
    rows, errors = [], []
    for n in range(4):
        for add in combinations(CATEGORIES, n):
            # Construct by union with E2, by complement with E3.
            keep = alternate["cone"] & np.logical_or.reduce([primary[k] for k in ("cone", *add)])
            allowed = alt["cone"].copy()
            for k in set(CATEGORIES).difference(add):
                allowed &= ~original[k]
            check(np.array_equal(keep, allowed), "Selection mismatch")
            pooled = []
            for i in range(1, 5):
                take = keep & (lib == i)
                pooled.append([int(take.sum()), int(total[take].sum()),
                               *(int(signals[g][take].sum()) for g in e2.CLASSES["cone"])])
            first = e2.estimate(pooled, e2.CLASSES["cone"], 20)
            second = e3.summary(allowed, e3.PANELS["cone"], libs, totals, sparse)
            errors.extend(e2.compare(first[k], second[k]) for k in ("covered", "status", "genes", "delta", "S"))
            rows.append(dict(added=list(add), cone=second, rod_minus_cone=e3.difference(rod, second["delta"])))
    return dict(id="D03-E4", version=1, level="F2", eligible=False, clinical_n=0,
                protocol_sha256=LOCK, parent_sha256=e3.RECEIPTS["cycle3/singlecell.json"],
                fixed_rod_delta=rod, unit=parent["unit"], rows=rows,
                positive_iff_unassigned=discriminate(rows), max_arithmetic_difference=max(errors))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    print(json.dumps(run(cli.parse_args().folder), indent=2, allow_nan=False))
