"""The family of the test is pre-specified, free fields cannot change the analysis."""

import json
from pathlib import Path

from retina_lab import ROOT
from retina_lab.biology.state import CHANNELS, INITIAL
from retina_lab.core.identity import encode
from retina_lab.equipment.registry import CATALOG


def template(key):
    if key not in CHANNELS:
        raise ValueError("Template unavailable")
    return json.loads((ROOT / f"protocols/lab/{key}.json").read_bytes())


def load(path):
    path = Path(path)
    if path.stat().st_size > 65536:
        raise ValueError("Very large protocol")
    if path.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError as e:
            raise ValueError("Install retina_lab/requirements.txt for YAML") from e
        try:
            return validate(yaml.safe_load(path.read_text(encoding="utf8")))
        except yaml.YAMLError as e:
            raise ValueError("Invalid YAML") from e
    return validate(json.loads(path.read_bytes()))


def normalized_json(value):
    # The browser serializes 0.0 as 0. Just normalize exact and finite numbers.
    if type(value) is float and value.is_integer():
        return int(value)
    if isinstance(value, dict):
        return {k: normalized_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normalized_json(v) for v in value]
    return value


def validate(p):
    if not isinstance(p, dict) or not isinstance(p.get("model_id"), str):
        raise ValueError("Invalid protocol")
    key = p["model_id"]
    expected = template(key)
    for name, low, high in (
        ("seed", 0, 2147483647),
        ("replicas", 2, 32),
        ("strength", 0, 1 if key == "B" else 0.5),
    ):
        field = {
            "seed": None,
            "replicas": "resource_budget",
            "strength": "intervention_or_parameter_change",
        }[name]
        obj = p.get(field) if field else p
        value = obj.get(name) if isinstance(obj, dict) else None
        if (
            not (type(value) is int or name == "strength" and type(value) is float)
            or not low <= value <= high
        ):
            raise ValueError(f"{name} fora do intervalo [{low}, {high}]")
        (expected[field] if field else expected)[name] = (
            float(value or 0) if name == "strength" else value
        )
    schedule = p.get("observation_schedule")
    if (
        not isinstance(schedule, list)
        or not 2 <= len(schedule) <= 5
        or any(type(t) is not int or not 0 <= t <= 4 for t in schedule)
        or sorted(set(schedule)) != schedule
        or schedule[0] != 0
        or schedule[-1] != 4
    ):
        raise ValueError("Agenda requires basal 0, final 4 and increasing whole steps")
    expected["observation_schedule"] = schedule.copy()
    if key == "B" and p.get("mechanism") in ("M0", "M1", "M2", "M3", "M4"):
        expected["mechanism"] = p["mechanism"]
    units = p.get("units")
    if (
        encode(normalized_json(expected)) != encode(normalized_json(p))
        or p["initial_state"] != INITIAL[key]
        or p["instrument_ids"] != CHANNELS[key]
        or p.get("time_unit") != "τ"
        or not isinstance(units, dict)
        or set(units) != set(p["initial_state"])
        or any(unit not in ("adimensional", "u.a.") for unit in units.values())
    ):
        raise ValueError("Plan, controls, parameters or dependencies outside the frozen protocol")
    for code in p["instrument_ids"]:
        inst = CATALOG[code]
        inst.validate_setup(
            inst.observable, p["unit"], p["resource_budget"]["replicas"] * len(p["comparison_groups"])
        )
    return expected
