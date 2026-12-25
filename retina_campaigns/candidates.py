"""Descoberta restrita de trajetórias sintéticas. Nenhuma equação é promovida aqui."""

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
    """Falha fechada. Não repetir a operação no processo principal."""


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(obj):
    return hashlib.sha256(_encode(obj)).hexdigest()


def _sandbox(payload):
    data = _encode(payload)
    if len(data) > 131072:
        raise ValueError("Entrada excede o limite de isolamento")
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
        raise IsolationError("Executor indisponível ou sem recursos") from error
    if child.returncode == 71:
        raise ValueError("Avaliação fora do domínio do modelo")
    if child.returncode or not child.stdout:
        raise IsolationError("Execução bloqueada por falha de isolamento ou limite de recursos")
    return json.loads(child.stdout)


def _num(value, limit):
    if type(value) not in (float, int) or not 0 <= value <= limit or not math.isfinite(value):
        raise ValueError("Valor fora da faixa do experimento")
    return float(value)


def _point(row, key):
    if not isinstance(row, dict) or type(row.get("time")) is not int or not 0 <= row["time"] <= 4:
        raise ValueError("Instante fora da agenda")
    return _num(row.get("strength"), DOMAIN[key]), row["time"]


def _dataset(key, rows):
    if type(key) is not str or key not in DOMAIN or type(rows) is not list or len(rows) > 500:
        raise ValueError("Conjunto de entrada inválido")
    measurements = defaultdict(list)
    mechanism = None
    for row in rows:
        x, t = _point(row, key)
        if set(row) != {"strength", "time", "mechanism", "value"}:
            raise ValueError("Somente as quatro colunas de observação são permitidas")
        allowed = ("M0", "M1", "M2", "M3", "M4") if key == "B" else ("linear",)
        if row["mechanism"] not in allowed or mechanism not in (None, row["mechanism"]):
            raise ValueError("Mecanismo incompatível ou misturado")
        mechanism = row["mechanism"]
        measurements[x, t].append(_num(row["value"], 1))
    # Uma média por coordenada e pesos iguais. Ausências nunca viram zeros.
    data = [(x, t, math.fsum(v) / len(v)) for (x, t), v in sorted(measurements.items())]
    levels = sorted({x for x, _, _ in data})
    times = sorted(t for t in range(5) if levels and all((x, t) in measurements for x in levels))
    return mechanism, levels, times, [s for s in data if s[1] in times]


def _formula(model):
    x, u = (TERMS[op].format(z=z) for op, z in zip(model["shape"], ("x", "u"), strict=True))
    return f"b(τ) {model['slope']:+.6g} · ({x}) · ({u}), u = τ/4"


def _id(row):
    return _hash([row["key"], row["mechanism"], row["dsl"], row["train_sha256"]])


def predict(candidate, rows):
    """Predições congeladas. Só as coordenadas são enviadas ao subprocesso."""
    if not isinstance(candidate, dict) or type(rows) is not list or len(rows) > 500:
        raise ValueError("Pedido de previsão inválido")
    model, key = candidate.get("dsl"), candidate.get("key")
    if (
        not isinstance(model, dict)
        or type(key) is not str
        or key not in DOMAIN
        or set(model) != {"intercept", "shape", "slope", "xmax"}
    ):
        raise ValueError("Modelo sem expressão executável")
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
        raise ValueError("Expressão fora da gramática")
    if (
        not {"mechanism", "train_sha256", "id"} <= candidate.keys()
        or candidate["id"] != _id(candidate)
        or candidate.get("formula") != _formula(model)
    ):
        raise ValueError("Identidade da equação divergente")
    points = [_point(row, key) for row in rows]
    if any(str(t) not in b for _, t in points):
        raise ValueError("Instante sem cobertura no treino")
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
    # A mutação deve superar ambas as referências no teste. Conservar os dois contrastes.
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


def propose(key, rows, seed):
    """Propõe e avalia uma família e uma mutação a partir de observações do cenário."""
    mechanism, levels, times, data = _dataset(key, rows)
    if type(seed) is not int or not 0 <= seed < 2**31:
        raise ValueError("Semente inválida")
    n_test = 1  # Reservar apenas o maior nível, por inteiro.
    held = levels[-n_test:]
    train = [s for s in data if s[0] not in held]
    test = [s for s in data if s[0] in held]
    report = dict(
        key=key,
        mechanism=mechanism,
        seed=seed,
        mode="SINTÉTICO",
        times=times,
        train=levels[:-n_test],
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
        return [dict(report, id=_hash([key, mechanism, data, reason]), decision=reason)]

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
                row.update(dsl=candidate["model"], formula=_formula(candidate["model"]), blocked=False)
                row["id"] = _id(row)
                _score(row, test, baseline, results[0]["mae"] if i else None)
            results.append(row)
    except IsolationError as exc:
        return abstain(str(exc))
    return results
