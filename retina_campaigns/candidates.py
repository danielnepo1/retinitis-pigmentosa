"""No equation is promoted here."""

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


DOMAIN = {"A": 0.5, "B": 1.0, "C": 0.5}
TERMS = {"linear": "{z}", "square": "{z}²", "saturating": "2{z}/(1+{z})", "transient": "4{z}(1−{z})"}
RULE = "Comparar o erro absoluto médio com a média de treino por tempo e o modelo linear, quando aplicável. Margem de 0,001 u.a. por transformação adicional e 0,001 de resolução."
WORKER = Path(__file__).with_name("isolated.py").resolve()


class IsolationError(ValueError):
    """Closed failure. Do not repeat operation in the main process."""


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(obj):
    return hashlib.sha256(_encode(obj)).hexdigest()


def _sandbox(payload):
    data = _encode(payload)
    if len(data) > 131072:
        raise ValueError("Input exceeds the isolation limit")
    try:
        child = subprocess.run(
            [sys.executable, "-I", "-B", "-S", "-X", "utf8", str(WORKER)],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd="/",
            close_fds=True,
            env={},
            timeout=4,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise IsolationError("Unavailable or resourceless Executor") from error
    if child.returncode == 71:
        raise ValueError("Assessment outside the domain of the model")
    if child.returncode or not child.stdout:
        raise IsolationError("Execution blocked by isolation failure or resource limit")
    return json.loads(child.stdout)


def _num(value, limit):
    if type(value) not in (float, int) or not 0 <= value <= limit or not math.isfinite(value):
        raise ValueError("Value outside the range of the experiment")
    return float(value)


def _point(row, key):
    if not isinstance(row, dict) or type(row.get("time")) is not int or not 0 <= row["time"] <= 4:
        raise ValueError("Instant off the agenda")
    return _num(row.get("strength"), DOMAIN[key]), row["time"]


def _dataset(key, rows, reserved):
    if type(key) is not str or key not in DOMAIN or type(rows) is not list or len(rows) > 500:
        raise ValueError("Invalid input set")
    measurements = defaultdict(list)
    mechanism = None
    for row in rows:
        x, t = _point(row, key)
        if set(row) != {"strength", "time", "mechanism", "value"}:
            raise ValueError("Only the four observation columns are allowed")
        allowed = ("M0", "M1", "M2", "M3", "M4") if key == "B" else ("linear",)
        if row["mechanism"] not in allowed or mechanism not in (None, row["mechanism"]):
            raise ValueError("Incompatible or mixed mechanism")
        mechanism = row["mechanism"]
        measurements[x, t].append(_num(row["value"], 1))
    # A mean by co-ordinate and equal weights.
    data = [(x, t, math.fsum(v) / len(v)) for (x, t), v in sorted(measurements.items())]
    levels = sorted({x for x, _, _ in data})
    if reserved is not None:
        reserved = _num(reserved, DOMAIN[key])
        if levels and levels[-1] > reserved:
            raise ValueError("The reserved intensity must be the highest planned level.")
        if reserved not in levels:
            levels.append(reserved)
    # A missing reading at the reserved level must not remove a training time.
    training = levels[:-1]
    times = [t for t in range(5) if training and all((x, t) in measurements for x in training)]
    return mechanism, levels, times, [s for s in data if s[1] in times]


def _formula(model):
    x, u = (TERMS[op].format(z=z) for op, z in zip(model["shape"], ("x", "u"), strict=True))
    return f"b(τ) {model['slope']:+.6g} · ({x}) · ({u}), u = τ/4"


def _id(row):
    return _hash([row["key"], row["mechanism"], row["dsl"], row["train_sha256"]])


def predict(candidate, rows):
    """Only coordinates are sent to the subprocess."""
    if not isinstance(candidate, dict) or type(rows) is not list or len(rows) > 500:
        raise ValueError("Invalid forecast request")
    model, key = candidate.get("dsl"), candidate.get("key")
    if (
        not isinstance(model, dict)
        or type(key) is not str
        or key not in DOMAIN
        or set(model) != {"intercept", "shape", "slope", "xmax"}
    ):
        raise ValueError("Template without executable expression")
    shape, b = model["shape"], model["intercept"]
    if (
        not isinstance(shape, list)
        or len(shape) != 2
        or any(type(op) is not str or op not in TERMS for op in shape)
        or shape[0] == "transient"
        or not isinstance(b, dict)
        or not 1 <= len(b) <= 5
        or set(b) - set("01234")
        or model["xmax"] != DOMAIN[key]
        or type(model["slope"]) not in (int, float)
        or not math.isfinite(model["slope"])
        or any(type(y) not in (int, float) or not math.isfinite(y) for y in b.values())
    ):
        raise ValueError("Expression out of grammar")
    if (
        not {"mechanism", "train_sha256", "id"} <= candidate.keys()
        or candidate["id"] != _id(candidate)
        or candidate.get("formula") != _formula(model)
    ):
        raise ValueError("Identity of the divergent equation")
    points = [_point(row, key) for row in rows]
    if any(str(t) not in b for _, t in points):
        raise ValueError("Instant without coverage in training")
    return _sandbox(dict(action="predict", model=model, points=points))


def _score(row, test, baseline, parent_mae):
    coords = [{"strength": x, "time": t} for x, t, _ in test]
    extra = [{"strength": x, "time": t} for t in row["times"] for x in (0, DOMAIN[row["key"]])]
    values = predict(row, coords + extra)
    residues = [s[2] - pred for s, pred in zip(test, values[: len(test)], strict=True)]
    errors = [abs(y - baseline[t]) for _, t, y in test]
    mae = math.fsum(map(abs, residues)) / len(residues)
    reference = math.fsum(errors) / len(errors)
    margin = 0.001 * (1 + sum(op != "linear" for op in row["dsl"]["shape"]))
    # The mutation should overcome both references in the test. Store both contrasts.
    delta = min(reference, parent_mae if parent_mae is not None else reference) - mae
    if delta > margin:
        status, decision = "EXPLORATÓRIO", "Erro menor no teste sintético. Exige revisão independente."
    elif delta < -margin:
        status, decision = "REFUTADO", "Erro maior que a referência nesta reserva sintética."
    else:
        status, decision = "INCONCLUSIVO", "Sem diferença além da margem de resolução e complexidade."
    ends = values[len(test) :]
    row.update(
        mae=mae,
        baseline_mae=reference,
        gain=reference - mae,
        margin=margin,
        parent_mae=parent_mae,
        gain_over_parent=None if parent_mae is None else parent_mae - mae,
        residuals=residues,
        status=status,
        decision=decision,
        sensitivity=[hi - lo for lo, hi in zip(ends[::2], ends[1::2], strict=True)],
    )


def propose(key, rows, seed, *, reserved=None):
    """Fit without the reserved level. Standalone calls default to the largest observed level."""
    mechanism, levels, times, data = _dataset(key, rows, reserved)
    if type(seed) is not int or not 0 <= seed < 2**31:
        raise ValueError("Invalid seed")
    held = levels[-1:]
    train = [s for s in data if s[0] not in held]
    test = [s for s in data if s[0] in held]
    report = dict(
        key=key,
        mechanism=mechanism,
        seed=seed,
        mode="SINTÉTICO",
        times=times,
        test_times=[t for _, t, _ in test],
        train=levels[:-1],
        held_out=held,
        train_sha256=_hash(train),
        test_sha256=_hash(test),
        rule=RULE,
        status="INCONCLUSIVO",
        mae=None,
        baseline_mae=None,
        dsl=None,
        formula="Sem equação",
        blocked=True,
    )

    def abstain(reason):
        return [dict(report, id=_hash([key, mechanism, train, reason]), decision=reason)]

    if len(levels) < 3 or not any(times):
        return abstain("Requer três intensidades e ao menos um instante pós-basal comum.")
    baseline = {
        t: math.fsum(y for _, time, y in train if time == t) / len(report["train"]) for t in times
    }
    results = []
    try:
        output = _sandbox(dict(action="fit", train=train, xmax=DOMAIN[key]))
        for i, candidate in enumerate(output["selected"]):
            row = dict(
                report,
                trace=output["trace"],
                parent=results[0]["id"] if i else None,
                structure=candidate["shape"],
            )
            if candidate["model"] is None:
                row.update(
                    decision="Abstenção · " + candidate["reason"],
                    id=_hash([key, mechanism, train, candidate["shape"]]),
                )
            else:
                row.update(dsl=candidate["model"], formula=_formula(candidate["model"]))
                row["id"] = _id(row)
                if any(row["test_times"]):
                    row["blocked"] = False
                    _score(row, test, baseline, results[0]["mae"] if i else None)
                else:
                    row["decision"] = "No post-baseline holdout reading at a fitted time."
            results.append(row)
    except IsolationError as exc:
        return abstain(str(exc))
    return results
