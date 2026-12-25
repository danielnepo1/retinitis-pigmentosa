"""Closed JSON contract. Researcher expressions are never executed."""

import json
import math
import re
from dataclasses import dataclass

from retina_lab.core.identity import encode

from ..bench import DEFAULT_INSTRUMENT, MODELS, cost, validate_instrument

NOTICE = "Computational research · Not for clinical use"
DOMAIN = "Synthetic F1 · Limited to the registered scenario, time window and instruments. No biological calibration."
SCOPE = {"evidence": "F1", "domain": DOMAIN, "notice": NOTICE, "clinical_n": 0}
UNITS = {
    "time": "τ",
    "start": "τ",
    "end": "τ",
    "signal": "a.u.",
    "margin": "a.u.",
    "chaperone": "dimensionless",
    "stress": "dimensionless",
    "glia": "dimensionless",
    "noise": "a.u.",
    "lod": "a.u.",
    "resolution": "a.u.",
    "saturation": "a.u.",
    "batch_sd": "a.u.",
    "animal_sd": "a.u.",
    "drift": "a.u./τ",
    "missing": "probability",
    "systematic_loss": "probability",
    "calibration_failure": "probability",
    "credits": "simulated credits",
    "minutes": "simulated operating minutes",
    "animals": "simulated animals",
    "batches": "batches",
    "n_per_group": "animals per group",
    "technical": "readings per animal, channel and time",
    "bootstrap": "resamples",
    "rivals": "a.u.",
    "fraction": "dimensionless",
    "expected_bits": "bits",
    "p_usable": "probability",
    "se_ua": "a.u.",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def parse(raw):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "JSON key repeated.")
        return result

    return json.loads(raw, object_pairs_hook=unique)


def _fields(obj, names):
    require(
        isinstance(obj, dict) and obj.keys() == set(names.split()), "Invalid fields in " + names
    )


def _between(x, lo, hi):
    return type(x) in (int, float) and lo <= x <= hi and math.isfinite(x)


def identifier(name):
    require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name), "Invalid ID.")
    return name


def validate_primary(primary, p):
    _fields(primary, "model time direction margin")
    require(
        primary["model"] in p["models"]
        and _between(primary["time"], 0, 4)
        and primary["time"] in p["times"]
        and primary["direction"] in ("increase", "decrease")
        and _between(primary["margin"], p["instrument"]["resolution"], 1),
        "Endpoint outside the protocol or margin below instrument resolution.",
    )


def _validate(p):
    _fields(
        p,
        "id hypothesis primary seed groups models times batches n_per_group technical instrument budget bootstrap rivals",
    )
    if p["rivals"] is not None:
        _fields(p["rivals"], "null constant proportional")
        require(
            all(_between(x, -1, 1) for x in p["rivals"].values()) and p["rivals"]["null"] == 0,
            "Rival predictions must fit the instrument scale and the null must be zero.",
        )
    identifier(p["id"])
    h = p["hypothesis"]
    require(
        isinstance(h, str) and 10 <= len(h.strip()) <= 600 and h.isprintable(), "Invalid hypothesis."
    )
    for key, low, high in [
        ("seed", 0, 2**53 - 1),
        ("batches", 3, 20),
        ("n_per_group", 6, 200),
        ("technical", 1, 10),
        ("bootstrap", 500, 5000),
    ]:
        require(
            type(p[key]) is int and low <= p[key] <= high, "Invalid count or seed for " + key
        )
    n, b = p["n_per_group"], p["batches"]
    require(
        n % b == 0 and n >= 2 * b, "A balanced design requires at least two animals per arm in each batch."
    )
    groups = p["groups"]
    require(isinstance(groups, list) and 2 <= len(groups) <= 4, "Invalid groups.")
    roles, names = set(), set()
    for g in groups:
        _fields(g, "name role genotype chaperone stress glia start end")
        require(identifier(g["name"]) not in names, "Repeated arm name.")
        require(
            g["role"] in ("negative", "treatment", "positive", "sham") and g["role"] not in roles,
            "Invalid or duplicate group role.",
        )
        names.add(g["name"])
        roles.add(g["role"])
        require(g["genotype"] in ("WT", "mutant"), "No adapter for this genotype.")
        require(
            all(_between(g[k], 0, 1) for k in ("chaperone", "stress", "glia")),
            "Dimensionless intensity outside [0, 1].",
        )
        require(
            _between(g["start"], 0, 4) and _between(g["end"], 0, 4) and g["start"] < g["end"],
            "Invalid window in τ.",
        )
    require({"negative", "treatment"} <= roles, "Both negative control and treatment arms are required.")
    times, models = p["times"], p["models"]
    require(
        isinstance(models, list)
        and models
        and all(isinstance(m, str) and m in MODELS for m in models)
        and len(set(models)) == len(models),
        "Select distinct bench channels.",
    )
    require(
        isinstance(times, list)
        and 1 <= len(times) <= 16
        and all(_between(t, 0, 4) for t in times)
        and sorted(set(times)) == times,
        "Invalid timing in τ.",
    )
    require(
        n * len(groups) * p["technical"] * len(times) * len(models) <= 50000,
        "Run exceeds 50,000 readings.",
    )
    validate_instrument(p["instrument"])
    validate_primary(p["primary"], p)
    _fields(p["budget"], "credits animals minutes")
    for key, amount in cost(p).items():
        limit = p["budget"][key]
        require(
            type(limit) is int and amount <= limit <= 10**9,
            "Insufficient or invalid budget for " + key,
        )


@dataclass(frozen=True, init=False)
class ProtocolSpec:
    """Store a canonical copy without modifying the caller’s data."""

    _data: bytes

    def __init__(self, protocol):
        require(isinstance(protocol, dict), "Provide a JSON protocol.")
        p = parse(encode(protocol))
        p.setdefault("rivals", None)
        cfg = p.get("instrument", {})
        require(isinstance(cfg, dict), "Invalid instrument configuration.")
        p["instrument"] = DEFAULT_INSTRUMENT | cfg
        _validate(p)
        object.__setattr__(self, "_data", encode(p))

    def as_dict(self):
        return parse(self._data)
