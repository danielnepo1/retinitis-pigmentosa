"""Cenários adimensionais. Nenhuma taxa é estimativa clínica."""

import math

from retina_lab.adapters import energia
from retina_lab.core.identity import stream

CHANNELS = {"A": ["surface", "signal", "protein"], "B": ["atp", "nad"], "C": ["marker", "survival"]}
INITIAL = {
    "A": dict(abundancia=0.8, dobramento=None, trafego=0.25, sinal=0.3),
    "B": energia.initial(),
    "C": dict(
        sobrevivencia=0.65,
        glia=0.8,
        ciclo=0.1,
        marcador=0.2,
        novas=0.0,
        diferenciacao=0.0,
        integracao=0.0,
        funcao=0.35,
        assistida=0.0,
        organizacao=None,
    ),
}


def initial_units(p):
    key = p["model_id"]
    units = {}
    for replica in range(p["resource_budget"]["replicas"]):
        bio = stream(p["seed"], key, "biological", replica)
        state = p["initial_state"].copy()
        for field in {
            "A": ["trafego", "sinal", "abundancia"],
            "B": ["G", "L"],
            "C": ["sobrevivencia", "marcador"],
        }[key]:
            state[field] += bio.uniform(-0.02, 0.02)
        for group in p["comparison_groups"]:
            units[f"{replica}:{group}"] = state.copy()
    return units


def advance(key, state, delta, strength, model, group):
    """A e C usam transição afim exata por intervalo. B usa o modelo histórico."""
    x = state.copy()
    u = 0 if group == "controle" else strength
    if key == "A":
        x["trafego"] += delta * u / 4
    elif key == "B":
        x = energia.advance(x, delta, model=model, capacity=1 + u)
    else:
        x["marcador"] += delta * u / 4
        x["ciclo"] += delta * u / 4
        if group == "rival":
            x["novas"] += delta * u / 4
            x["diferenciacao"] += delta * u / 8
    if any(
        v is not None and (not math.isfinite(v) or v < 0 or (key != "B" and v > 1)) for v in x.values()
    ):
        raise ValueError("Estado fora do domínio")
    if key == "B" and any(abs(x[a] + x[b] - state[a] - state[b]) > 1e-10 for a, b in ("AD", "NH")):
        raise ValueError("Violação de conservação de pools")
    return x
