"""Independent simulator of droplet libraries for the Cycle 5 adversarial battery. Grade F1.

It shares no code with the frozen benchmark of the cone method and does not reclassify it.
Counts are arbitrary. Nothing here is a mouse, a retina or a measurement.

A library is a fixed-size sample of a cell suspension, so it carries the product of true
number and recovery up to a common factor. Cones can be of several kinds. A kind fixes the
opsin, the multipliers of the three cone outcome genes, the strength of the identity
markers, the depth and the chance of capture. A kind is hidden unless its opsin or its
markers say otherwise.
"""

from dataclasses import dataclass
import math

import numpy as np
from scipy import sparse

CONE_PANEL = ("Arr3", "Opn1mw", "Opn1sw", "Gngt2", "Pde6h", "Rxrg", "Cngb3")
ROD_PANEL = ("Rho", "Gngt1", "Nrl", "Nr2e3", "Cngb1", "Slc24a1")
OUTCOMES = ("Gnat1", "Cnga1", "Pde6a", "Gnat2", "Cnga3", "Pde6c")
CONE_OUTCOMES = OUTCOMES[3:]
MITO = ("mt-Co1", "mt-Nd1", "mt-Cytb")
FILLER = tuple(f"Fill{i:04d}" for i in range(600))
GENES = CONE_PANEL + ROD_PANEL + OUTCOMES + MITO + FILLER
INDEX = {gene: i for i, gene in enumerate(GENES)}

ROD = {"Rho": .05, "Gngt1": .01, "Nrl": .0015, "Nr2e3": .0008, "Cngb1": .001, "Slc24a1": .001,
       "Gnat1": .008, "Cnga1": .002, "Pde6a": .002}
CONE = {"Arr3": .003, "Gngt2": .004, "Pde6h": .005, "Rxrg": .0008, "Cngb3": .0006,
        "Gnat2": .004, "Cnga3": .0015, "Pde6c": .002}
OPSIN = {"M": {"Opn1mw": .004}, "S": {"Opn1sw": .004}, "MS": {"Opn1mw": .002, "Opn1sw": .002}}
MITO_SHARE = 0.01
MODEL_SEED = 5_2026_12_31


@dataclass(frozen=True)
class Kind:
    name: str
    share: float = 1.0
    opsin: str = "M"
    outcome: tuple = (1.0, 1.0, 1.0)   # multipliers of Gnat2, Cnga3 and Pde6c
    markers: float = 1.0               # multiplier of every cone identity marker
    recovery: float = 1.0              # chance of capture, relative to the other classes
    depth: float = 1.0
    parent: str = ""                   # wild-type kind this one derives from, itself if empty


@dataclass(frozen=True)
class Arm:
    kinds: tuple = (Kind("cone"),)
    tissue: tuple = (70.0, 3.0, 27.0)  # true numbers of rods, cones and other cells, any common unit
    recovery: tuple = (1.0, 1.0)       # chance of capture of rods and of other cells
    cells: int = 4000
    depth: float = 2500.0
    load: float = 300.0                # ambient UMIs per droplet
    doublets: float = 0.03
    empties: int = 2500
    empty_umi: float = 40.0


@dataclass(frozen=True)
class Scenario:
    name: str
    wt: Arm
    rp: Arm
    animals: int = 6
    noise: float = 0.10                # squared coefficient of variation between cells, per outcome gene
    animal_sd: float = 0.08            # log2 standard deviation between animals, per outcome gene


@dataclass
class Sample:
    animal: str
    arm: str
    sex: str
    pair: int
    genes: tuple
    cells: sparse.csc_matrix           # genes by droplets, with ambient counts
    clean: sparse.csc_matrix           # the same droplets without ambient counts
    empty: sparse.csc_matrix
    label: np.ndarray                  # "rod", "other", "doublet" or "cone:<kind>"


def _scenarios():
    wt = Arm()
    rp = Arm(tissue=(28.0, 3.0, 27.0), load=150.0)   # three rods in five are gone, no cone is
    low, sick = (0.25, 1.0, 1.0), Kind("dysfunctional", 0.8, outcome=(0.25, 1.0, 1.0), parent="cone")

    def arms(wt_changes=None, rp_changes=None):
        from dataclasses import replace
        return replace(wt, **(wt_changes or {})), replace(rp, **(rp_changes or {}))

    table = {
        "S00_null": arms(),
        "S01_uniform_deficit": arms(None, dict(kinds=(Kind("cone", outcome=(0.5, 1.0, 1.0)),))),
        "S02_latent_mixture": arms(dict(kinds=(Kind("high", 0.8), Kind("low", 0.2, outcome=low))),
                                   dict(kinds=(Kind("high", 0.2), Kind("low", 0.8, outcome=low)))),
        "S03_new_state": arms(None, dict(kinds=(Kind("cone", 0.2), sick))),
        "S04_marker_repression": arms(None, dict(kinds=(Kind("cone", markers=0.05),))),
        "S05_hidden_deficit": arms(None, dict(kinds=(Kind("cone", 0.2), Kind(
            "dysfunctional", 0.8, outcome=low, markers=0.05, parent="cone")))),
        "S06_opsin_subtypes": arms(
            dict(kinds=(Kind("M", 0.7), Kind("S", 0.3, opsin="S", outcome=low))),
            dict(kinds=(Kind("M", 0.3), Kind("S", 0.7, opsin="S", outcome=low)))),
        "S07_fragile_cones": arms(None, dict(kinds=(Kind("cone", recovery=0.4),))),
        "S08_fragile_state": arms(None, dict(kinds=(Kind("cone", 0.2), Kind(
            "dysfunctional", 0.8, outcome=low, recovery=0.25, parent="cone")))),
        "S09_loss_hidden": arms(None, dict(tissue=(14.0, 1.5, 13.5))),
        "S10_ambient_depth": arms(dict(load=100.0, depth=3500.0), dict(load=600.0, depth=1500.0)),
        "S11_global_suppression": arms(None, dict(kinds=(Kind("cone", outcome=(0.5, 0.5, 0.5)),))),
        "S12_few_cones": arms(dict(tissue=(70.0, 0.2, 27.0)),
                              dict(tissue=(28.0, 0.2, 27.0), kinds=(Kind("cone", outcome=(0.5, 1.0, 1.0)),))),
        "S13_two_animals": arms(None, dict(kinds=(Kind("cone", outcome=(0.5, 1.0, 1.0)),))),
        "S14_no_empties": arms(dict(empties=0), dict(empties=0, kinds=(Kind("cone", outcome=(0.5, 1.0, 1.0)),))),
        "S15_doublets": arms(dict(doublets=0.10), dict(doublets=0.02)),
    }
    return {name: Scenario(name, a, b, animals=2 if name == "S13_two_animals" else 6)
            for name, (a, b) in table.items()}


SCENARIOS = _scenarios()


def _weights(arm):
    """Captured weight of rods, of other cells and of each cone kind."""
    rods, cones, other = arm.tissue
    total = sum(k.share for k in arm.kinds)
    kinds = [cones * k.share / total * k.recovery for k in arm.kinds]
    return rods * arm.recovery[0], other * arm.recovery[1], kinds


def _pool(arm, captured):
    """Expected Gnat2, Cnga3 and Pde6c per unit of base depth, pooled over cones."""
    total = sum(k.share for k in arm.kinds)
    weights = [k.share / total * (k.recovery if captured else 1.0) * k.depth for k in arm.kinds]
    return [sum(w * k.outcome[i] for w, k in zip(weights, arm.kinds)) / sum(weights) for i in range(3)]


def _ratio(outcome):
    g, c, p = outcome
    return math.log2(g) - (math.log2(c) + math.log2(p)) / 2


def truth(scenario):
    """Exact expectations of a scenario, from its definition alone."""
    out = dict(captured={}, tissue_cones={}, tissue_cone_fraction={})
    for name, arm in (("WT", scenario.wt), ("RP", scenario.rp)):
        rods, other, kinds = _weights(arm)
        total = rods + other + sum(kinds)
        out["captured"][name] = dict(rod=rods / total, cone=sum(kinds) / total, other=other / total)
        out["tissue_cones"][name] = arm.tissue[1]
        out["tissue_cone_fraction"][name] = arm.tissue[1] / sum(arm.tissue)
    for key, captured in (("S_tissue", False), ("S_captured", True)):
        out[key] = _ratio(_pool(scenario.rp, captured)) - _ratio(_pool(scenario.wt, captured))
    out["G_tissue"] = math.log2(_pool(scenario.rp, False)[0] / _pool(scenario.wt, False)[0])
    parents = {k.name: k for k in scenario.wt.kinds}
    total = sum(k.share for k in scenario.rp.kinds)
    shifts = [(k.share / total, _ratio(k.outcome) - _ratio(parents[k.parent or k.name].outcome))
              for k in scenario.rp.kinds]
    out["S_within"] = sum(w * s for w, s in shifts)
    out["changed_fraction"] = sum(w for w, s in shifts if abs(s) > 1e-12)
    out["selection_loss"] = _selection_loss(scenario)
    return out


def _selection_loss(scenario):
    """Share of control-like cones that must be missing for selection alone to give the captured mix.

    Cones are grouped by their expected Gnat2 share of the three cone outcomes. A group that no
    control cone holds cannot be reached by selection, which is written as a loss of one.
    """
    mix = {}
    for name, arm in (("WT", scenario.wt), ("RP", scenario.rp)):
        captured = [(k, k.share * k.recovery) for k in arm.kinds]
        total = sum(w for _, w in captured)
        mix[name] = {}
        for k, w in captured:
            rates = [CONE[g] * o for g, o in zip(CONE_OUTCOMES, k.outcome)]
            key = round(rates[0] / sum(rates), 9)
            mix[name][key] = mix[name].get(key, 0.0) + w / total
    if any(key not in mix["WT"] for key in mix["RP"]):
        return 1.0
    most = max(mix["RP"][key] / mix["WT"][key] for key in mix["RP"])
    return max(0.0, 1.0 - 1.0 / most)


def _profiles():
    rng = np.random.default_rng(MODEL_SEED)
    base = np.exp(rng.normal(0.0, 1.2, len(FILLER)))
    filler = slice(len(GENES) - len(FILLER), len(GENES))
    out = {}
    for name, named in (("rod", ROD), ("cone", CONE), ("other", {})):
        own = base * np.exp(rng.normal(0.0, 0.6, len(FILLER)))
        vector = np.zeros(len(GENES))
        for gene, value in named.items():
            vector[INDEX[gene]] = value
        for gene in MITO:
            vector[INDEX[gene]] = MITO_SHARE
        vector[filler] = own / own.sum() * (1.0 - vector.sum() - 0.004 * (name == "cone"))
        out[name] = vector
    return out


PROFILES = _profiles()
_CONE_ROWS = [INDEX[g] for g in CONE_OUTCOMES]
_ROD_ROWS = [INDEX[g] for g in OUTCOMES[:3]]
_MARKER_ROWS = [INDEX[g] for g in CONE_PANEL]


def _kind_profile(kind):
    vector = PROFILES["cone"].copy()
    for gene, value in OPSIN[kind.opsin].items():
        vector[INDEX[gene]] = value
    vector[_MARKER_ROWS] *= kind.markers
    vector[_CONE_ROWS] *= kind.outcome
    return vector


def _library(arm, scenario, rng):
    rods, other, kinds = _weights(arm)
    jitter = np.exp(rng.normal(0.0, 0.10, 2 + len(kinds)))
    weights = np.array([rods, other] + kinds) * jitter
    classes = rng.choice(len(weights), size=arm.cells, p=weights / weights.sum())
    labels = np.array(["rod", "other"] + [f"cone:{k.name}" for k in arm.kinds], dtype="<U40")[classes]
    profiles = np.vstack([PROFILES["rod"], PROFILES["other"]] + [_kind_profile(k) for k in arm.kinds])
    depth = arm.depth * np.exp(rng.normal(-0.06, 0.35, arm.cells))
    depth *= np.array([1.0, 1.0] + [k.depth for k in arm.kinds])[classes]
    rate = profiles[classes] * depth[:, None]
    animal = 2.0 ** rng.normal(0.0, scenario.animal_sd, len(OUTCOMES))
    rate[:, [INDEX[g] for g in OUTCOMES]] *= animal
    if scenario.noise:
        shape = 1.0 / scenario.noise
        rate[:, _CONE_ROWS + _ROD_ROWS] *= rng.gamma(shape, 1.0 / shape, (arm.cells, 6))
    clean = rng.poisson(rate)
    soup = rate.sum(axis=0) / rate.sum()
    merged = rng.choice(arm.cells, size=round(arm.doublets * arm.cells), replace=False)
    partners = rng.choice(arm.cells, size=len(merged))
    clean[merged] += rng.poisson(rate[partners])
    labels = labels.copy()
    labels[merged] = "doublet"
    ambient = rng.poisson(np.outer(arm.load * np.exp(rng.normal(-0.045, 0.3, arm.cells)), soup))
    empty = rng.poisson(np.outer(arm.empty_umi * np.exp(rng.normal(-0.08, 0.4, arm.empties)), soup))
    as_matrix = lambda a: sparse.csc_matrix(a.T.astype(np.int32))
    return as_matrix(clean + ambient), as_matrix(clean), as_matrix(empty), labels


def generate(scenario, seed):
    """One library per animal, wild type first. The same seed always gives the same cohort."""
    out = []
    for arm_index, (arm_name, arm) in enumerate((("WT", scenario.wt), ("RP", scenario.rp))):
        for i in range(scenario.animals):
            rng = np.random.default_rng([seed, arm_index, i])
            cells, clean, empty, labels = _library(arm, scenario, rng)
            out.append(Sample(f"{arm_name[0]}{i}", arm_name, "MF"[i % 2], i, GENES, cells, clean, empty, labels))
    return out
