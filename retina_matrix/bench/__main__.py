"""Processo descartável. Recebe protocolo e devolve leituras ou a chave dos grupos."""

import json
import math
import sys

if __name__ != "__main__":
    raise ImportError("A bancada só opera em processo separado via python -m retina_matrix.bench.")

from retina_lab.adapters import energia
from retina_lab.biology import state
from retina_lab.core.identity import digest, encode, stream

from . import cost, validate_instrument


def _rho(group, t, elapsed):
    start = state.INITIAL["A"].copy()
    if group["genotype"] == "WT":
        start["trafego"] = 0.45
    return state.advance("A", start, elapsed, 0.45 * group["chaperone"], None, "teste")["trafego"]


def _tissue(group, t, elapsed):
    return state.advance("C", state.INITIAL["C"], elapsed, 0.5 * group["glia"], None, "teste")[
        "marcador"
    ]


def _energy(group, t, elapsed):
    # H01/M3. Demanda no intervalo ativo. O índice não é ATP absoluto.
    x = energia.initial()
    if elapsed == 0 or group["stress"] == 0:
        return energia.advance(x, t)["A"]
    elevated = {"demand": energia.CENTER["demand"] * (1 + 2 * group["stress"])}
    x = energia.advance(x, group["start"])
    x = energia.advance(x, elapsed, params=elevated)
    return energia.advance(x, max(0, t - group["end"]))["A"]


def _progression(group, t, elapsed):
    # Cenário F1 de decaimento em τ. Nenhum dado ou escala de participantes RUSH2A.
    rate = 0.025 if group["genotype"] == "WT" else 0.10
    return 0.82 * math.exp(-rate * t - 0.10 * group["stress"] * elapsed)


_ADAPTERS = {"rho": _rho, "energy": _energy, "tissue": _tissue, "progression": _progression}


def _digitize(instrument, analog):
    step = instrument["resolution"]
    value = round(round(analog / step) * step, 10)
    if value == 0:
        return "zero", 0.0
    if value < instrument["lod"]:
        return "abaixo_ld", None
    if value > instrument["saturation"]:
        return "saturado", None
    return "ok", value


def _calibration(p, batch, model):
    """Dois padrões de referência independentes no início e no fim da corrida."""
    c = p["instrument"]
    rng = stream(p["seed"], "calibration", p["id"], batch, model)
    span = c["saturation"] - c["lod"]
    offset = rng.uniform(-0.01, 0.01) * span
    if rng.random() < c["calibration_failure"]:
        offset += 0.30 * span
    tolerance = max(c["resolution"], 0.05 * span)
    checks = []
    for t in (0, p["times"][-1]):
        for fraction in (0.25, 0.75):
            target = c["lod"] + fraction * span
            analog = target + offset + c["drift"] * t + rng.uniform(-0.01, 0.01) * span
            status, observed = _digitize(c, analog)
            passed = status == "ok" and abs(observed - target) <= tolerance
            checks.append(
                {
                    "time": t,
                    "expected": target,
                    "observed": observed,
                    "status": status,
                    "passed": passed,
                }
            )
    return offset, {
        "batch": batch,
        "model": model,
        "unit": "u.a.",
        "time_unit": "τ",
        "tolerance": tolerance,
        "standards": checks,
        "passed": all(row["passed"] for row in checks),
    }


def _allocation(p, batch):
    # Blocos completos dentro de cada lote. A ordem dos IDs não codifica os braços.
    groups = p["groups"] * (p["n_per_group"] // p["batches"])
    stream(p["seed"], "randomization", p["id"], batch).shuffle(groups)
    for n, group in enumerate(groups):
        animal = digest(encode(["v4", p["seed"], p["id"], batch, n]))[:24]
        yield animal, group


def _measure(p, animal, batch, group, model, offset):
    c, seed = p["instrument"], p["seed"]
    lost = (
        group["role"] == "treatment"
        and stream(seed, "loss", animal).random() < c["systematic_loss"]
    )
    # Mesmo indivíduo em todas as visitas, canais e réplicas técnicas.
    individual = stream(seed, "animal", animal).gauss(0, c["animal_sd"])
    for t in p["times"]:
        elapsed = max(0.0, min(group["end"], t) - group["start"])
        signal = _ADAPTERS[model](group, t, elapsed) + individual
        for technical in range(1, p["technical"] + 1):
            rng = stream(seed, "instrument", animal, model, t, technical)
            if lost or rng.random() < c["missing"]:
                status, value = "ausente", None
            else:
                noise = rng.gauss(0, c["noise"] * (1 + abs(signal)))
                status, value = _digitize(c, signal + offset + c["drift"] * t + noise)
            yield {
                "animal": animal,
                "batch": batch,
                "technical": technical,
                "model": model,
                "time": t,
                "status": status,
                "value": value,
                "unit": "u.a.",
            }


def _execute(request):
    p = request["protocol"]
    validate_instrument(p["instrument"])
    total = cost(p)
    if (
        request["action"] not in ("run", "open")
        or not 3 <= p["batches"] <= 20
        or not 2 * p["batches"] <= p["n_per_group"] <= 200
        or not 1 <= len(p["models"]) == len(set(p["models"]))
        or p["n_per_group"] % p["batches"]
        or not 2 <= len(p["groups"]) <= 4
        or not 1 <= p["technical"] <= 10
        or not 1 <= len(p["times"]) <= 16
        or total["animals"] * p["technical"] * len(p["times"]) * len(p["models"]) > 50_000
        or any(amount > p["budget"][k] for k, amount in total.items())
    ):
        raise ValueError("Pedido fora dos limites da bancada.")
    readings, qc, key = [], [], {}
    for batch in range(1, p["batches"] + 1):
        assignments = list(_allocation(p, batch))
        key.update({animal: group["name"] for animal, group in assignments})
        for model in p["models"]:
            offset, review = _calibration(p, batch, model)
            qc.append(review)
            batch_rng = stream(p["seed"], "batch", p["id"], batch, model)
            offset += batch_rng.gauss(0, p["instrument"]["batch_sd"])
            for animal, group in assignments:
                readings.extend(_measure(p, animal, batch, group, model, offset))
    run = {"readings": readings, "qc": qc, "cost": total}
    if request["action"] == "run":
        return run
    # A abertura exige replay integral, inclusive dos controles e falhas.
    if request.get("receipt") != digest(encode(run)) or not all(item["passed"] for item in qc):
        raise ValueError("Recibo inválido ou controle de qualidade reprovado.")
    return key


try:
    sys.stdout.buffer.write(encode(_execute(json.load(sys.stdin.buffer))))
except (ValueError, TypeError, KeyError, IndexError, ArithmeticError):
    # Não transportar valores internos nem tracebacks ao processo Cientista.
    sys.exit("Solicitação de bancada recusada.")
