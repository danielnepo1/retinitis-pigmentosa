"""D03-E1. Post hoc within-class ratios and a veto on any opposing label."""

from hashlib import sha256

import numpy as np

from retina_matrix.validation import check, digest, exact, number
from . import DOCS
from .single_cell import GROUPS, LABELS, TARGETS, contrast, select


def score(row, kind):
    if row["status"] != "available":
        return None
    g, c, p = (row["genes"][name] for name in TARGETS[kind])
    return g - (c + p) / 2


def _report(primary, veto):
    variants = {**primary["variants"], "veto": veto}
    scores = {v: {k: score(row[k], k) for k in TARGETS} for v, row in variants.items()}
    for k in TARGETS:
        s, t = (scores[v][k] for v in ("primary", "scaling"))
        if s is not None and t is not None:
            check(abs(s-t) < 1e-12, "Common denominator failed to cancel")
    rules = (DOCS / "SELECTIVITY.md").read_bytes().partition(b"## Results\n")[0]
    return dict(study="D03-E1", scope="post_hoc", level="F2", eligible=False, clinical_n=0,
                parent_sha256=digest(primary), protocol_sha256=sha256(rules).hexdigest(),
                veto=veto, scores=scores)


def run(data, primary):
    masks, _ = select(data, "primary")
    veto = {}
    for kind, opposing in (("rod", LABELS[3:]), ("cone", LABELS[:3])):
        keep = masks[kind] & ~np.logical_or.reduce([data["genes"][g] > 0 for g in opposing])
        counts = {k: int((keep & np.isin(data["animals"], ids)).sum()) for k, ids in GROUPS.items()}
        votes = {
            k: {g: int((masks[kind] & np.isin(data["animals"], ids) & (data["genes"][g] > 0)).sum())
                for g in opposing} for k, ids in GROUPS.items()
        }
        veto[kind] = dict(contrast(data, keep, TARGETS[kind], "primary"),
                          retained=counts, opposing=votes)
    return _report(primary, veto)


def verify(result, primary):
    veto = result["veto"]
    exact(veto, "rod cone")
    for kind, row in veto.items():
        exact(row["retained"], "rd10 WT")
        exact(row["opposing"], "rd10 WT")
        for group, n in row["retained"].items():
            check(type(n) is int and 0 <= n <= primary["variants"]["primary"]["flow"][group][kind],
                  "Invalid veto totals")
            votes = row["opposing"][group]
            exact(votes, " ".join(LABELS[3:] if kind == "rod" else LABELS[:3]))
            # Either opsin is only one vote. The gene counts can overlap in rods.
            removed = primary["variants"]["primary"]["flow"][group][kind] - n
            check(all(type(x) is int and 0 <= x <= removed for x in votes.values())
                  and sum(votes.values()) >= removed
                  and (kind == "rod" or sum(votes.values()) == removed), "Invalid opposing markers")
        if row["status"] == "available":
            exact(row, "retained opposing genes delta status sex_check")
            exact(row["genes"], " ".join(TARGETS[kind]))
            check(min(row["retained"].values()) >= 40
                  and all(map(number, row["genes"].values()))
                  and abs(row["delta"] - sum(row["genes"].values()) / 3) < 1e-12,
                  "Invalid veto effect")
        else:
            exact(row, "status retained opposing")
            check(row["status"] in {"below cell floor", "zero pooled count"}, "Invalid veto status")
    check(digest(result) == digest(_report(primary, veto)), "Invalid D03-E1 summary")
