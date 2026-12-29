"""D02-F1-C3. Enumerate synthetic measurement designs without opening any cohort."""

import hashlib
import itertools
import json
import math

import numpy as np

from retina_matrix.validation import check, number

from . import ROOT
from .composition import SyntheticRule

BASE = "baa4b3947c3aba157a94c667d43bb94c0d861bdf"
COLUMNS = ("C", "U", "M", "B")
# Latent composition, within-stratum regulation, mixture and differential bias.
TEMPLATES = {
    "A": [-1, 0, 0, 0],
    "B": [0, -1, 0, 0],
    "C": [0, 0, 0, -1],
    "D": [0, 0, -1, 0],
    "E": [-0.5, -0.25, -0.125, -0.125],
}
CHANNELS = {
    "Y": [1, 1, 1, 1],
    "K": [1, 0, 0, 0],
    "X": [0, 1, 1, 1],
    "Z": [0, 0, 0, 1],
    "W": [0, 0, 1, 0],
}
DESIGNS = (
    ("bulk", "Bulk only"),
    ("counts", "+ Independent counts"),
    ("class", "+ Class RNA with shared bias"),
    ("calibrated", "+ Independent bias calibration"),
    ("stratified", "+ Independent mixture estimate"),
)
STRESS = ((0, 0), (0.125, 0.125), (0.25, 0.25), (0.5, 0.5), (0.5, 0.25))


def required_per_arm(width_sd, bias_fraction):
    """Known common SD, balanced independent arms. Inputs are ratios."""
    check(number(width_sd) and width_sd > 0, "Positive total half-width in SD units required")
    check(number(bias_fraction) and bias_fraction >= 0, "Nonnegative bias fraction required")
    if bias_fraction >= 1:
        return None
    return math.ceil(2 * (1.96 / (width_sd * (1 - bias_fraction))) ** 2)


def _stress(expected, channels, radius, assumed):
    """Counts include all truths and error points, including every abstention."""
    calibrated = "Z" in channels
    counts = dict(total=0, correct=0, wrong=0, ambiguous=0, empty=0, covered=0,
                  residual_covered=0 if calibrated else None)
    errors = sorted({-radius, 0, radius})
    for key, readings in expected.items():
        _, u, m, _ = TEMPLATES[key]
        for noise in itertools.product(errors, repeat=len(channels)):
            observed = [x + e for x, e in zip(readings, noise, strict=True)]
            matches = [label for label, vector in expected.items()
                       if all(abs(x - y) <= assumed
                              for x, y in zip(observed, vector, strict=True))]
            counts["total"] += 1
            counts["covered"] += key in matches
            if calibrated:
                obs = dict(zip(channels, observed, strict=True))
                center = obs["Y"] - obs["K"] - obs["Z"]
                counts["residual_covered"] += abs(center - (u + m)) <= 3 * assumed
            if not matches:
                counts["empty"] += 1
            elif len(matches) > 1:
                counts["ambiguous"] += 1
            else:
                counts["correct" if key in matches else "wrong"] += 1
    return dict(error_radius=radius, assumed_radius=assumed, **counts)


def _design(size, design_id, title):
    channels = list(CHANNELS)[:size]
    rows = [CHANNELS[key] for key in channels]
    rank = int(np.linalg.matrix_rank(rows))
    targets = dict(zip(COLUMNS, np.eye(4).tolist(), strict=True), R=[0, 1, 1, 0])
    identified = [name for name, vector in targets.items()
                  if np.linalg.matrix_rank(rows + [vector]) == rank]
    expected = {key: [sum(x * y for x, y in zip(case, row, strict=True)) for row in rows]
                for key, case in TEMPLATES.items()}
    groups = {}
    for key, obs in expected.items():
        groups.setdefault(tuple(obs), []).append(key)
    return dict(id=design_id, title=title, channels=channels, rank=rank,
                identified=identified, expected=expected,
                collisions=[group for group in groups.values() if len(group) > 1],
                stress=[_stress(expected, channels, e, a) for e, a in STRESS])


def _illustrate(radius):
    return SyntheticRule(None, (-radius, radius)).assess(
        (-0.625, -0.375), controls_passed=False)


def run():
    paths = ("docs/discovery/cycle3/D02_PROTOCOL.md", "docs/discovery/COMPOSITION.md",
             "docs/discovery/PROTOCOL.md", "retina_discovery/composition.py",
             "retina_discovery/c3_bench.py")
    return dict(
        study="D02-F1-C3", version=1, date_utc="2026-12-28", base_sha=BASE,
        level="F1", clinical_n=0, eligible=False, seed=None, unit="synthetic log2 contrast",
        source=f"https://github.com/danielnepo1/retinitis-pigmentosa/tree/{BASE}",
        license="Local inputs only. See LICENSE, LICENSE-DOCS and NOTICE.",
        reference_environment="CPython 3.12.14, Linux x86-64 glibc 2.41, NumPy 2.3.5",
        command="python3 -m retina_discovery.c3_bench",
        inputs_sha256={path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                       for path in paths},
        columns=list(COLUMNS), templates=TEMPLATES, channels=CHANNELS,
        designs=[_design(i, key, title) for i, (key, title) in enumerate(DESIGNS, 1)],
        envelope=_illustrate(0.125), wider_envelope=_illustrate(0.5),
        precision=[dict(half_width_sd=h, bias_fraction=f, per_arm=required_per_arm(h, f))
                   for h in (1, 0.5, 0.25) for f in (0, 0.5, 1)],
    )


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2, allow_nan=False))
