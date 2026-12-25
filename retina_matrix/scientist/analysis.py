"""F1 inference using only instrument readings and allocations unblinded after QC."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import fmean

from retina_lab.core.identity import stream

PLAN = {
    "estimand": (
        "Treatment minus negative control in a.u. at the primary model and time. Average "
        "valid readings (ok and zero) per animal, then animals per arm and batch. Average "
        "contrasts with equal weight per batch. Require complete QC and at least two evaluable "
        "animals per arm in every batch."
    ),
    "baseline": (
        "Compare zero contrast with a constant effect estimated from the other batches. "
        "Compute MAE leaving out one batch at a time. Gain = null MAE − model MAE."
    ),
    "rivals": (
        "If supplied, score fixed contrast predictions in a.u. by mean absolute error across "
        "new batches. This diagnostic does not change the primary rule."
    ),
    "interval": (
        "Nominal 95% CI using interpolated hierarchical bootstrap percentiles. "
        "Resample whole batches and, for each draw, animals within arms. "
        "Use the study seed with a separate stream for each contrast."
    ),
    "sensitivity": (
        "In a.u., omit one batch at a time, propagate ±1.96 standard errors with doubled "
        "technical noise plus one resolution step, and impute extremes of the clipped instrument "
        "scale. Missing readings range from zero to saturation, readings below detection from "
        "zero to the detection limit, and saturated readings stay at the ceiling. These are "
        "separate scenarios without joint coverage guarantees."
    ),
    "controls": (
        "If present, the positive control contrast against the negative must exclude zero in "
        "the same direction in the CI and all scenarios, or the study is blocked. With a sham arm, "
        "corroboration also requires treatment minus sham to exclude zero in the predicted direction."
    ),
    "decision": (
        "Multiply contrasts by +1 for increase and −1 for decrease. REFUTED if the entire CI and "
        "all three scenarios fall below the margin. CORROBORATED_IN_SILICO if all exceed it, "
        "MAE gain is positive and controls pass. Ties (absolute tolerance 1e-12 a.u.) or "
        "disagreement yield INCONCLUSIVE. QC failure, insufficient samples or positive control "
        "failure yield BLOCKED_BY_DATA."
    ),
}

_EPS = 1e-12
_STATUSES = ("ok", "zero", "abaixo_ld", "ausente", "saturado")


def _passed(p, qc):
    keys = {(b, m) for b in range(1, p["batches"] + 1) for m in p["models"]}
    for row in qc:
        key = row["batch"], row["model"]
        if type(row["batch"]) is not int or key not in keys or type(row["passed"]) is not bool:
            raise ValueError("Duplicate QC record or inconsistent study design.")
        keys.remove(key)
    return not keys and all(row["passed"] for row in qc)


def _animals(p, readings, allocation):
    """One observation per technical replicate, including explicit missing values."""
    groups = {g["name"] for g in p["groups"]}
    primary = p["primary"]
    batches, samples, counts = {}, defaultdict(dict), Counter()
    for r in readings:
        if (r["model"], r["time"]) != (primary["model"], primary["time"]):
            continue
        animal, batch, tech = r["animal"], r["batch"], r["technical"]
        if (
            animal not in allocation
            or allocation[animal] not in groups
            or type(batch) is not int
            or not 1 <= batch <= p["batches"]
            or batches.setdefault(animal, batch) != batch
            or type(tech) is not int
            or not 1 <= tech <= p["technical"]
            or tech in samples[animal]
        ):
            raise ValueError("Pseudoreplication or invalid animal or batch ID.")
        status, value = r["status"], r["value"]
        inst = p["instrument"]
        if (
            r["unit"] != "u.a."
            or status not in _STATUSES
            or (value is not None and (type(value) not in (int, float) or not isfinite(value)))
            or (
                status == "ok" and (value is None or not inst["lod"] <= value <= inst["saturation"])
            )
            or (status == "zero" and value != 0)
            or (status not in ("ok", "zero") and value is not None)
        ):
            raise ValueError("Reading incompatible with the scale, status or unit of the instrument.")
        samples[animal][tech] = r
        counts[status] += 1

    expected = p["n_per_group"] // p["batches"]
    cells = defaultdict(list)
    if set(samples) != set(allocation):
        raise ValueError("Allocation does not correspond to the measured units.")
    for animal in sorted(samples):
        if len(samples[animal]) != p["technical"]:
            raise ValueError("Technical reading omitted. Record missing values explicitly.")
        rows = [r for _, r in sorted(samples[animal].items())]
        cells[batches[animal], allocation[animal]].append(rows)
    if len(cells) != p["batches"] * len(groups) or any(len(c) != expected for c in cells.values()):
        raise ValueError("Animal counts by batch differ from preregistration.")
    return cells, {s: counts[s] for s in _STATUSES}


@dataclass(frozen=True)
class _Cell:
    values: list  # a mean per evaluable animal
    low: float  # scenarios with all the animals planned
    high: float
    variance: float  # Technical noise contribution to arm mean in batch


def _summarize(samples, inst):
    observed, low, high = [], [], []
    variance = 0.0
    ceiling = inst["saturation"]
    bounds = {
        "ausente": (0, ceiling),
        "abaixo_ld": (0, inst["lod"]),
        "saturado": (ceiling, ceiling),
    }
    for rows in samples:
        values = [r["value"] for r in rows if r["value"] is not None]
        if values:
            observed.append(fmean(values))
            # Local approximation on the measured scale without observing latent signal.
            variance += (
                sum((2 * inst["noise"] * (1 + abs(v))) ** 2 for v in values) / len(values) ** 2
            )
        for r in rows:
            lo, hi = bounds.get(r["status"], (r["value"], r["value"]))
            low.append(lo)
            high.append(hi)
    # Each animal has the same number of readings recorded, including those missing.
    return _Cell(observed, fmean(low), fmean(high), variance / max(1, len(observed)) ** 2)


def _interval(p, pairs, address):
    rng = stream(p["seed"], "scientist-bootstrap", address)

    def sample_mean(values):
        return fmean(rng.choices(values, k=len(values)))

    draws = sorted(
        fmean(
            sample_mean(a.values) - sample_mean(b.values)
            for a, b in rng.choices(pairs, k=len(pairs))
        )
        for _ in range(p["bootstrap"])
    )

    def percentile(q):
        i = q * (len(draws) - 1)
        j = int(i)
        return draws[j] + (i - j) * (draws[j + 1] - draws[j])

    return [percentile(0.025), percentile(0.975)]


def _contrast(p, cells, left, right, address):
    pairs = [(cells[b, left], cells[b, right]) for b in range(1, p["batches"] + 1)]
    effects = [fmean(a.values) - fmean(b.values) for a, b in pairs]
    effect = fmean(effects)
    omitted = [fmean(effects[:i] + effects[i + 1 :]) for i in range(len(effects))]
    null_mae = fmean(map(abs, effects))
    model_mae = fmean(abs(y - prediction) for y, prediction in zip(effects, omitted))
    se = sqrt(sum(a.variance + b.variance for a, b in pairs)) / len(pairs)
    delta = 1.96 * se + p["instrument"]["resolution"]
    return {
        "effect": effect,
        "ci": _interval(p, pairs, address),
        "batch_effects": effects,
        "baseline": {"null_mae": null_mae, "model_mae": model_mae, "gain": null_mae - model_mae},
        "sensitivity": {
            "batch": [min(omitted), max(omitted)],
            "noise": [effect - delta, effect + delta],
            "missing": [
                fmean(a.low - b.high for a, b in pairs),
                fmean(a.high - b.low for a, b in pairs),
            ],
        },
    }


def _range(contrast, sign):
    bounds = [contrast["ci"], *contrast["sensitivity"].values()]
    values = [sign * x for pair in bounds for x in pair]
    return min(values), max(values)


def analyze(p, run, allocation):
    """Keep original contrast signs. Only the decision uses the preregistered direction."""
    result = {
        "unit": "u.a.",
        "verdict": "BLOQUEADO_POR_DADOS",
        "effect": None,
        "ci": None,
        "n": {},
        "counts": {},
        "controls": {},
        "controls_ci": {},
        "controls_sensitivity": {},
        "baseline": None,
        "sensitivity": None,
        "batch_effects": [],
    }
    if not _passed(p, run["qc"]):
        return result | {"reason": "QC incomplete or failed. Allocation remains blinded."}
    if not isinstance(allocation, dict):
        raise TypeError("Analysis requires controlled unblinding.")

    samples, result["counts"] = _animals(p, run["readings"], allocation)
    cells = {k: _summarize(v, p["instrument"]) for k, v in samples.items()}
    arms = {g["role"]: g["name"] for g in p["groups"]}
    for name in arms.values():
        result["n"][name] = sum(len(c.values) for (_, g), c in cells.items() if g == name)
    if any(len(c.values) < 2 for c in cells.values()):
        return result | {
            "reason": "Fewer than two evaluable animals in at least one arm within a batch."
        }

    for name in arms.values():
        result["controls"][name] = fmean(
            fmean(c.values) for (_, g), c in cells.items() if g == name
        )
    treatment, negative = arms["treatment"], arms["negative"]
    primary = p["primary"]
    sign = 1 if primary["direction"] == "increase" else -1
    if "positive" in arms:
        positive = _contrast(p, cells, arms["positive"], negative, "positive")
        result["controls_ci"]["positive"] = positive["ci"]
        result["controls_sensitivity"]["positive"] = positive["sensitivity"]
        low, high = _range(positive, 1)
        if low <= _EPS and high >= -_EPS:
            return result | {
                "reason": "The positive and negative controls are not reliably separated."
            }

    result.update(_contrast(p, cells, treatment, negative, "primary"))
    if p.get("rivals"):
        result["rival_mae"] = {
            name: fmean(abs(y - forecast) for y in result["batch_effects"])
            for name, forecast in p["rivals"].items()
        }
    specific = True
    if "sham" in arms:
        sham = _contrast(p, cells, treatment, arms["sham"], "sham")
        result["controls_ci"]["sham"] = sham["ci"]
        result["controls_sensitivity"]["sham"] = sham["sensitivity"]
        specific = _range(sham, sign)[0] > _EPS

    low, high = _range(result, sign)
    margin = primary["margin"]
    if high < margin - _EPS:
        return result | {
            "verdict": "REFUTADO",
            "reason": "The CI and sensitivity analyses exclude the predicted minimum effect versus the negative control.",
        }
    if low <= margin + _EPS:
        reason = "The CI and sensitivity analyses do not consistently separate the effect from the margin."
    elif not specific:
        reason = "The sham comparison does not support a specific effect in the predicted direction."
    elif result["baseline"]["gain"] <= _EPS:
        reason = "The estimated effect does not outperform zero contrast in held-out batches."
    else:
        return result | {
            "verdict": "CORROBORADO_IN_SILICO",
            "reason": "The CI and all scenarios exceed the margin, and prediction beats the null in held-out batches.",
        }
    return result | {"verdict": "INCONCLUSIVO", "reason": reason}
