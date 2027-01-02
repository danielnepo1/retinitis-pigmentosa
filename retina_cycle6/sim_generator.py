"""C6-MODELS/1, generator (F1). Builds tissue-level tables in arbitrary units and keeps the truth.

The evaluator is a separate module and never sees what this module knows about a scenario.
"""

from math import exp, sqrt
import json
import random

from . import DATA, PLANS, custody

PLAN = PLANS / "C6-MODELS-1.json"
IDENTITY, CASCADE = ("i1", "i2"), ("x1", "x2")


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def allowed(seed):
    """Refuse a seed that any frozen or sealed record of this repository names."""
    text = str(int(seed))
    held = [DATA / "exposure_register.json", DATA / "battery_seal_addendum.json"] + sorted((DATA.parent / "cycle5").rglob("*.json"))
    if text == "20261231" or any(text in p.read_text(encoding="utf-8", errors="replace") for p in held if p.is_file()):
        raise custody.Refused(f"seed {text} is named in a frozen or sealed record")
    return int(seed)


def sample(spec, scenario, case, rng, litter):
    """Values of one sample. `litter` holds the gene-specific effect shared by the group, or None."""
    base, noise = spec["composition_control"], spec["noise"]
    get = lambda key, default: scenario.get(key, default) if case else default
    cones = (base["cones_type1"] + base["cones_type2"]) * get("cones", 1.0) * exp(rng.gauss(0, noise["animal_cone_log_sd"]))
    share2 = get("mix", 0.5)
    rods = base["rods"] * get("rods", 1.0)
    identity, cascade, outcome = get("identity", [1.0, 1.0]), get("cascade", 1.0), get("outcome", 1.0)
    dilution = scenario.get("dilution", [1.0, 1.0])[int(case)]
    carry = scenario.get("carry", [0.0, 0.0])[int(case)]
    leak, depth, coverage = scenario.get("leak", 0.0), get("depth", 1.0), scenario.get("coverage")
    out = {}
    for gene, (level1, level2) in spec["genes"].items():
        per_cone = (1 - share2) * level1 + share2 * level2
        factor = identity[IDENTITY.index(gene)] if gene in IDENTITY else cascade if gene in CASCADE else outcome
        value = cones * per_cone * factor * dilution
        if gene.startswith("o"):
            value += rods * leak + carry * cones
        value *= depth * exp(rng.gauss(0, noise["gene_log_sd"]))
        if litter is not None:
            value *= exp(litter[gene])
        if coverage is not None:
            mean = value * coverage
            value = max(0.0, round(rng.gauss(mean, sqrt(max(mean, 1e-9)))))
        out[gene] = value
    return out


def draw(name, size, rng, spec=None):
    """One table of `size` controls and `size` cases, with the truth of the scenario."""
    spec = spec or plan()
    scenario, generator = spec["scenarios"][name], spec["generator"]
    columns = [f"c{i}" for i in range(size)] + [f"k{i}" for i in range(size)]
    sd = scenario.get("litter_log_sd")
    litters = [None, None] if sd is None else [{g: rng.gauss(0, sd) for g in generator["genes"]} for _ in range(2)]
    rows = [sample(generator, scenario, i >= size, rng, litters[int(i >= size)]) for i in range(2 * size)]
    table = dict(kind="array", totals=None, note={}, genes={g: {c: rows[i][g] for i, c in enumerate(columns)} for g in generator["genes"]})
    return table, dict(control=columns[:size], case=columns[size:]), scenario["truth"]


def stream(name, size, seed, replicates, spec=None):
    rng = random.Random(f"{allowed(seed)}:{name}:{size}")
    for _ in range(replicates):
        yield draw(name, size, rng, spec)
