"""OBS-H3-F1. A finite counterexample for the proposed H3 measurement design.

All numbers are invented for software tests. No biological data are loaded.
Triples give (G, C, P) in arbitrary linear units per synthetic cell.
The two nested selections are shared and shared plus added. The remaining
stratum counts and values enforce conservation against the intact census.
"""
from fractions import Fraction as F
import json
from math import log2


# Each row is (shared count, added count, missed count, shared mean,
# added mean, missed mean). One synthetic field of 16 units per arm.
CONTROL = (
    (2, 2, 4, (8, 7, 5), (8, 7, 5), (8, 7, 5)),
    (2, 2, 4, (8, 3, 5), (8, 3, 5), (8, 3, 5)),
)
SELECTION = (
    (3, 0, 5, (4, 7, 5), (4, 7, 5), (4, 7, 5)),
    (1, 4, 3, (4, 3, 5), (4, 3, 5), (4, 3, 5)),
)
HIDDEN = (
    (2, 2, 4, (4, 8, 5), (4, 5, 5), (12, F(15, 2), 5)),
    (2, 2, 4, (4, 4, 5), (4, 1, 5), (12, F(7, 2), 5)),
)


def mix(counts, triples):
    if len(counts) != len(triples) or not counts or min(counts) < 0 or sum(counts) <= 0:
        raise ValueError("Invalid or empty synthetic mixture")
    return tuple(sum(F(n * row[g], sum(counts)) for n, row in zip(counts, triples))
                 for g in range(3))


def forecast(intact, counts):
    """Only intact stratum means and recovery counts may enter the prediction."""
    if not counts or min(counts) <= 0:
        raise ValueError("Missing stratum in a selected pool")
    return mix(counts, intact)


def contrasts(values, reference):
    if min(*values, *reference) <= 0:
        raise ValueError("No positive ratio")
    g, c, p = (x / y for x, y in zip(values, reference))
    return {"CP": log2(c / p), "GP": log2(g / p), "GC": log2(g / c), "absolute_G": log2(g)}


def scenario(field):
    """Compare predictions with distinct simulated readouts, then standardize."""
    if len(field) != 2 or any(sum(row[:3]) != 8 or min(row[:3]) < 0 for row in field):
        raise ValueError("Invalid two-stratum census")
    intact = [mix(row[:3], row[3:]) for row in field]
    ref = mix([1, 1], [row[3] for row in CONTROL])  # invariant in both control pools
    census = contrasts(mix([1, 1], intact), ref)
    pools = {}
    for label, k in (("shared", 1), ("expanded", 2)):
        counts = [sum(row[:k]) for row in field]
        predicted = forecast(intact, counts)
        captured = [mix(row[:k], row[3:3+k]) for row in field]
        pooled = mix(counts, captured)
        standardized = mix([1, 1], captured)
        pools[label] = dict(recovered=counts, predicted=contrasts(predicted, ref),
                            simulated=contrasts(pooled, ref), common=contrasts(standardized, ref))
    return dict(census=census, pools=pools)


def design():
    return dict(id="OBS-H3-F1", level="F1", clinical_n=0, eligible=False, hypothesis="H3",
                question="Can identical captured RNA contrasts hide different intact G shifts?",
                source="retina_discovery/observatory_design.py:1", version=1,
                species="Synthetic", genotype="None", stage="None", anatomy="Two invented cone strata",
                method="Nested, noiseless finite mixtures with an intact census and separate captured profiles",
                independent_unit="None observed", n="One synthetic field per arm, eight units per stratum",
                controls="Invariant reference and identity comparison", measure="log2 contrast",
                transforms="Pool linear means, then take log2 ratios or reweight captured means equally first",
                uncertainty="Exact means with floating log2 display. No sampling distribution or seed.",
                result="Identical pooled contrasts. Only the recovery-weight scenario loses the CP split at common weights. Only that scenario has lower intact G.",
                limits="Constructed example. No biological calibration, independent validation or estimated probability.",
                review="Synthetic design check", license="Project code license. No external measurements.",
                scenarios={k: scenario(field) for k, field in
                           (("weights", SELECTION), ("hidden", HIDDEN), ("identity", CONTROL))})


if __name__ == "__main__":
    print(json.dumps(design(), indent=2, sort_keys=True, allow_nan=False))
