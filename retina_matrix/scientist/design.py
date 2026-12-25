"""Construção e seleção de desenhos sem importar respostas dos adaptadores."""

from math import erf, log2, sqrt
from statistics import variance

from retina_lab.core.identity import digest, encode, stream

from ..bench import MODELS, cost
from .protocol import UNITS, ProtocolSpec, require

ASSAYS = {
    "rho": "Citometria de fluxo para comparar RHO de superfície com RHO total em amostras independentes. "
    "Medir função em paralelo para distinguir transporte de atividade.",
    "energy": "Comparação longitudinal do sinal relativo de ATeam1.03 com leitura ortogonal "
    "de estado energético e controle de deriva. A fluorescência não fornece ATP absoluto.",
    "tissue": "Imunofluorescência quantitativa de marcador glial em organoides independentes "
    "com anotação cega de tipos celulares e um desfecho funcional separado.",
    "progression": "Morfometria longitudinal da camada nuclear externa em modelos retinianos "
    "independentes com histologia terminal cega para conferir o sinal estrutural.",
}


def assay(primary):
    predicted = "aumento" if primary["direction"] == "increase" else "redução"
    return (
        ASSAYS[primary["model"]] + " Pré-registrar escala, janela real e margem próprias. "
        f"Comparar intervenção e controle em novos lotes. O IC integralmente além da margem "
        f"no sentido de {predicted} sustentaria a previsão. Um IC que exclua tal efeito a derrubaria."
    )


def _claim(primary):
    endpoint = MODELS[primary["model"]]
    change = "aumenta" if primary["direction"] == "increase" else "diminui"
    return (
        f"o desfecho «{endpoint}» {change} mais de {primary['margin']:g} u.a. frente ao controle "
        f"em {primary['time']:g} τ."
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
    """Gerar uma conjectura testável cruzando qualquer canal com uma perturbação."""
    factors = {
        "chaperone": "chaperona",
        "glia": "intervenção glial",
        "stress": "estresse metabólico",
    }
    # Buscar também relações entre canais, sem consultar a implementação dos modelos.
    if factor is None:
        factor = stream(seed, "design", "factor").choice(sorted(factors))
    if model is None:
        model = stream(seed, "design", "endpoint").choice(sorted(MODELS))
    if direction is None:
        direction = "decrease" if factor == "stress" else "increase"
    require(
        model in MODELS and factor in factors and 0 < intensity <= 1, "Canal ou fator inválido."
    )
    control = {
        "name": "veiculo",
        "role": "negative",
        "genotype": "mutant",
        "chaperone": 0,
        "stress": 0,
        "glia": 0,
        "start": 0,
        "end": 4,
    }
    treatment = control | {"name": "teste", "role": "treatment"} | {factor: intensity}
    primary = {"model": model, "time": time, "direction": direction, "margin": margin}
    return ProtocolSpec(
        {
            "id": study_id,
            "seed": seed,
            "models": [model],
            "times": [0, time] if time else [0],
            "primary": primary,
            "hypothesis": f"Com {factors[factor]} em intensidade {intensity:g} adimensional, "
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
    """I(modelo; faixa do contraste) em bits, priors iguais e erro normal comum."""
    a, b, c = sorted(means)
    cuts = [(a + b) / 2, (b + c) / 2]
    likelihoods = []
    for mu in means:
        lo, hi = (0.5 * (1 + erf((x - mu) / (sqrt(2) * sd))) for x in cuts)
        likelihoods.append([lo, hi - lo, 1 - hi])
    return sum(v * log2(v / (sum(col) / 3)) / 3 for col in zip(*likelihoods) for v in col if v > 0)


def _retention(k, probability):
    """Probabilidade binomial de preservar ao menos dois animais na célula."""
    q = 1 - probability
    return max(0, 1 - q**k - k * probability * q ** (k - 1))


def _options(p, analysis, remaining):
    inst, primary = p["instrument"], p["primary"]
    effects = analysis["batch_effects"]
    between = variance(effects) if effects else 0
    sign = 1 if primary["direction"] == "increase" else -1
    constant = sign * primary["margin"]
    # O rival proporcional pode até ter direção oposta à tese pré-registrada.
    amplitude = analysis["effect"]
    ref = next(g for g in p["groups"] if g["role"] == "negative")
    test = next(g for g in p["groups"] if g["role"] == "treatment")
    changes = {k: test[k] - ref[k] for k in ("stress", "chaperone", "glia") if test[k] != ref[k]}
    # Sem gradiente de intensidade, comparar persistência com acúmulo temporal.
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
                # O custo é afim em n. Para estes b e r, procurar o maior n balanceado.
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
            "reason": "Corrigir QC, perdas ou controles antes de estimar informação.",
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
        "criterion": "Informação mútua aproximada em bits entre três previsões equiprováveis "
        "em u.a. e três faixas do contraste, ponderada por retenção e QC.",
    }
    if not ranked or ranked[0]["expected_bits"] <= 0:
        return result | {
            "reason": "Sem desenho informativo viável. Rever orçamento, perdas ou calibração."
        }
    best = ranked[0]
    q = best["protocol"]
    suffix = digest(encode(p))[:10]
    q["id"] = p["id"][:47] + "-prox-" + suffix
    q["seed"] = (p["seed"] + 1) % 2**53
    q["hypothesis"] = "Em lotes independentes, " + _claim(q["primary"])
    q["rivals"] = best["predictions"]
    return (
        result
        | best
        | {
            "protocol": ProtocolSpec(q).as_dict(),
            "reason": "Confrontar efeito nulo, constante e proporcional com novas unidades. "
            "Pré-registrar antes de medir. Ganho estimado sob premissas sintéticas.",
        }
    )
