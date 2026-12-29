"""Locked Cycle 4 contracts, outcome-blind votes and equal-animal contrasts."""

from fractions import Fraction
from hashlib import sha256
from math import log2, prod
import re

from retina_matrix.validation import parse

from . import DATA

LOCKS = {
    "g4_protocol": "2992807ed6c87a98dc0286e4b5aa83544b8a9c3ab582b46e8090aa133befeedb",
    "g6_protocol": "da7e268102866bdba4eda8b8e628f040e3076793b33cc002b3df41c35d556c33",
}


def locked(path, expected):
    raw = (DATA / path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Changed Cycle 4 dependency {path}")
    return parse(raw)


G4, G6 = (locked(f"cycle4/{key}.json", digest) for key, digest in LOCKS.items())
QC = G4["qc"]
LIMITS = G4["limits"]
GENES = G4["genes"]
RULES = G4["rules"]
TARGETS = tuple(g for panel in GENES.values() for g in panel)
MARKERS = frozenset(g for rule in G4["markers"].values()
                    for groups in rule.values() for group in groups for g in group)
if MARKERS.intersection(TARGETS) or len(set(TARGETS)) != 6:
    raise ValueError("Outcome leakage in vote contract")


class Invalid(ValueError):
    """A non-identifying input failure code, safe to emit in aggregate reports."""


def require(ok, code):
    if not ok:
        raise Invalid(code)


def fields(record, keys, code="SCHEMA"):
    require(isinstance(record, dict) and record.keys() == set(keys), code)


def integer(value, minimum=0):
    return type(value) is int and minimum <= value <= 2**63 - 1


def is_digest(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value) is not None


def sealed(raw, expected):
    require(is_digest(expected) and sha256(raw).hexdigest() == expected, "CHECKSUM")
    return parse(raw)


def blocked(plan, error):
    return {"status": plan["decision"]["blocked"],
            "reason": str(error) if isinstance(error, Invalid) else "MALFORMED_INPUT"}


def classify(detected):
    """Only accept a set of positive marker names from the non-outcome projection."""
    require(detected <= MARKERS, "CIRCULAR_OR_UNKNOWN_MARKER")
    calls = {}
    for rule, panels in G4["markers"].items():
        hits = [kind for kind, votes in panels.items()
                if sum(bool(detected.intersection(group)) for group in votes) >= G4["votes"]]
        if len(hits) > 1:
            return None
        calls[rule] = hits[0] if hits else None
    a, b = calls.values()
    if a and b and a != b:
        return None
    return dict(calls, agreement=a if a == b else None)


def coverage(cells, total, counts):
    require(cells >= QC["cells_min"] and total >= QC["pool_umi_min"]
            and min(counts) >= QC["each_target_min"], "CLASS_COVERAGE")
    return tuple(Fraction(int(c), int(total)) for c in counts)


def pair_score(case, control):
    """Keep the exact ratios until the final log. A pair is two animals."""
    ratios = {}
    for kind in GENES:
        ratios[kind] = [a / b for a, b in zip(case[kind], control[kind], strict=True)]
    g, c, p = ratios["cone"]
    return {"S": g*g/(c*p), "Gnat2": g, "D": prod(ratios["rod"])/prod(ratios["cone"]),
            "rod": prod(ratios["rod"]), "cone": prod(ratios["cone"])}


def contrasts(pairs):
    # Products, not pooled UMIs, give every pair equal weight, regardless of depth.
    exact = [pair_score(case, control) for case, control in pairs]
    powers = {"S": 2, "Gnat2": 1, "D": 3, "rod": 3, "cone": 3}
    by_pair = [{k: log2(row[k])/p for k, p in powers.items()} for row in exact]
    result = {}
    for key, power in powers.items():
        ratio = prod(row[key] for row in exact)
        # A large external cohort can take a rational product outside float range.
        bits = ratio.numerator.bit_length() - ratio.denominator.bit_length()
        shift = (log2(ratio) if abs(bits) < 1023
                 else log2(ratio.numerator) - log2(ratio.denominator))
        result[key] = shift / (len(exact)*power)
    d = result["D"]
    result["ordering"] = ("tie_band" if abs(d) <= LIMITS["ordering_band"]
                          else "rod_lower" if d < 0 else "cone_lower")
    return result, by_pair


def mixture_rival(case, control, observed):
    """Hold WT per-cell outcomes fixed and change only the observed stratum weights."""
    a, b = case["strata"], control["strata"]
    wa = Fraction(a[0][0], a[0][0]+a[1][0])
    wb = Fraction(b[0][0], b[0][0]+b[1][0])
    if abs(wa-wb) < Fraction(str(LIMITS["composition_shift_min"])):
        return False
    if any(n < LIMITS["stratum_min"] or min(counts) == 0 for n, counts in a+b):
        return True

    def ratio(w):
        x, y, z = [w * Fraction(m, b[0][0]) + (1-w) * Fraction(s, b[1][0])
                   for m, s in zip(b[0][1], b[1][1], strict=True)]
        return x*x/(y*z)

    predicted = log2(ratio(wa)/ratio(wb))/2
    return abs(observed - predicted) <= LIMITS["mixture_fit_max"]
