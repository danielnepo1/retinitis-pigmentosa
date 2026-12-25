"""Construct and select designs without importing adapter responses."""

from math import erf, log2, sqrt
from statistics import variance

from retina_lab.core.identity import digest, encode, stream

from ..bench import MODELS, cost
from .protocol import UNITS, ProtocolSpec, require

ASSAYS = {
    "rho": "Compare surface and total RHO by flow cytometry in independent samples. "
    "Measure function in parallel to distinguish trafficking from activity.",
    "energy": "Track relative ATeam1.03 signal over time alongside an independent measure "
    "of energy status and a drift control. Fluorescence does not measure absolute ATP.",
    "tissue": "Quantify glial marker immunofluorescence in independent organoids with "
    "blinded cell type annotation and a separate functional outcome.",
    "progression": "Track outer nuclear layer thickness over time in independent retinal "
    "models and verify the structural signal with blinded terminal histology.",
}


def assay(primary):
    direction = primary["direction"]
    return (
        ASSAYS[primary["model"]] + " Preregister the scale, biological time window and "
        "assay-specific margin. Compare intervention and control in new batches. "
        f"A CI entirely beyond the margin in the direction of the predicted {direction} "
        "would support the prediction. A CI excluding that effect would refute it."
    )


def _claim(primary):
    endpoint = MODELS[primary["model"]]
    change = "increases" if primary["direction"] == "increase" else "decreases"
    return (
        f"the outcome “{endpoint}” {change} by more than {primary['margin']:g} a.u. "
        f"relative to control at {primary['time']:g} τ."
    )


def design_study(
    study_id,
    *,
    seed,
    model=None,
    factor=None,
    intensity=0.6,
    direction=None,
    margin=0.06,
    time=2,
    budget=None,
):
    """Generate a testable hypothesis pairing an intervention with a channel."""
    factors = {
        "chaperone": "a chaperone",
        "glia": "a glial intervention",
        "stress": "metabolic stress",
    }
    # Also seek relationships between channels, without consulting the implementation of the models.
    if factor is None:
        factor = stream(seed, "design", "factor").choice(sorted(factors))
    if model is None:
        model = stream(seed, "design", "endpoint").choice(sorted(MODELS))
    if direction is None:
        direction = "decrease" if factor == "stress" else "increase"
    require(
        model in MODELS and factor in factors and 0 < intensity <= 1, "Invalid channel or factor."
    )
    control = {
        "name": "vehicle",
        "role": "negative",
        "genotype": "mutant",
        "chaperone": 0,
        "stress": 0,
        "glia": 0,
        "start": 0,
        "end": 4,
    }
    treatment = control | {"name": "test", "role": "treatment"} | {factor: intensity}
    primary = {"model": model, "time": time, "direction": direction, "margin": margin}
    return ProtocolSpec(
        {
            "id": study_id,
            "seed": seed,
            "models": [model],
            "times": [0, time] if time else [0],
            "primary": primary,
            "hypothesis": f"With {factors[factor]} at dimensionless intensity {intensity:g}, "
            + _claim(primary),
            "groups": [control, treatment],
            "batches": 4,
            "n_per_group": 12,
            "technical": 2,
            "bootstrap": 1500,
            "budget": budget
            if budget is not None
            else {"credits": 1600, "animals": 120, "minutes": 1100},
        }
    )


def _information(means, sd):
    """I(model; contrast range) in bits, equal priors and common normal error."""
    a, b, c = sorted(means)
    cuts = [(a + b) / 2, (b + c) / 2]
    likelihoods = []
    for mu in means:
        lo, hi = (0.5 * (1 + erf((x - mu) / (sqrt(2) * sd))) for x in cuts)
        likelihoods.append([lo, hi - lo, 1 - hi])
    return sum(v * log2(v / (sum(col) / 3)) / 3 for col in zip(*likelihoods) for v in col if v > 0)


def _retention(k, probability):
    """Binomial probability of retaining at least two animals per arm and batch."""
    q = 1 - probability
    return max(0, 1 - q**k - k * probability * q ** (k - 1))


def _options(p, analysis, remaining):
    inst, primary = p["instrument"], p["primary"]
    effects = analysis["batch_effects"]
    between = variance(effects) if effects else 0
    sign = 1 if primary["direction"] == "increase" else -1
    constant = sign * primary["margin"]
    # The proportional rival may predict the opposite of the preregistered direction.
    amplitude = analysis["effect"]
    ref = next(g for g in p["groups"] if g["role"] == "negative")
    test = next(g for g in p["groups"] if g["role"] == "treatment")
    changes = {k: test[k] - ref[k] for k in ("stress", "chaperone", "glia") if test[k] != ref[k]}
    # When intensity does not vary, compare persistence with accumulation over time.
    for fraction in (0.25, 0.5, 0.75, 1.0):
        if not changes and primary["time"] == 0 and fraction != 1:
            continue
        scaled = {k: ref[k] + fraction * delta for k, delta in changes.items()}
        groups = [g | scaled if g is test else g for g in p["groups"]]
        endpoint = primary if changes else primary | {"time": primary["time"] * fraction}
        pred = {"null": 0, "constant": constant, "proportional": amplitude * fraction}
        plan = p | {
            "groups": groups,
            "times": [endpoint["time"]],
            "models": [primary["model"]],
            "primary": endpoint,
            "budget": remaining,
        }
        for batches in (3, 4, 6, 8, 12, 16, 20):
            for tech in (1, 2, 4):
                # Cost is affine in n. Find the largest balanced sample for this design.
                candidate = plan | {"batches": batches, "technical": tech, "n_per_group": 0}
                fixed = cost(candidate)
                one = cost(candidate | {"n_per_group": 1})
                limit = min((remaining[k] - fixed[k]) // (one[k] - fixed[k]) for k in remaining)
                k = min(limit, 200) // batches
                if k < 2:
                    continue
                n = k * batches
                candidate["n_per_group"] = n
                ok = 1 - inst["missing"] ** tech
                retention = _retention(k, ok) ** (len(groups) - 1)
                retention *= _retention(k, ok * (1 - inst["systematic_loss"]))
                success = (retention * (1 - inst["calibration_failure"])) ** batches
                var = inst["animal_sd"] ** 2 + (2 * inst["noise"]) ** 2 / tech
                sd = sqrt(2 * var / n + between / batches + inst["resolution"] ** 2 / 12)
                score = success * _information(pred.values(), sd)
                yield {
                    "protocol": candidate,
                    "cost": cost(candidate),
                    "fraction": fraction,
                    "axis": "intensity" if changes else "time",
                    "predictions": pred,
                    "se_ua": sd,
                    "p_usable": success,
                    "expected_bits": score,
                }


def select_next(p, analysis):
    spent = cost(p)
    remaining = {k: v - spent[k] for k, v in p["budget"].items()}
    if analysis["verdict"] == "BLOQUEADO_POR_DADOS":
        return {
            "units": UNITS,
            "remaining": remaining,
            "candidates": 0,
            "protocol": None,
            "reason": "Fix QC, losses or controls before estimating information.",
        }
    ranked = sorted(
        _options(p, analysis, remaining),
        key=lambda item: (-item["expected_bits"], item["cost"]["credits"]),
    )
    result = {
        "units": UNITS,
        "remaining": remaining,
        "candidates": len(ranked),
        "protocol": None,
        "criterion": "Approximate mutual information in bits between three equally likely predictions "
        "in a.u. and three contrast bands, with retention and QC.",
    }
    if not ranked or ranked[0]["expected_bits"] <= 0:
        return result | {
            "reason": "No informative design is feasible. Review budget, attrition or calibration."
        }
    best = ranked[0]
    q = best["protocol"]
    suffix = digest(encode(p))[:10]
    q["id"] = p["id"][:47] + "-next-" + suffix
    q["seed"] = (p["seed"] + 1) % 2**53
    q["hypothesis"] = "In independent batches, " + _claim(q["primary"])
    q["rivals"] = best["predictions"]
    return (
        result
        | best
        | {
            "protocol": ProtocolSpec(q).as_dict(),
            "reason": "Compare zero, constant and proportional effects in new experimental units. "
            "Preregister before measuring. Estimated gain assumes a synthetic model.",
        }
    )
