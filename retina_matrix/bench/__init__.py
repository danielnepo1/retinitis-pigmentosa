"""Public F1 bench contract. Computational research · Not for clinical use.

Metadata and planning only. Simulation runs in a separate process.
"""

MODELS = {
    "rho": "RHO trafficking to the cell surface",
    "energy": "Relative energy index",
    "tissue": "Glial marker fluorescence",
    "progression": "Structural integrity index",
}

# Synthetic limits. Signals and deviations in a.u., drift in a.u./τ,
# dimensionless probabilities. Uncertainty and resolution have positive lower bounds.
_SETTINGS = {
    # field: (default, minimum, maximum)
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
        raise ValueError("Incomplete or unknown instrument parameters.")
    for name, (_, low, high) in _SETTINGS.items():
        if type(config[name]) not in (int, float) or not low <= config[name] <= high:
            raise ValueError(f"{name} is outside the interval [{low}, {high}].")
    if config["lod"] < config["resolution"] or (
        config["saturation"] < config["lod"] + 8 * config["resolution"]
    ):
        raise ValueError("Resolution incompatible with detection limit and saturation.")


# Simulated credits and operating minutes per reading.
_RATES = {"rho": (2, 1), "energy": (3, 2), "tissue": (4, 3), "progression": (5, 4)}


def cost(p):
    """Allow for samples, QC and all scheduled readings, including missing ones."""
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
