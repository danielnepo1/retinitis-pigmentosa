"""D02 metadata screen and F1 measurement design. No study outcomes or acquisition."""

from dataclasses import dataclass
from decimal import Decimal

import numpy as np

from retina_matrix.validation import check, exact, number, text

from . import read


def _contrast(value):
    check(number(value), "Expected a finite log2 contrast")
    return value


def _interval(pair):
    check(isinstance(pair, (list, tuple)) and len(pair) == 2, "Expected two bounds")
    lo, hi = map(_contrast, pair)
    check(lo <= hi, "Reversed interval")
    return lo, hi


def simulate(c, r, b, e=0):
    """Generate a synthetic bulk log2 contrast with specified measurement error."""
    return _contrast(sum(map(_contrast, (c, r, b, e))))


def residual(y, c, b):
    """Conditional R + e given bulk, composition and assumed bias contrasts."""
    return _contrast(_contrast(y) - _contrast(c) - _contrast(b))


@dataclass(frozen=True)
class SyntheticRule:
    """Fix the tolerance and nuisance range before comparing synthetic intervals."""

    margin: float | None
    bias: tuple[float, float] | None

    def __post_init__(self):
        if self.margin is not None:
            check(_contrast(self.margin) > 0, "A margin must be positive")
        if self.bias is not None:
            object.__setattr__(self, "bias", _interval(self.bias))

    def assess(self, paired_interval, *, controls_passed):
        """Widen a paired Y−C interval for all allowed B. No probability model."""
        check(type(controls_passed) is bool, "Controls must be explicitly assessed")
        out = dict(level="F1", clinical_n=0, eligible=False, state="BLOCKED",
                   margin=self.margin, bias=None if self.bias is None else list(self.bias),
                   controls_passed=controls_passed, paired_interval=None, bounds=None)
        if paired_interval is None:
            return out
        out["paired_interval"] = list(_interval(paired_interval))
        if self.bias is None:
            return out
        # Compare the supplied decimal endpoints before rounding for display.
        low, high, b_min, b_max = (Decimal(str(x)) for x in (*paired_interval, *self.bias))
        lo, hi = low - b_max, high - b_min
        out["bounds"] = [_contrast(float(lo)), _contrast(float(hi))]
        if controls_passed and self.margin is not None:
            delta = Decimal(str(self.margin))
            if -delta <= lo and hi <= delta:
                out["state"] = "WITHIN_MARGIN"
            elif hi < -delta or lo > delta:
                out["state"] = "OUTSIDE_MARGIN"
            else:
                out["state"] = "INDETERMINATE"
        return out


def _design(*rows):
    """A parameter is unique iff its column adds rank to the remaining columns."""
    rank = int(np.linalg.matrix_rank(rows))
    identified = [key for i, key in enumerate("CRB")
                  if np.linalg.matrix_rank(np.delete(rows, i, axis=1)) < rank]
    return dict(rows=list(rows), rank=rank, identified=identified)


def analyze():
    """Synthetic same-stage sensitivities. Every example is arbitrary."""
    y, c, r, b = [1, 1, 1], [1, 0, 0], [0, 1, 0], [0, 0, 1]
    designs = dict(bulk=_design(y), repeat_bulk=_design(y, y), counts=_design(y, c),
                   shared_bias=_design(y, c, [0, 1, 1]), bias_control=_design(y, c, b),
                   per_cell=_design(y, c, r))
    example = dict(Y=simulate(-0.5, -0.5, 0), C=-0.5, B=0)
    example["residual"] = residual(example["Y"], example["C"], example["B"])
    return dict(
        level="F1", clinical_n=0, eligible=False, unit="log2 contrast",
        equation="Y = C + R + B + e", columns=["C", "R", "B"], designs=designs,
        bulk_rank=designs["bulk"]["rank"], counts_rank=designs["counts"]["rank"],
        joint_rank=designs["bias_control"]["rank"], example=example,
        sensitivity=SyntheticRule(margin=None, bias=(-0.25, 0.25)).assess(
            (-0.625, -0.375), controls_passed=False),
    )


_MODALITIES = {"bulk_rna": "Bulk retinal RNA", "cell_rna": "Cell-resolved retinal RNA"}
_MISSING = [
    "Independent regional rod and cone counts",
    "Bulk and cell-resolved RNA linked to counts by animal, region, genotype and age",
    "Litter, pooling and batch information for independent replication",
    "Specificity controls and an independent bound on differential capture bias",
    "Repeatability data, prespecified equivalence margin and sample-size rule",
    "Independent custody and a new test cohort disjoint from development and calibration",
]


def screen():
    """Read the D02 metadata snapshot. This screen cannot register or release a test."""
    record = read("eligibility")
    exact(record, "study retrieved_utc scope excluded margin sample_size_rule candidates")
    check(record["study"] == "D02" and record["margin"] is None
          and record["sample_size_rule"] is None, "Unregistered D02 design")
    check(record["excluded"] == ["GSE169527", "GSE334684"], "Keep D01 sources excluded")
    seen = set(record["excluded"])
    candidates = []
    for row in record["candidates"]:
        exact(row, "id project url methods modality design reason use")
        check(all(map(text, row.values())) and row["id"] not in seen
              and row["modality"] in _MODALITIES and row["url"].startswith("https://")
              and row["methods"].startswith("https://"), "Invalid D02 metadata")
        seen.add(row["id"])
        missing = [name for key, name in _MODALITIES.items() if key != row["modality"]]
        candidates.append(dict(**row, eligible=False, missing=missing + _MISSING))
    check(candidates, "Empty D02 screen")
    return {**record, "candidates": candidates, "status": "PROPOSED", "gate": "BLOCKED",
            "eligible": False, "missing": list(_MISSING), "model": analyze()}
