"""Per-cell selection bound. How many control-like cells must be missing if selection alone moved a pool?

A pooled ratio cannot tell these accounts apart: every cone changed, a subset of cones moved
to another state, or the cells that reach the pool are a different selection of the cells a
healthy retina holds. Selection here means anything that removes cells from the pool without
changing them: death, poorer recovery from the tissue, or failed identification. The last
account needs no change inside any cell, and it has a price that can be computed.

Selection lowers a mean most cheaply by keeping the cells of lowest value. So the share of
control-like cells that must be missing for the rest to reach the mean of an arm is found by
dropping control cells from the top until the mean of what is left equals that mean. No
other selection reaches it with fewer cells missing. A count of cone cell bodies made
independently of RNA can then refute selection: if fewer cones are missing than the bound,
some living cells changed.

For each cell the Gnat2 count ``x`` is read against the total ``m`` of the three cone
outcome genes. Given ``m``, ``x`` is binomial with the cell's own Gnat2 share, so depth,
capture efficiency and any ambient RNA that carries none of the three genes cancel. The
distribution of that share across cells is estimated without a parametric form, and its
mean is the value compared. Each animal is scored against the other wild-type animals,
wild-type animals included, which gives the reference for an exact test with the animal as
unit. Every animal is scored on the same number of cells, the smallest available. The mean
of the animal is moved towards the control by 1.645 standard errors first, and a bound is
never set above one minus three over the number of control cells. This shrinkage guards
against small counts and is not a confidence statement.

Limits. The bound prices selection and does not exclude it. A change of the mix between
states that control cells already occupy gives a bound below one whether cells died, were
lost in dissociation or switched state. The bound follows the mean, so it is weak when few
cells change a lot. It sees called cells only. It is blind to a change that moves the three
genes together.
"""

from fractions import Fraction

import numpy as np
from scipy import stats

from . import permutation

GRID = np.linspace(0.02, 0.98, 49)
CELLS_MIN = 30
TOTAL_MIN = 6
ANIMALS_MIN = 4
EFFECT_MIN = 0.10
MOST = 0.80
SHRINK = 1.645
ALPHA = Fraction(1, 20)
SUBSAMPLE_SEED = 5


def likelihood(x, m):
    """Binomial probability of each cell's Gnat2 count at each share of the grid."""
    return stats.binom.pmf(np.asarray(x)[:, None], np.asarray(m)[:, None], GRID[None, :])


def npmle(table, allowed=None, steps=400):
    """Mixing weights over the grid by expectation-maximisation, and the log-likelihood reached."""
    weights = np.ones(table.shape[1]) if allowed is None else np.asarray(allowed, dtype=float)
    weights = weights / weights.sum()
    for _ in range(steps):
        joint = table * weights
        weights = (joint / joint.sum(axis=1, keepdims=True)).mean(axis=0)
    return weights, float(np.log(table @ weights).sum())


def _missing(target, values, weights, control_cells):
    """Share of the control to drop, highest value first, for the mean of the rest to fall to ``target``."""
    order = np.argsort(values)
    values, weights = values[order], weights[order]
    if target >= float(weights @ values):
        return 0.0
    mass = moment = 0.0
    for value, weight in zip(values, weights):
        if weight <= 0:
            continue
        if moment + weight * value >= target * (mass + weight):
            mass += weight if value <= target else (target * mass - moment) / (value - target)
            break
        mass, moment = mass + weight, moment + weight * value
    return max(0.0, min(1.0 - mass, 1.0 - 3.0 / control_cells))


def selection_bound(share, control, control_cells, error=0.0):
    """Lower bound on the share of control-like cells missing if selection alone gave a mean of ``share``.

    ``control`` holds mixing weights over the grid. ``lower`` is the bound when the arm mean is below
    the control mean, which is where a deficit shows. ``upper`` is the bound in the other direction.
    """
    return dict(lower=_missing(share + SHRINK * error, GRID, control, control_cells),
                upper=_missing(1 - share + SHRINK * error, 1 - GRID, control, control_cells))


def cohort_test(animals):
    """Exact animal-level test of the selection bound. ``animals`` hold ``arm``, ``x`` and ``m``."""
    usable = []
    for a in animals:
        keep = np.asarray(a["m"]) >= TOTAL_MIN
        if keep.sum() >= CELLS_MIN:
            usable.append(dict(animal=a["animal"], arm=a["arm"], cells=int(keep.sum()),
                               x=np.asarray(a["x"])[keep], m=np.asarray(a["m"])[keep]))
    wild = [a for a in usable if a["arm"] == "WT"]
    case = [a for a in usable if a["arm"] != "WT"]
    if min(len(wild), len(case)) < ANIMALS_MIN:
        short = sum(a["arm"] == "WT" for a in animals) < ANIMALS_MIN or \
            sum(a["arm"] != "WT" for a in animals) < ANIMALS_MIN
        return dict(verdict="INSUFFICIENT", used=len(usable),
                    reason="FEWER_THAN_4_ANIMALS_PER_ARM" if short else "TOO_FEW_INFORMATIVE_CELLS")
    # The shrinkage depends on the number of cells, so every animal is scored on the same number.
    size = min(a["cells"] for a in usable)
    for a in usable:
        chosen = np.sort(np.random.default_rng(SUBSAMPLE_SEED).permutation(a["cells"])[:size])
        x, m = a["x"][chosen], a["m"][chosen]
        a["table"] = likelihood(x, m)
        a["share"] = float(npmle(a["table"])[0] @ GRID)
        a["error"] = float(np.std(x / m, ddof=1) / np.sqrt(size))
    references = {}
    rows = []
    for arm, group in (("WT", wild), ("RP", case)):
        for i, a in enumerate(group):
            skip = wild[i % len(wild)]["animal"]
            if skip not in references:
                others = [w["table"] for w in wild if w["animal"] != skip]
                references[skip] = (npmle(np.vstack(others))[0], size * len(others))
            bound = selection_bound(a["share"], *references[skip], error=a["error"])
            rows.append(dict(animal=a["animal"], arm=arm, cells=size, available=a["cells"], share=a["share"],
                             bound=bound["lower"], upper=bound["upper"]))
    design = permutation.Design.unstratified([r["animal"] for r in rows if r["arm"] == "RP"],
                                             [r["animal"] for r in rows if r["arm"] == "WT"])
    exact = permutation.exact_test(design, {r["animal"]: Fraction(round(r["bound"], 6)).limit_denominator(10**6)
                                            for r in rows})
    middle = lambda key, arm: float(np.median([r[key] for r in rows if r["arm"] == arm]))
    bound = {arm: middle("bound", arm) for arm in ("WT", "RP")}
    shown = exact["p_upper"] <= ALPHA and bound["RP"] - bound["WT"] >= EFFECT_MIN
    verdict = "NO_BOUND" if not shown else "SELECTION_NEEDS_MOST_CONES" if bound["RP"] >= MOST else "SELECTION_BOUND"
    return dict(verdict=verdict, p_upper=exact["p_upper"], assignments=exact["assignments"], cells_per_animal=size,
                bound=bound, share={arm: middle("share", arm) for arm in ("WT", "RP")},
                upper={arm: middle("upper", arm) for arm in ("WT", "RP")}, animals=rows)
