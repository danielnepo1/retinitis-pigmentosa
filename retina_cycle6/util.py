"""Small shared pieces: how a value is stored, how a recorded value is compared, how a table is written."""

from fractions import Fraction
from hashlib import sha256
from math import isfinite
from pathlib import Path
import csv
import io
import json

TOLERANCE = 1e-6
CLASSES = ("MATCH", "MATCH_WITHIN_ROUNDING", "MISMATCH", "INDETERMINATE_BY_ROUNDING", "NOT_RECOMPUTED")


def stored(value):
    """An exact fraction as text beside its value, other numbers to six decimals, no NaN and no infinity."""
    if isinstance(value, Fraction):
        return dict(exact=str(value), value=round(float(value), 6) + 0.0)
    if isinstance(value, dict):
        return {str(key): stored(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [stored(item) for item in value]
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        return round(value, 6) + 0.0 if isfinite(value) else None
    if hasattr(value, "item"):
        return stored(value.item())
    raise TypeError(f"a result cannot hold {type(value).__name__}")


def dump(value):
    return json.dumps(stored(value), indent=1, sort_keys=True) + "\n"


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump(value), encoding="utf-8")
    return path


def write_csv(path, rows, columns):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: "" if row.get(key) is None else row.get(key) for key in columns})
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(buffer.getvalue(), encoding="utf-8")
    return path


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def exact_of(recorded):
    """A recorded fraction, whether stored as text or as {exact, value}."""
    return Fraction(recorded["exact"] if isinstance(recorded, dict) else recorded)


def compare(recorded, recomputed, kind="rounded"):
    """Classify one recomputed value against the recorded one, by the tolerance fixed in C6-AUDIT/1."""
    if recomputed is None and recorded is None:
        return "MATCH"
    if recomputed is None or recorded is None:
        return "MISMATCH"
    if kind == "exact":
        return "MATCH" if recorded == recomputed else "MISMATCH"
    if kind == "fraction":
        return "MATCH" if exact_of(recorded) == Fraction(recomputed) else "MISMATCH"
    if round(float(recomputed), 6) + 0.0 == float(recorded) or abs(float(recomputed) - float(recorded)) <= 1e-12:
        return "MATCH"  # equal at the six stored decimals, or equal to the last bits of a value stored in full
    return "MATCH_WITHIN_ROUNDING" if abs(float(recomputed) - float(recorded)) <= TOLERANCE else "MISMATCH"


AUDIT_COLUMNS = ["target", "quantity", "unit", "recorded", "recomputed", "difference", "tolerance", "level",
                 "inputs", "origin_code", "audit_code", "classification", "note"]


def row(target, quantity, recorded, recomputed, kind="rounded", unit="", level="A", inputs="", origin="", audit="",
        note=""):
    shown = lambda v: str(v) if isinstance(v, (Fraction, str, bool, list)) or v is None else (
        v["exact"] if isinstance(v, dict) and "exact" in v else repr(round(v, 9)) if isinstance(v, float) else str(v))
    difference = None
    if kind == "rounded" and recorded is not None and recomputed is not None:
        difference = f"{float(recomputed) - float(recorded):+.2e}"
    return dict(target=target, quantity=quantity, unit=unit, recorded=shown(recorded), recomputed=shown(recomputed),
                difference=difference, tolerance={"rounded": "1e-6", "exact": "equal", "fraction": "equal"}[kind],
                level=level, inputs=inputs, origin_code=origin, audit_code=audit,
                classification=compare(recorded, recomputed, kind), note=note)


def tally(rows):
    out = dict.fromkeys(CLASSES, 0)
    for one in rows:
        out[one["classification"]] += 1
    return out
