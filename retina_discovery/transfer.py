"""D01 point prediction and group-contrast evaluation. No access to external files."""

from math import log2
from hashlib import sha256
from pathlib import Path
from statistics import fmean

import numpy as np

from retina_matrix.validation import check, digest
from . import DOCS

TRAIN = "GSE169527"
TEST = "GSE334684"
RODS = ("Gnat1", "Cnga1", "Pde6a")
CONES = ("Gnat2", "Cnga3", "Pde6c")
ARMS = {
    "WT24": ["G764.01_B6_cont", "G764.02_B6_cont"],
    "rd10": [f"G764.0{i}_rd10_cont" for i in (6, 7, 8)],
    "WT18": [f"C{i}" for i in (1, 2, 3, 5, 6)],
    "P23H18": [f"D{i}" for i in range(1, 7)],
    "WT12": [f"A{i}" for i in range(2, 7)],
    "P23H12": [f"B{i}" for i in range(1, 7)],
}
SEED = 4701
DRAWS = 10000


def libraries(series):
    check(series in (TRAIN, TEST), "Unknown study")
    return [lib for arm, names in ARMS.items()
            if (arm in ("WT24", "rd10")) == (series == TRAIN) for lib in names]


def panel(counts):
    """Log ratios in matched families. Equal weights make library size cancel."""
    check(set(counts) == set(RODS + CONES) and
          all(type(x) is int and x > 0 for x in counts.values()), "Incomplete marker panel")
    return [log2(counts[r]) - log2(counts[c]) for r, c in zip(RODS, CONES, strict=True)]


def simulate(rod_factor, cone_factor):
    check(rod_factor > 0 and cone_factor > 0, "Positive factors required")
    return log2(rod_factor) - log2(cone_factor)


def controls():
    base = dict.fromkeys(RODS + CONES, 4)
    half = base | dict.fromkeys(RODS, 2)
    both = dict.fromkeys(base, 2)

    def change(obs):
        return fmean(panel(obs)) - fmean(panel(base))

    check(change(both) == simulate(.5, .5) == 0 and change(half) == simulate(.5, 1) == -1,
          "Control failure")
    return dict(equal_scaling=change(both), rod_halving=change(half))


def values(study, accession, omit=None):
    check(study["series"] == accession and set(study["ratios"]) == set(libraries(accession)),
          "Unexpected cohort")
    result = {}
    for name, row in study["ratios"].items():
        check(type(row) is list and len(row) == 3 and
              all(type(x) in (float, int) and np.isfinite(x) for x in row), "Invalid log ratios")
        result[name] = fmean(x for i, x in enumerate(row) if i != omit)
    return result


def contrast(control, disease):
    return fmean(disease) - fmean(control)


def arm_values(records):
    return [[records[name] for name in ids] for ids in ARMS.values()]


def forecast(training):
    """No target values or calibration. Fixed unit gain on the training contrast."""
    data = values(training, TRAIN)
    check(training["source_sha256"] ==
          "c23b941a43cbafd45c6b7bddffb7b06adfae18d7d4826c47f6238b6b9e33a030",
          "Unexpected training release")
    d = contrast(*[[data[name] for name in ARMS[a]] for a in ("WT24", "rd10")])
    return dict(study="D01", question="Q08", scope="retrospective", level="F2",
                protocol_sha256=sha256((DOCS / "PROTOCOL.md").read_bytes()).hexdigest(),
                model_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                training_sha256=digest(training), train=TRAIN, calibration=[], test=TEST,
                arms=ARMS, rods=list(RODS), cones=list(CONES), controls=controls(),
                outcome="P18 mutant minus WT, log2 rod/cone RNA balance",
                reference=0, prediction=d, attenuated=d / 2, factor=2 ** d,
                seed=SEED, draws=DRAWS)


def gain(y, d):
    return abs(y) - abs(y - d)


def interval(samples):
    return np.quantile(samples, [.025, .975]).tolist()


def decision(bounds):
    lo, hi = bounds
    if hi < 0:
        return "REFUTED"
    if lo > 0:
        return "SUPPORTED_IN_COMPARISON"
    return "INDETERMINATE"


def sensitivity(training, test, arms):
    families = {}
    for i, names in enumerate(zip(RODS, CONES, strict=True)):
        a, b, c, d, _, _ = arm_values(values(training, TRAIN, i) | values(test, TEST, i))
        x, y = contrast(a, b), contrast(c, d)
        families["/".join(names)] = dict(prediction=x, observed=y, gain=gain(y, x))
    deletion = []
    for j, row in enumerate(arms[:4]):
        for i in range(len(row)):
            a, b, c, d = [r[:i] + r[i+1:] if k == j else r for k, r in enumerate(arms[:4])]
            deletion.append(gain(contrast(c, d), contrast(a, b)))
    return dict(omit_family=families, omit_library_gain=[min(deletion), max(deletion)])


def evaluate(training, test, frozen):
    """Replay an F2 contrast. Matrix prospective eligibility is never requested."""
    check(digest(forecast(training)) == digest(frozen), "Frozen prediction mismatch")
    x, y = values(training, TRAIN), values(test, TEST)
    check(set(x).isdisjoint(y) and len(y) == sum(len(ARMS[k]) for k in
          ("WT12", "P23H12", "WT18", "P23H18")), "Overlapping partitions or ages")
    check(training["source_sha256"] != test["source_sha256"], "Duplicate source")
    arms = arm_values(x | y)
    d = frozen["prediction"]
    check(abs(simulate(frozen["factor"], 1) - d) < 1e-12, "Simulation mismatch")
    primary, early = contrast(*arms[2:4]), contrast(*arms[4:])
    rng = np.random.Generator(np.random.PCG64(SEED))
    a, b, c, e, f, g = [rng.choice(row, (DRAWS, len(row))).mean(axis=1) for row in arms]
    obs, secondary = e - c, g - f
    bounds = interval(gain(obs, d))
    stress = sensitivity(training, test, arms)
    gains = [r["gain"] for r in stress["omit_family"].values()] + stress["omit_library_gain"]
    return dict(study="D01", level="F2", clinical_n=0, eligible=False,
                forecast_sha256=digest(frozen), test_sha256=digest(test),
                n_libraries={name: len(row) for name, row in ARMS.items()},
                prediction=d, observed=primary, observed_ci=interval(obs),
                error=abs(primary-d), reference_error=abs(primary),
                attenuated_error=abs(primary-d/2), gain=gain(primary, d),
                gain_ci=bounds, refit_gain_ci=interval(gain(obs, b-a)),
                verdict=decision(bounds), sensitivity=stress,
                gain_sign_stable=all(v * gain(primary, d) > 0 for v in gains),
                p12=early, p12_ci=interval(secondary), age_change=primary-early,
                age_change_ci=interval(obs-secondary), causal="INDETERMINATE")
