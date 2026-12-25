"""Contrato público da bancada F1. Pesquisa computacional · Sem uso clínico.

Apenas metadados e planejamento. A simulação roda em outro processo.
"""

MODELS = {
    "rho": "Tráfego de RHO na superfície",
    "energy": "Índice energético relativo",
    "tissue": "Fluorescência de marcador glial",
    "progression": "Índice de integridade estrutural",
}

# Limites da edição sintética. Sinais e desvios em u.a., deriva em u.a./τ,
# probabilidades adimensionais. A incerteza e a resolução têm pisos positivos.
_SETTINGS = {
    # campo: (padrão, mínimo, máximo)
    "noise": (0.01, 0.002, 0.2),
    "resolution": (0.002, 0.0001, 0.05),
    "lod": (0.015, 0.001, 0.95),
    "saturation": (1.0, 0.1, 1.0),
    "drift": (0.002, -0.2, 0.2),
    "batch_sd": (0.04, 0, 0.25),
    "animal_sd": (0.025, 0, 0.25),
    "missing": (0.0, 0, 1),
    "systematic_loss": (0.0, 0, 1),
    "calibration_failure": (0.0, 0, 1),
}
DEFAULT_INSTRUMENT = {k: params[0] for k, params in _SETTINGS.items()}


def validate_instrument(config):
    if not isinstance(config, dict) or config.keys() != _SETTINGS.keys():
        raise ValueError("Parâmetros do instrumento incompletos ou desconhecidos.")
    for name, (_, low, high) in _SETTINGS.items():
        if type(config[name]) not in (int, float) or not low <= config[name] <= high:
            raise ValueError(f"{name} fora do intervalo [{low}, {high}].")
    if config["lod"] < config["resolution"] or (
        config["saturation"] < config["lod"] + 8 * config["resolution"]
    ):
        raise ValueError("Resolução incompatível com o limite de detecção e a saturação.")


# Créditos e minutos operacionais fictícios por leitura.
_RATES = {"rho": (2, 1), "energy": (3, 2), "tissue": (4, 3), "progression": (5, 4)}


def cost(p):
    """Reserva conservadora de amostras, QC e leituras, inclusive as perdidas."""
    animals = len(p["groups"]) * p["n_per_group"]
    checks = p["batches"] * len(p["models"])
    readings = animals * len(p["times"]) * p["technical"]
    credits = 5 * animals + 4 * checks
    minutes = 2 * animals + 3 * checks
    for model in p["models"]:
        price, duration = _RATES[model]
        credits += readings * price
        minutes += readings * duration
    return {"credits": credits, "animals": animals, "minutes": minutes}
