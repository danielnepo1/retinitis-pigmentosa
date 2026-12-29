"""Reverse-check E3 by including allowed categories with E2's rational arithmetic."""
import argparse
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from retina_discovery import c3_singlecell as audit, read


def check(directory):
    reference = read("cycle3/discordance")
    src = read("d03_sources")["matrix"]
    file = directory / Path(src["url"]).name
    audit.require(audit.digest(file) == src["sha256"], "Wrong source")
    with h5py.File(file, "r") as f:
        lib = audit.tags(f["matrix/barcodes"][:])
        signals, total, other, detected, mito = audit.project(f["matrix"])
    primary = audit.select(signals, other, detected, mito, "primary")
    alternate = audit.select(signals, other, detected, mito, "alternate")
    for group, ids in audit.GROUPS.items():
        cross = {k: int((alternate["cone"] & primary[k] & np.isin(lib, ids)).sum())
                 for k in ("mixed", "unassigned", "rod", "cone")}
        audit.require(cross == reference["primary_among_alternate_cones"][group], "Overlap mismatch")
    for name, allowed in [("without_primary_rods", ["unassigned", "mixed", "cone"]),
                          ("without_primary_rods_or_mixed", ["unassigned", "cone"])]:
        take = np.logical_or.reduce([primary[k] for k in allowed]) & alternate["cone"]
        grouped = []
        for i in range(1, 5):
            pick = take & (lib == i)
            grouped.append([int(pick.sum()), int(total[pick].sum()),
                            *(int(signals[g][pick].sum()) for g in audit.CLASSES["cone"])])
        value = audit.estimate(grouped, audit.CLASSES["cone"], 20)
        ref = reference["variants"][name]["cone"]
        difference = max(audit.compare(ref[k], value[k]) for k in ("covered", "status", "genes", "delta", "S"))
        print(name, "max discrepancy", difference)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    check(parser.parse_args().directory)
