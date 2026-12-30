"""Exploratory aggregate sensitivity and a separate synthetic measurement design.

Run with python -m retina_discovery.observatory_analysis. No network, sample
records, protocol execution, random draws or changes to the source receipts.
"""
import hashlib
import json
import math
from fractions import Fraction
from itertools import combinations

from . import ROOT

BASE = "5182aff38d3d1c1f57e6bda351d10bae39f06864"
E4 = "manifests/discovery/cycle3/subsets.json"
REGIONAL = "manifests/discovery/cycle3/regional.json"
SOURCES = {
    E4: ("050fc3419dc7877a5ec0d4dc90fb0dcb1438f5ede4bf388a979beab3e4d4a31a", "2-209"),
    REGIONAL: ("0742a570fc9f0f2bc432723bfa74effe525e0e53db135276b7a4eceee843c6d9", "20-131"),
    "manifests/discovery/cycle3/subsets_protocol.json": (
        "e52b9824a2d8e7828e99d2eba945768e6bd9b73bfcaa143d299812dcac1a100f", "2-8"),
    "manifests/discovery/cycle3/singlecell_protocol.json": (
        "a46cf822d5e2663dbf33ef1dbff3753d80459901bf23be9e870c2815212f9245", "7-25"),
    "manifests/discovery/questions.json": (
        "ef1914b0104a4d6318fb0141b9fe0a89d728617cf271a57882c6d3436f77c094", "15-26"),
    "docs/discovery/cycle3/D02.md": (
        "132d028cdb965cef77e9062357497affb8a1b6c1035128b79772ce6d2852940e", "13-56"),
}
CATEGORIES = ("unassigned", "mixed", "rod")
ENDPOINTS = ("D", "S", "GC", "GP", "CP")


def _sources():
    """Check the exact bytes used here, including the model and protocol references."""
    inputs = {}
    for path, (digest, _) in SOURCES.items():
        payload = (ROOT / path).read_bytes()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"Observatory source mismatch at {path}")
        if path in (E4, REGIONAL):
            inputs[path] = json.loads(payload)
    return inputs


def _contrasts(rod, g, c, p):
    return dict(G=g, C=c, P=p, D=rod - math.fsum([g, c, p])/3, S=g - (c + p)/2,
                GC=g - c, GP=g - p, CP=c - p)


def _grid(source):
    """Reconstruct D and S from stored aggregate gene shifts, retaining all corners."""
    grid = {}
    for row in source["rows"]:
        added = frozenset(row["added"])
        cone = row["cone"]
        if (len(added) != len(row["added"]) or added in grid or not added.issubset(CATEGORIES)
                or cone["status"] != "available" or cone["covered"] != {"WT": 2, "rd10": 2}):
            raise ValueError("Invalid E4 selection or incomplete mouse coverage")
        genes = cone["genes"]
        values = _contrasts(source["fixed_rod_delta"], genes["Gnat2"], genes["Cnga3"], genes["Pde6c"])
        for name, target in (("S", cone["S"]), ("D", row["rod_minus_cone"])):
            if not math.isclose(values[name], target, rel_tol=0, abs_tol=1e-12):
                raise ValueError(f"Inconsistent E4 {name}")
        grid[added] = values
    if len(grid) != 2**len(CATEGORIES):
        raise ValueError("Incomplete E4 factorial")
    return grid


def _names(subset):
    return [name for name in CATEGORIES if name in subset]


def _factorial(grid):
    """Möbius differences at the shared-cone origin, split equally over their factors."""
    effects = {}
    for subset in grid:
        if subset:
            effects[subset] = {
                k: math.fsum((-1)**len(subset - t) * grid[t][k] for t in grid if t <= subset)
                for k in ENDPOINTS
            }
    # A term enters when its last category arrives. Each category has the
    # same chance to arrive last over the six equally weighted orderings.
    allocation = []
    for name in CATEGORIES:
        shares = {k: math.fsum(v[k]/len(s) for s, v in effects.items() if name in s)
                  for k in ENDPOINTS}
        allocation.append(dict(category=name, **shares))
    return [dict(added=_names(s), **v) for s, v in effects.items()], allocation


def _mixed_edges(grid):
    """At each fixed background, solve for the weight at which adding mixed calls has zero effect."""
    edges = []
    for background, before in grid.items():
        if "mixed" in background:
            continue
        after = grid[background | {"mixed"}]
        gc = after["GC"] - before["GC"]
        gp = after["GP"] - before["GP"]
        weight = -gp/(gc - gp) if gc != gp else None
        edges.append(dict(background=_names(background), delta_GC=gc, delta_GP=gp,
                          CP_before=before["CP"], CP_after=after["CP"],
                          cnga3_weight_at_zero=weight))
    return edges


def _swaps(grid):
    """Compare two possible additions to the same background, with no order averaging."""
    comparisons = []
    for a, b in combinations(CATEGORIES, 2):
        for s in grid:
            if s.isdisjoint({a, b}):
                first, second = grid[s | {a}], grid[s | {b}]
                comparisons.append(dict(background=_names(s), first=a, second=b,
                                        D=first["D"] - second["D"], S=first["S"] - second["S"]))
    return comparisons


def _d03(source):
    grid = _grid(source)
    terms, allocation = _factorial(grid)
    edges, swaps = _mixed_edges(grid), _swaps(grid)
    rows = [dict(added=_names(s), **v) for s, v in grid.items()]
    # A single selection has coefficient L1 norm 2. Comparing selections
    # doubles this, except that the identical rod shift cancels in D swaps.
    # The extreme of a weighted log comparator occurs at a single comparator.
    tipping = dict(
        all_weights=max(0.0, -max(max(v["GC"], v["GP"]) for v in rows)/2),
        equal_weights=max(0.0, -max(v["S"] for v in rows)/2),
        comparator_sign=min(abs(v["CP"]) for v in rows)/2,
        ordering=min(abs(v["D"]) for v in rows)/2,
        mixed_direction=min(min(abs(v["delta_GC"]), abs(v["delta_GP"])) for v in edges)/4,
        swap_D=min(abs(v["D"]) for v in swaps)/2,
        swap_S=min(abs(v["S"]) for v in swaps)/4,
    )
    return dict(
        id="OBS-D03-1", level="F2", scope="Exploratory, post hoc, uncorrected",
        source=source["id"], series="GSE183206", unit="P21 mouse, pooled retinas",
        mice={"WT": 2, "rd10": 2}, clinical_n=0, eligible=False,
        scale="rd10 minus WT log2 relative RNA, equal mouse weights",
        fixed_rod=source["fixed_rod_delta"], rows=rows, factorial=terms,
        attribution=allocation, mixed_edges=edges, swaps=swaps, tipping=tipping,
        assumption="First possible tie under simultaneous absolute errors per gene shift. "
                   "For D, include error in the shared rod panel. No sampling coverage.",
        falsifier="A nonnegative Gnat2 minus comparator shift at either endpoint defeats "
                  "strict negativity for every weight. A common log offset cancels in these ratios.",
        limits="Eight selections on the same four mice. Litter independence unresolved. "
               "These shifts cannot determine class identity, absolute abundance, survival or function.",
    )


def _residual(h, x, error, cap, offset):
    """Sharp range of R for 0 <= lambda <= cap < 1 and simultaneous symmetric bounds.

    h = R + B + e_h and x = R + lambda * B + d + e_x. The readings' errors
    are bounded by error and |d| by offset. Extremes use opposite error signs.
    Each resulting linear fraction is monotone or constant in lambda.
    """
    if not (0 <= cap < 1 and error >= 0 and offset >= 0):
        raise ValueError("Require 0 <= cap < 1 and nonnegative error and offset bounds")
    ends = (0, cap)
    low = min((x - error - offset - t*(h + error))/(1 - t) for t in ends)
    high = max((x + error + offset - t*(h - error))/(1 - t) for t in ends)
    return low, high


def _shared(h, x, error):
    """With lambda exactly 1 and offset zero, the data can only check consistency."""
    return "unbounded" if abs(h - x) <= 2*error else "incompatible"


def _d02():
    # F1 constants chosen to expose two different identification boundaries.
    # No values from D03 enter this calculation.
    h, x = Fraction(-1), Fraction(-5, 8)
    error, m = Fraction(1, 16), Fraction(1, 8)
    half = Fraction(1, 2)
    lambda_tie = (x + error)/(h - error)
    lambda_tie_u = (x + error + m)/(h - error + m)
    offset_tie = half*(h - error) - (x + error)
    cases = [(0, 0), (Fraction(1, 4), 0), (half, 0), (lambda_tie, 0),
             (Fraction(3, 4), 0), (half, offset_tie), (half, 2*offset_tie)]
    scenarios = []
    for cap, offset in cases:
        lo, hi = _residual(h, x, error, cap, offset)
        scenarios.append(dict(lambda_max=float(cap), offset=float(offset),
                              R=[float(lo), float(hi)], U=[float(lo-m), float(hi+m)]))
    # Negative controls: a pure bias and a true null must both admit zero.
    null = _residual(Fraction(0), Fraction(0), error, half, 0)
    bias = _residual(h, half*h, error, half, 0)
    return dict(
        id="OBS-D02-1", level="F1", status="BLOCKED", clinical_n=0, eligible=False,
        unit="Synthetic group log2 contrast. No animals.",
        h=float(h), x=float(x), error=float(error), mixture_radius=float(m),
        model="H = R + B + error. X = R + lambda * B + offset + error. "
              "R = U + mixture. Each bound is simultaneous, with 0 <= lambda <= lambda_max.",
        scenarios=scenarios, lambda_tie=float(lambda_tie), lambda_tie_u=float(lambda_tie_u),
        offset_tie=float(offset_tie),
        exact_witnesses=[dict(R=-0.5, B=-0.5, loading=0.25), dict(R=0, B=-1, loading=0.625)],
        controls=dict(null_R=list(map(float, null)), pure_bias_R=list(map(float, bias)),
                      shared_equal=_shared(h, h, error), shared_discordant=_shared(h, x, error)),
        falsifier="Under exact shared bias with no offset, a gap above twice the error "
                  "bound contradicts the model. It cannot identify R.",
        limits="All bounds are hypothetical. No empirical calibration, margin or biological "
               "decision. In a future design, link counts and both assays within mouse and region.",
    )


def _d04(reference, rows):
    """Fixed control-profile geometry. Do not infer weights or join cohorts."""
    regions = reference["regions"]
    strata = reference["opsin_strata"]["groups"]
    if reference["genes"] != ["Gnat2", "Cnga3", "Pde6c"]:
        raise ValueError("Unexpected reference panel")
    spans = {}
    for key, i, j in (("GC", 0, 1), ("GP", 0, 2), ("CP", 1, 2)):
        # A ratio of mixtures is a weighted average of component ratios,
        # with weights proportional to each denominator contribution.
        def span(groups):
            logs = [math.log2(g["means"][i]/g["means"][j]) for g in groups]
            return max(logs) - min(logs)

        values = [row[key] for row in rows]
        # One reference baseline shared by all shifts must itself be attainable.
        needed = max(0, max(values)) - min(0, min(values))
        spans[key] = dict(
            regions=span(regions.values()), strata=span(strata.values()),
            omit_one={s: span(v for k, v in strata.items() if k != s) for s in strata},
            minimum_abs_shift=min(map(abs, values)), common_baseline_span_needed=needed,
        )
    # A constructive CP example using just two profiles and one common
    # baseline. These freely chosen weights are not inferred compositions.
    pairs = {k: v["means"][1:] for k, v in strata.items()}
    low, *_, high = sorted(pairs, key=lambda k: pairs[k][0]/pairs[k][1])
    c0, p0 = pairs[low]
    c1, p1 = pairs[high]
    anchor = math.sqrt((c0/p0)*(c1/p1))

    def high_weight(shift):
        ratio = anchor * 2**shift
        return (ratio*p0 - c0)/((c1 - c0) - ratio*(p1 - p0))

    witness = dict(low=low, high=high, baseline=high_weight(0),
                   comparisons=[dict(added=row["added"], weight=high_weight(row["CP"]))
                                for row in rows])
    return dict(
        id="OBS-D04-1", level="F2", scope="Post hoc comparison of scales",
        series="GSE203481", unit="P21 reporter-control cone, SMART-Seq CPM",
        cells=sum(r["cells"] for r in regions.values()), animal_n=reference["animal_n"],
        clinical_n=0, eligible=False, spans=spans, comparator_witness=witness,
        assumption="Fixed means mixed on the linear scale. Each ratio evaluated separately, "
                   "with a common baseline and freely varying comparison weights.",
        falsifier="An absolute shift larger than the span is impossible under those fixed profiles.",
        limits="Different controls, animals and technologies. No joint fit to nested selections, "
               "calibration, disease bound or independent test.",
    )


def report():
    """Return a fresh JSON-ready report. Fail closed on source drift."""
    inputs = _sources()
    d03 = _d03(inputs[E4])
    return dict(
        version=1, base=BASE, seed=None, clinical_n=0,
        method="Deterministic aggregate arithmetic, Python standard library",
        reference="CPython 3.12.14", command="python -m retina_discovery.observatory_analysis",
        sources=[dict(path=p, sha256=d, lines=lines) for p, (d, lines) in SOURCES.items()],
        d03=d03, d02=_d02(), d04=_d04(inputs[REGIONAL], d03["rows"]),
    )


if __name__ == "__main__":
    print(json.dumps(report(), allow_nan=False, indent=2, sort_keys=True))
