"""Protocol M1. Graded cone score and ambient-aware anti-rod margin.

The classifier reads counts from which every outcome gene has been removed. Outcome
counts are only reachable through ``pool``, after the calls are frozen. Thresholds
come from WT animals. Nothing in this module draws a random number.
"""

from dataclasses import dataclass, replace

import numpy as np
from scipy import sparse

from . import PLAN

OUTCOMES = frozenset(g for genes in PLAN["outcomes"].values() for g in genes)
CONE = tuple(tuple(feature) for feature in PLAN["panels"]["cone"])
ROD = tuple(PLAN["panels"]["rod"])
LEGACY = {k: tuple(tuple(f) for f in v) for k, v in PLAN["legacy_rule"].items()}
VETO = tuple(g for f in LEGACY["rod_votes"] for g in f)
QC, AMBIENT, SCORE, CALIBRATION = (PLAN[k] for k in ("qc", "ambient", "score", "calibration"))
CALLS = ("other", "rod", "mixed", "cone")
OTHER, IS_ROD, MIXED, IS_CONE = range(4)


class Blocked(ValueError):
    """The input lacks something that the protocol needs. The message is a stable reason code."""


class Undecided(Blocked):
    """The input is complete, but the method cannot identify the cells. The verdict is INDETERMINATE."""


def require(ok, code, error=Blocked):
    if not ok:
        raise error(code)


@dataclass(frozen=True)
class Library:
    """Raw integer counts of one library. Rows are genes and columns are barcodes."""

    animal: str
    arm: str
    genes: tuple
    cells: sparse.csc_matrix
    empty: sparse.csc_matrix


@dataclass(frozen=True)
class View:
    """All that the classifier may know about a library. No outcome gene is present."""

    animal: str
    arm: str
    depth: np.ndarray
    qc: np.ndarray
    umi: dict
    profile: dict
    cone: tuple = ()
    rod: tuple = ()
    load: float = 0.0
    flags: tuple = ()

    def total(self, genes):
        return sum(self.umi[g] for g in genes)

    def frequency(self, genes):
        return sum(self.profile[g] for g in genes)

    def breadth(self, features):
        return sum((self.total(f) > 0).astype(int) for f in features)


@dataclass(frozen=True)
class Calibration:
    cone_unit: float
    rod_unit: float
    score_min: float
    margin_min: float
    doublet_leak: float
    seed_retention: float


def without_outcomes(genes):
    return np.flatnonzero(~np.isin(genes, list(OUTCOMES)))


def _empties(library):
    """Empty droplets chosen by their size without outcome genes, so outcomes cannot pick them."""
    size = np.asarray(library.empty.tocsr()[without_outcomes(library.genes)].sum(axis=0)).ravel()
    low, high = AMBIENT["empty_umi_range"]
    return library.empty[:, np.flatnonzero((size >= low) & (size <= high))].tocsr()


def read(library):
    """Remove outcomes, apply quality control and measure the ambient profile."""
    names = np.array(library.genes)
    require(len(set(library.genes)) == len(names), "DUPLICATE_GENE")
    keep = without_outcomes(names)
    names, cells = names[keep], library.cells.tocsr()[keep]
    where = {g: i for i, g in enumerate(names)}
    wanted = sorted({g for f in (*CONE, *LEGACY["cone_votes"]) for g in f} | set(ROD) | set(VETO))
    require(not OUTCOMES & set(wanted), "OUTCOME_IN_PANEL")
    require(all(g in where for g in wanted), "PANEL_GENE_MISSING")
    require(OUTCOMES <= set(library.genes), "OUTCOME_GENE_MISSING")
    require(cells.nnz == 0 or cells.data.min() > 0, "UMI_COUNTS")

    def total(rows):
        return np.asarray(cells[rows].sum(axis=0)).ravel().astype(float)

    depth = total(np.arange(len(names)))
    detected = np.asarray((cells > 0).sum(axis=0)).ravel()
    mito = total(np.flatnonzero(np.char.startswith(np.char.lower(names), "mt-")))
    qc = ((detected >= QC["genes_min"]) & (depth >= QC["umi_min"])
          & (mito <= QC["mitochondrial_max"] * depth))
    require(qc.sum() >= QC["cells_min"], "TOO_FEW_CELLS")
    require(qc.mean() >= QC["retention_min"], "QC_RETENTION")

    empty = _empties(library)[keep]
    require(empty.shape[1] >= AMBIENT["empties_min"] and empty.sum() >= AMBIENT["empty_pool_min"],
            "EMPTY_DROPLETS")
    profile = np.asarray(empty.sum(axis=1)).ravel() / empty.sum()
    return View(library.animal, library.arm, depth, qc, {g: total([where[g]]) for g in wanted},
                {g: float(profile[where[g]]) for g in wanted})


def typical(umis):
    """Poisson mean that ignores a contaminated upper tail. The zero class serves low counts."""
    middle = float(np.median(umis))
    if middle >= AMBIENT["median_umi_min"]:
        return middle
    return float(-np.log(max(np.mean(umis == 0), 1 / len(umis))))


def equip(v, features=None, disease_genes=()):
    """Choose the panels and measure the ambient load. A mutated panel gene is dropped, not replaced."""
    drop = set(disease_genes)
    cone = tuple(f for f in (tuple(g for g in x if g not in drop) for x in (features or CONE)) if f)
    rod = tuple(g for g in ROD if g not in drop)
    require(len(rod) >= PLAN["panels"]["rod_min"] and len(cone) >= SCORE["breadth_min"], "PANEL_TOO_SMALL")
    require(set(rod) | {g for f in cone for g in f} <= set(v.umi), "PANEL_GENE_MISSING")

    # Rod RNA in barcodes that are neither rods nor cone candidates measures the ambient load.
    load, flags, frequency = 0.0, [], v.frequency(rod)
    if frequency >= AMBIENT["rod_frequency_min"]:
        rods = v.total(rod)
        lower = (v.qc & (rods < AMBIENT["rod_mode_split"] * frequency * v.depth)
                 & (v.breadth(CONE) < SCORE["breadth_min"]))
        require(lower.sum() >= AMBIENT["non_rod_min"], "TOO_FEW_NON_ROD", Undecided)
        load = typical(rods[lower]) / frequency
        if load > AMBIENT["overload_max"] * np.median(v.depth[v.qc]):
            flags.append("AMBIENT_OVERLOAD")
    else:
        flags.append("LOW_ROD_AMBIENT")
    return replace(v, cone=cone, rod=rod, load=load, flags=tuple(flags))


def _own(v):
    return np.maximum(v.depth - v.load, SCORE["own_umi_floor"])


def content(v, genes):
    """Panel UMIs above ambient per UMI of the cell itself. Zero is the floor."""
    return np.maximum(v.total(genes) - v.load * v.frequency(genes), 0) / _own(v)


def _cone_genes(v):
    return tuple(g for f in v.cone for g in f)


def _margin(c, r):
    return np.log2((c + SCORE["margin_offset"]) / (r + SCORE["margin_offset"]))


def _rod_unit(v):
    upper = v.qc & (v.total(v.rod) >= AMBIENT["rod_mode_split"] * v.frequency(v.rod) * v.depth)
    require(upper.sum() >= CALIBRATION["rods_min"], "TOO_FEW_WT_RODS", Undecided)
    return float(np.median(content(v, v.rod)[upper]))


def calibrate(views):
    """Fit units and thresholds. Any animal outside the WT arm is refused."""
    views = sorted(views, key=lambda v: v.animal)
    require(views and all(v.arm == "WT" for v in views), "CALIBRATION_NOT_WT")
    rod_unit = float(np.median([_rod_unit(v) for v in views]))
    cones, rods, seeds = [content(v, _cone_genes(v)) for v in views], [], []
    for v in views:
        r = content(v, v.rod) / rod_unit
        excess = v.total(_cone_genes(v)) - v.load * v.frequency(_cone_genes(v))
        seed = (v.qc & (v.breadth(v.cone) >= SCORE["breadth_min"])
                & (excess >= CALIBRATION["seed_excess_umi"]) & (r < CALIBRATION["seed_rod_max"]))
        require(seed.sum() >= CALIBRATION["seeds_min"], "TOO_FEW_WT_SEEDS", Undecided)
        rods.append(r)
        seeds.append(np.flatnonzero(seed))
    cone_unit = float(np.median([np.median(c[s]) for c, s in zip(cones, seeds)]))

    rod_nulls, doublets, singles = [], [], []
    for v, c, r, seed in zip(views, cones, rods, seeds):
        c, own = c / cone_unit, _own(v)
        null = np.flatnonzero(v.qc & (r >= CALIBRATION["rod_null_min"]))
        rod_nulls.append(np.quantile(c[null], CALIBRATION["rod_null_quantile"]))
        # Constructed rod and cone doublets. Barcode order fixes the pairs, so nothing is sampled.
        a = np.repeat(seed, CALIBRATION["doublet_partners"])
        b = null[(np.arange(len(a)) * CALIBRATION["doublet_stride"]) % len(null)]
        w = own[a] / (own[a] + own[b])
        doublets.append((w * c[a] + (1 - w) * c[b], w * r[a] + (1 - w) * r[b]))
        singles.append((c[seed], r[seed]))
    score_min = max(SCORE["score_floor"], float(np.median(rod_nulls)))
    margin_min = max(SCORE["margin_floor"], float(np.median(
        [np.quantile(_margin(c, r), 1 - CALIBRATION["doublet_leak_target"]) for c, r in doublets])))

    def accepted(pairs):
        return float(np.mean([np.mean((c >= score_min) & (_margin(c, r) >= margin_min)) for c, r in pairs]))

    return Calibration(cone_unit, rod_unit, score_min, margin_min, accepted(doublets), accepted(singles))


def crossfit(views):
    """A WT animal is never scored by thresholds that it helped to fit."""
    wt = [v for v in views if v.arm == "WT"]
    names = sorted({v.animal for v in wt})
    require(len(names) >= CALIBRATION["wt_animals_min"], "TOO_FEW_WT_ANIMALS")
    everyone = calibrate(wt)
    fits = {name: calibrate([v for v in wt if v.animal != name]) for name in names}
    return [fits[v.animal] if v.arm == "WT" else everyone for v in views], everyone


def classify(v, fit):
    """One call per barcode, indexed by ``CALLS``. Ties and ambiguity never become a cone."""
    c, r = content(v, _cone_genes(v)) / fit.cone_unit, content(v, v.rod) / fit.rod_unit
    positive = v.qc & (c >= fit.score_min) & (v.breadth(v.cone) >= SCORE["breadth_min"])
    clear = _margin(c, r) >= fit.margin_min
    calls = np.full(len(c), OTHER)
    calls[v.qc & ~positive & (r >= CALIBRATION["rod_null_min"])] = IS_ROD
    calls[positive & ~clear] = MIXED
    calls[positive & clear] = IS_CONE
    return calls


def identify(views, features=None, disease_genes=()):
    """Equip, calibrate and classify a cohort. Returns views, calls and the all-WT calibration."""
    ready = [equip(v, features, disease_genes) for v in views]
    fits, everyone = crossfit(ready)
    return ready, [classify(v, fit) for v, fit in zip(ready, fits)], everyone


def legacy(v, veto=True):
    """The D03 vote rule. With ``veto``, the D03-E1 stress test: one rod marker UMI rejects the barcode."""
    rod = v.breadth(LEGACY["rod_votes"])
    return v.qc & (v.breadth(LEGACY["cone_votes"]) >= 2) & (rod == 0 if veto else rod < 2)


def pool(library, v, selected):
    """Outcome UMIs, depth and their expected ambient part for frozen calls of one library."""
    names = {g: i for i, g in enumerate(library.genes)}
    genes = PLAN["outcomes"]["cone"]
    chosen, empty = np.flatnonzero(selected), _empties(library)
    cells = library.cells[:, chosen].tocsr()
    ambient = v.load * len(chosen)
    return dict(
        cones=len(chosen), total=float(cells.sum()), ambient=float(ambient),
        counts=np.array([cells[[names[g]]].sum() for g in genes], dtype=float),
        ambient_counts=ambient * np.array([empty[[names[g]]].sum() for g in genes])
        / empty[without_outcomes(library.genes)].sum())
