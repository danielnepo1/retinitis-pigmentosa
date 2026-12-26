"""Verified RHO Cα trace for Origins E01 and E02. No molecular simulation."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from retina_matrix.validation import check
from . import DATA

TRACE = DATA / "rho.json"
TRACE_SHA256 = "2af3f5dc8c386e9a5c14cba76f63cd3badf33cb1c671b46b0eeaf653a3eb5e5f"


def load():
    """Return chain A in ångströms. Break the trace at nonconsecutive positions."""
    raw = TRACE.read_bytes()
    check(sha256(raw).hexdigest() == TRACE_SHA256, "RHO trace mismatch")
    return dict(pdb="5W0P", chain="A", points=json.loads(raw), description=(
        "Engineered human rhodopsin bound to visual arrestin · X-ray, 3.01 Å · "
        "Cα trace in Å. Pro23 is present. No P23H structure or functional prediction."
    ))


def extract(path):
    """Rebuild coordinates from the exact PDB release behind the Phase 3 graph."""
    from scripts.phase4.rho_data import OUT, PROT, old, read

    source, = (r for r in read(PROT / "sources.tsv") if r["file"] == "5W0P.pdb")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == source["sha256"], "Unexpected 5W0P release")

    # A zero degree still identifies a selected residue. A blank means excluded.
    selected = {int(r["position"]): r["substitution"][0] for r in read(OUT / "matrix.csv")
                if r["contacts_5W0P"] != ""}
    points = []
    for line in raw.decode("ascii").splitlines():
        if line.startswith("ATOM  ") and line[12:16].strip() == "CA" and line[21] == "A":
            position = int(line[22:26])
            if position in selected:
                residue = old.ABBR[line[17:20]]
                check(residue == selected[position], "RHO residue mismatch")
                points.append([position, residue, *(float(line[i:i+8]) for i in (30, 38, 46))])
    check(len(points) == 331 and [p[0] for p in points] == sorted(selected),
          "Incomplete or duplicate RHO coordinates")
    return points


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdb", type=Path)
    print("[\n" + ",\n".join(json.dumps(row, allow_nan=False)
                             for row in extract(parser.parse_args().pdb)) + "\n]")
