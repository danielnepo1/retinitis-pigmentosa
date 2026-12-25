"""Inferência F1 usando apenas leituras instrumentais e a alocação aberta após QC."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import fmean

from retina_lab.core.identity import stream

PLAN = {
    "estimand": (
        "Tratamento menos negativo em u.a. no modelo e tempo primários. Média das leituras "
        "ok e zero por animal, depois dos animais por braço e lote, depois dos contrastes "
        "com peso igual por lote. Exige QC integral e ≥2 animais válidos por braço em cada lote."
    ),
    "baseline": (
        "Prever contraste zero versus efeito constante estimado nos demais lotes. "
        "MAE deixando um lote de fora por vez. Ganho = MAE nulo − MAE do efeito."
    ),
    "rivals": (
        "Se fornecidas, confrontar também as previsões fixas de contraste em u.a. "
        "por MAE médio nos novos lotes. Diagnóstico sem mudar a regra primária."
    ),
    "interval": (
        "IC nominal de 95% por percentis interpolados do bootstrap hierárquico. "
        "Reamostrar lotes inteiros e, em cada sorteio, animais dentro de cada braço. "
        "Semente do estudo com endereço por contraste."
    ),
    "sensitivity": (
        "Em u.a., omitir cada lote, propagar ±1,96 desvios de ruído técnico duplicado "
        "mais um passo de resolução e imputar extremos da escala instrumental recortada. "
        "Ausente em [0, saturação], abaixo_ld em [0, LD], saturado no teto. "
        "São cenários separados, sem interpretação de cobertura conjunta."
    ),
    "controls": (
        "Se houver positivo, seu contraste com o negativo deve excluir zero no IC e nos "
        "cenários, no mesmo sentido entre si, ou o estudo fica bloqueado. Se houver sham, "
        "corroboração exige que tratamento menos sham também exclua zero na direção prevista."
    ),
    "decision": (
        "Orientar contrastes por +1 em increase e −1 em decrease. REFUTADO se todo o IC e "
        "os três cenários ficarem abaixo da margem. CORROBORADO_IN_SILICO se todos ficarem "
        "acima, com ganho de MAE positivo e controles satisfeitos. Empates (tolerância "
        "absoluta de 1e-12 u.a.) ou divergência dão INCONCLUSIVO. QC reprovado, amostras "
        "insuficientes ou falha do positivo dão BLOQUEADO_POR_DADOS."
    ),
}

_EPS = 1e-12
_STATUSES = ("ok", "zero", "abaixo_ld", "ausente", "saturado")


def _passed(p, qc):
    keys = {(b, m) for b in range(1, p["batches"] + 1) for m in p["models"]}
    for row in qc:
        key = row["batch"], row["model"]
        if type(row["batch"]) is not int or key not in keys or type(row["passed"]) is not bool:
            raise ValueError("QC duplicado ou incompatível com o desenho.")
        keys.remove(key)
    return not keys and all(row["passed"] for row in qc)


def _animals(p, readings, allocation):
    """Uma única observação por endereço técnico, inclusive quando ausente."""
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
            raise ValueError("Pseudorreplicação ou identificação de animal/lote inválida.")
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
            raise ValueError("Leitura incompatível com a escala, status ou unidade do instrumento.")
        samples[animal][tech] = r
        counts[status] += 1

    expected = p["n_per_group"] // p["batches"]
    cells = defaultdict(list)
    if set(samples) != set(allocation):
        raise ValueError("Alocação não corresponde às unidades medidas.")
    for animal in sorted(samples):
        if len(samples[animal]) != p["technical"]:
            raise ValueError("Leitura técnica omitida. Registre explicitamente as ausências.")
        rows = [r for _, r in sorted(samples[animal].items())]
        cells[batches[animal], allocation[animal]].append(rows)
    if len(cells) != p["batches"] * len(groups) or any(len(c) != expected for c in cells.values()):
        raise ValueError("Número de animais por lote divergente do pré-registro.")
    return cells, {s: counts[s] for s in _STATUSES}


@dataclass(frozen=True)
class _Cell:
    values: list  # uma média por animal avaliável
    low: float  # cenários com todos os animais planejados
    high: float
    variance: float  # contribuição do ruído técnico para a média do braço no lote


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
            # Aproximação local na escala medida, sem consultar o sinal latente.
            variance += (
                sum((2 * inst["noise"] * (1 + abs(v))) ** 2 for v in values) / len(values) ** 2
            )
        for r in rows:
            lo, hi = bounds.get(r["status"], (r["value"], r["value"]))
            low.append(lo)
            high.append(hi)
    # Cada animal tem o mesmo número registrado de leituras, inclusive as ausentes.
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
    """Contrastes em sinal original. A direção registrada só orienta a decisão."""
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
        return result | {"reason": "QC incompleto ou reprovado. Alocação mantida cega."}
    if not isinstance(allocation, dict):
        raise TypeError("Abertura controlada necessária para a análise.")

    samples, result["counts"] = _animals(p, run["readings"], allocation)
    cells = {k: _summarize(v, p["instrument"]) for k, v in samples.items()}
    arms = {g["role"]: g["name"] for g in p["groups"]}
    for name in arms.values():
        result["n"][name] = sum(len(c.values) for (_, g), c in cells.items() if g == name)
    if any(len(c.values) < 2 for c in cells.values()):
        return result | {
            "reason": "Menos de dois animais avaliáveis em pelo menos um braço e lote."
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
                "reason": "Controle positivo não se separa do negativo de modo robusto."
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
            "reason": "Contra o controle negativo, o IC e os cenários excluem o efeito mínimo previsto.",
        }
    if low <= margin + _EPS:
        reason = "O IC e os cenários não separam o efeito da margem de modo robusto."
    elif not specific:
        reason = "O contraste com o sham não sustenta um efeito específico na direção prevista."
    elif result["baseline"]["gain"] <= _EPS:
        reason = "A previsão de efeito não supera a de contraste zero em lotes omitidos."
    else:
        return result | {
            "verdict": "CORROBORADO_IN_SILICO",
            "reason": "Margem superada nos cenários e no IC, com ganho frente ao nulo em lotes omitidos.",
        }
    return result | {"verdict": "INCONCLUSIVO", "reason": reason}
