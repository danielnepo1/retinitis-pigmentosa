"""D01-E1. Post hoc comparisons of paired marker families in mouse bulk RNA."""

from hashlib import sha256
from statistics import fmean

import numpy as np

from retina_matrix.validation import check, digest, number
from . import DOCS, read
from .extract import RECEIPTS, extract
from .transfer import ARMS, CONES, RODS, TEST, TRAIN, interval

SEED, DRAWS = 4702, 10000
FAMILIES = [f"{r}/{c}" for r, c in zip(RODS, CONES, strict=True)]
# Mutant minus control at each age. The last row compares separate cross sections.
WEIGHTS = {
    "rd10_P24": {"rd10": 1, "WT24": -1},
    "P23H_P18": {"P23H18": 1, "WT18": -1},
    "P23H_P12": {"P23H12": 1, "WT12": -1},
    "P18_minus_P12": {"P23H18": 1, "WT18": -1, "P23H12": -1, "WT12": 1},
}
# Header suffix 23CT7NLT4_L4 in the checksum-locked release (D01 REVIEW.md).
EXCLUDE_P18 = {"D2", "D3"}


def _metadata():
    protocol = (DOCS / "HETEROGENEITY.md").read_bytes().partition(b"## Results\n")[0]
    return dict(study="D01-E1", level="F2", scope="post_hoc", clinical_n=0,
                eligible=False, causal="INDETERMINATE", unit="log2 contrast",
                parent_sha256=digest(read("result")), protocol_sha256=sha256(protocol).hexdigest(),
                sources=RECEIPTS.copy(), n_libraries={k: len(v) for k, v in ARMS.items()},
                seed=SEED, draws=DRAWS, marker_order=FAMILIES.copy())


def _h(row):
    return row[0] - (row[1] + row[2]) / 2


def _stable(h, ci, omit_library, without_suffix, **_):
    bounds = ci + omit_library
    if without_suffix is not None:
        bounds.append(without_suffix)
    return all(x * h > 0 for x in bounds)


def _contrasts(ratios):
    """Pair before resampling, preserving all covariance between markers."""
    rng = np.random.Generator(np.random.PCG64(SEED))
    h = {name: _h(row) for name, row in ratios.items()}
    families, means, draws, deleted = {}, {}, {}, {}
    for arm, ids in ARMS.items():
        families[arm] = np.mean([ratios[i] for i in ids], axis=0)
        values = [h[i] for i in ids]
        means[arm] = fmean(values)
        draws[arm] = rng.choice(values, size=(DRAWS, len(ids))).mean(axis=1)
        deleted[arm] = [fmean(values[:i] + values[i+1:]) for i in range(len(ids))]
    restricted = fmean(h[i] for i in ARMS["P23H18"] if i not in EXCLUDE_P18)

    results = {}
    for key, weights in WEIGHTS.items():
        def contrast(data):
            return sum(sign * data[arm] for arm, sign in weights.items())

        drops = [contrast(means | {arm: mean}) for arm in weights for mean in deleted[arm]]
        row = dict(families=contrast(families).tolist(), h=contrast(means),
                   ci=interval(contrast(draws)), omit_library=[min(drops), max(drops)],
                   without_suffix=contrast(means | {"P23H18": restricted})
                   if "P23H18" in weights else None)
        results[key] = dict(row, stable=_stable(**row))
    return results


def run(rd10, p23h):
    """Recompute only from the two external count archives already used in D01."""
    training, test = extract(TRAIN, rd10), extract(TEST, p23h)
    check(digest(training) == read("prediction")["training_sha256"]
          and digest(test) == read("result")["test_sha256"], "D01 panel mismatch")
    result = dict(_metadata(), contrasts=_contrasts(training["ratios"] | test["ratios"]))
    verify(result)
    return result


def verify(result):
    """Offline aggregate consistency only. Reproduce intervals and deletions with run()."""
    check(type(result) is dict, "Invalid D01-E1 report")
    data = result.copy()
    rows = data.pop("contrasts", None)
    check(digest(data) == digest(_metadata()) and type(rows) is dict and rows.keys() == WEIGHTS.keys(),
          "D01-E1 metadata or comparisons changed")
    parent = read("result")
    outcomes = ("prediction", "observed", "p12", "age_change")
    fields = {"families", "h", "ci", "omit_library", "without_suffix", "stable"}
    for key, outcome in zip(WEIGHTS, outcomes, strict=True):
        r = rows[key]
        check(type(r) is dict and r.keys() == fields, "Invalid D01-E1 fields")
        fam, suffix = r["families"], r["without_suffix"]
        check(type(fam) is list and len(fam) == 3 and all(map(number, fam)) and number(r["h"])
              and (number(suffix) if "P23H18" in WEIGHTS[key] else suffix is None),
              "Invalid D01-E1 estimate")
        check(abs(fmean(fam) - parent[outcome]) < 1e-12 and abs(_h(fam) - r["h"]) < 1e-12,
              "D01-E1 contrast mismatch")
        for limits in (r["ci"], r["omit_library"]):
            check(type(limits) is list and len(limits) == 2 and all(map(number, limits))
                  and limits[0] <= limits[1], "Invalid D01-E1 interval")
        lo, hi = r["omit_library"]
        check(lo - 1e-12 <= r["h"] <= hi + 1e-12, "D01-E1 deletion mismatch")
        check(r["stable"] is _stable(**r), "D01-E1 stability mismatch")
        if outcome in ("prediction", "observed"):
            for family, shift in zip(FAMILIES, fam, strict=True):
                omit = parent["sensitivity"]["omit_family"][family][outcome]
                check(abs(shift - (3 * parent[outcome] - 2 * omit)) < 1e-12,
                      "D01-E1 marker mismatch")
    age, late, early = rows["P18_minus_P12"], rows["P23H_P18"], rows["P23H_P12"]
    # A deletion changes only one of the two cross sections.
    lower = min(late["omit_library"][0] - early["h"], late["h"] - early["omit_library"][1])
    upper = max(late["omit_library"][1] - early["h"], late["h"] - early["omit_library"][0])
    check(all(abs(d - (a-b)) < 1e-12 for d, a, b in
              zip(age["families"], late["families"], early["families"], strict=True))
          and abs(age["omit_library"][0] - lower) < 1e-12
          and abs(age["omit_library"][1] - upper) < 1e-12
          and abs(age["without_suffix"] - (late["without_suffix"] - early["h"])) < 1e-12,
          "D01-E1 age comparison mismatch")
