"""C4-G4. Paired sensitivity to ambient exposure in the four P21 libraries."""

import argparse
import csv
from fractions import Fraction
import json

import numpy as np

from . import c4_inputs
from .c4_common import (G4, GENES, LIMITS, MARKERS, QC, RULES, TARGETS, blocked,
                        classify, contrasts, coverage, mixture_rival, require)

AMBIENT = G4["ambient"]
CAPS = AMBIENT["fraction_caps"]
STATES = G4["decision"]


class Ambiguous(ValueError):
    """The input may be intact but the registered alternatives cannot be separated."""


def _sum(matrix, axis=0):
    return np.asarray(matrix.sum(axis=axis)).ravel()


def background(uncalled):
    """Receive only non-target rows, including in the empty-droplet depth selection."""
    lo, hi = AMBIENT["empty_umi_range"]
    depth = _sum(uncalled)
    use = (depth >= lo) & (depth <= hi)
    require(use.sum() >= AMBIENT["empties_min"], "INSUFFICIENT_EMPTIES")
    counts = _sum(uncalled[:, use], axis=1)
    total = int(counts.sum())
    require(total >= AMBIENT["empty_pool_min"], "EMPTY_DEPTH")
    return [Fraction(int(n), total) for n in counts]


def _passes(values, depth, frequency, cap):
    # Avoid both floating boundary errors and overflow in cross products.
    ratio = frequency * Fraction(cap)
    return np.array([d > 0 and int(v)*ratio.denominator <= int(d)*ratio.numerator
                     for v, d in zip(values, depth, strict=True)])


def select(names, cells, uncalled, blanks, labels):
    """Freeze all masks and control errors without access to any endpoint counts."""
    require(set(names).isdisjoint(TARGETS), "OUTCOME_LEAK")
    profile = background(uncalled)
    depth = _sum(cells)
    mito = _sum(cells[[i for i, name in enumerate(names) if name.lower().startswith("mt-")]])
    qc = ((cells.getnnz(axis=0) >= QC["genes_min"]) & (depth >= QC["umi_min"])
          & _passes(mito, depth, Fraction(1), QC["mitochondrial_max"]))
    n = int(qc.sum())
    require(n and Fraction(n, len(depth)) >= Fraction(QC["retention_min"]), "QC_RETENTION")
    values = {g: cells[names.index(g)].toarray().ravel() for g in MARKERS}
    masks = {(rule, kind): np.zeros(len(depth), bool) for rule in RULES for kind in GENES}
    doublets = classified = conflicts = 0
    for i in np.flatnonzero(qc):
        calls = classify({g for g, row in values.items() if row[i]})
        if calls is None or (labels and labels[i][0] == "doublet"):
            doublets += 1
            continue
        if any(calls.values()):
            classified += 1
            if labels and any(k and k != labels[i][0] for k in calls.values()):
                conflicts += 1
                continue
        for rule, kind in calls.items():
            if kind:
                masks[rule, kind][i] = True
    require(Fraction(doublets, n) <= Fraction(QC["doublet_max"]), "DOUBLET_EXCESS")
    require(classified and Fraction(conflicts, classified) <= Fraction(QC["identity_error_max"]),
            "LABEL_CONFLICT")

    audit = {"qc_retention": Fraction(n, len(depth)), "doublet_rate": Fraction(doublets, n),
             "identity_error": Fraction(conflicts, classified), "class_retention": Fraction(1),
             "false_removal": Fraction(0), "blank_residual": Fraction(0)}
    if labels is None or blanks is None:
        raise Ambiguous("MISSING_CONTROLS")
    blank_depth = _sum(blanks)
    require(len(blank_depth) >= AMBIENT["blank_min"] and blank_depth.min() >= AMBIENT["blank_umi_min"],
            "BLANK_COVERAGE")
    chosen = {}
    for kind, sentinel in AMBIENT["sentinel"].items():
        row = names.index(sentinel)
        frequency = profile[row]
        if frequency < Fraction(AMBIENT["sentinel_frequency_min"]):
            raise Ambiguous("WEAK_SENTINEL")
        positive = np.array([tag == kind and clean for tag, clean in labels])
        positives = int(positive.sum())
        if positives < AMBIENT["positive_min_per_class"]:
            raise Ambiguous("POSITIVE_COVERAGE")
        for cap in CAPS:
            keep = _passes(values[sentinel], depth, frequency, cap)
            negative = _passes(blanks[row].toarray().ravel(), blank_depth, frequency, cap)
            residual = Fraction(int(negative.sum()), len(negative))
            audit["blank_residual"] = max(audit["blank_residual"], residual)
            for rule in RULES:
                baseline = masks[rule, kind]
                size = int(baseline.sum())
                require(size >= QC["cells_min"], "CLASS_COVERAGE")
                chosen[rule, kind, "raw"] = baseline
                mask = chosen[rule, kind, cap] = baseline & keep
                retention = Fraction(int(mask.sum()), size)
                loss = 1 - Fraction(int((positive & mask).sum()), positives)
                audit["class_retention"] = min(audit["class_retention"], retention)
                audit["false_removal"] = max(audit["false_removal"], loss)
    mw_only = (values["Opn1mw"] > 0) & (values["Opn1sw"] == 0)
    return chosen, mw_only, audit


def _prepare(lib):
    other = [g not in TARGETS for g in lib.features]
    names = tuple(g for g in lib.features if g not in TARGETS)
    return select(names, lib.called[other], lib.uncalled, lib.blanks, lib.labels)


def _pool(lib, prepared):
    """First access to outcomes for scoring. Apply identical masks to all six rows."""
    masks, mw_only, _ = prepared
    outcome = {g: lib.called[lib.features.index(g)].toarray().ravel() for g in TARGETS}
    total = _sum(lib.called)
    pools = {}
    for rule in RULES:
        for cap in ["raw", *CAPS]:
            profile = {}
            for kind, genes in GENES.items():
                keep = masks[rule, kind, cap]
                profile[kind] = coverage(int(keep.sum()), int(total[keep].sum()),
                                         [outcome[g][keep].sum() for g in genes])
            cone = masks[rule, "cone", cap]
            rod = masks[rule, "rod", cap]
            profile["cone_share"] = Fraction(int(cone.sum()), int(cone.sum() + rod.sum()))
            profile["exposed"] = 1 - Fraction(int(masks[rule, "cone", CAPS[-1]].sum()),
                                             int(masks[rule, "cone", "raw"].sum()))
            profile["strata"] = [(int(m.sum()), [int(outcome[g][m].sum()) for g in GENES["cone"]])
                                 for m in (cone & mw_only, cone & ~mw_only)]
            pools[rule, cap] = profile
    return pools


def _evaluate(pools):
    results = {}
    stable = artifact = True
    rival = False
    scores = []
    exposure_min = Fraction(str(LIMITS["exposed_difference_min"]))
    shift_min = Fraction(str(LIMITS["composition_shift_min"]))
    by_sex = {(r["genotype"], r["sex"]): pool
              for r, pool in zip(G4["libraries"], pools, strict=True)}
    for rule in RULES:
        results[rule] = {}
        for cap in ["raw", *CAPS]:
            pairs = [(by_sex["rd10", sex][rule, cap], by_sex["WT", sex][rule, cap])
                     for sex in ("M", "F")]
            aggregate, paired = contrasts(pairs)
            results[rule][cap] = aggregate
            scores.append(aggregate)
            for (case, wt), row in zip(pairs, paired, strict=True):
                diff = case["exposed"] - wt["exposed"]
                rival |= abs(case["cone_share"] - wt["cone_share"]) >= shift_min and abs(diff) >= exposure_min
                rival |= mixture_rival(case, wt, row["S"])
                stable &= row["S"] <= LIMITS["S_max"] and row["Gnat2"] <= LIMITS["Gnat2_max"]
                if cap == "raw":
                    artifact &= (diff >= exposure_min and
                                 (row["S"] <= LIMITS["S_max"] or row["Gnat2"] <= -LIMITS["dilution_min"]))
                else:
                    artifact &= max(abs(row["S"]), abs(row["Gnat2"])) <= LIMITS["null_abs_max"]
    for k in ("S", "D"):
        values = [r[k] for r in scores]
        stable &= max(values) - min(values) <= LIMITS["drift_max"]
    stable &= len({r["ordering"] for r in scores}) == 1
    if rival:
        state, reason = "abstain", "COMPOSITION_RIVAL"
    elif stable:
        state, reason = "pass", "STABLE_ACROSS_GRID"
    elif artifact:
        state, reason = "artifact", "EXPOSURE_DEPENDENT"
    else:
        state, reason = "abstain", "UNRESOLVED_CONTRASTS"
    return {"status": STATES[state], "reason": reason, "rules": results}


def _audit(libraries):
    prepared = [_prepare(lib) for lib in libraries]
    worst = {}
    for name in prepared[0][2]:
        reduce = min if name.endswith("retention") else max
        worst[name] = reduce(row[2][name] for row in prepared)
    audit = {k: float(v) for k, v in worst.items()}
    if (worst["class_retention"] < Fraction(QC["class_retention_min"])
            or worst["false_removal"] > Fraction(AMBIENT["false_removal_max"])
            or worst["blank_residual"] > Fraction(AMBIENT["blank_residual_max"])):
        return {"status": STATES["abstain"], "reason": "CONTROL_OR_RETENTION", "worst": audit}
    pools = [_pool(lib, selection) for lib, selection in zip(libraries, prepared, strict=True)]
    return dict(_evaluate(pools), worst=audit, n_per_group=2)


def run(directory, expected_sha256):
    try:
        series, libraries = c4_inputs.load(directory, expected_sha256)
        return dict(_audit(libraries), scope=series)
    except Ambiguous as error:
        return {"status": STATES["abstain"], "reason": str(error)}
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, RuntimeError, csv.Error) as error:
        return blocked(G4, error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    parser.add_argument("sha256", help="Independently held input.json SHA-256")
    args = parser.parse_args()
    result = run(args.directory, args.sha256)
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    raise SystemExit(int(result["status"] == STATES["blocked"]))
