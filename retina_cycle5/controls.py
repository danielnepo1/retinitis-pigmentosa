"""Exact identifiability controls. Rational arithmetic, no random number, no biological sample.

Each function answers one question about what a pooled single-cell contrast can and cannot
tell apart. The results are F1: they test the reasoning, not the retina.
"""

from fractions import Fraction
from itertools import product
import math


def _mean(shares, levels):
    return sum(Fraction(p) * Fraction(m) for p, m in zip(shares, levels))


def _check(shares):
    if sum(Fraction(p) for p in shares) != 1 or any(Fraction(p) < 0 for p in shares):
        raise ValueError("shares must be non-negative and sum to one")


def decompose(shares_a, shares_b, levels_a, levels_b):
    """Split a difference in pooled means into a composition term and a within-state term.

    Both terms use the average of the two groups as weights, so they add up exactly.
    """
    _check(shares_a)
    _check(shares_b)
    rows = list(zip(*(map(Fraction, x) for x in (shares_a, shares_b, levels_a, levels_b))))
    composition = sum((pb - pa) * (ma + mb) / 2 for pa, pb, ma, mb in rows)
    within = sum((mb - ma) * (pa + pb) / 2 for pa, pb, ma, mb in rows)
    return dict(composition=composition, within=within, total=composition + within)


def mixture_control():
    """Two cone states, Gnat2 = 4 and 1, comparators constant. The high share goes from 4/5 to 1/5."""
    levels = {"high": Fraction(4), "low": Fraction(1)}
    shares = {"WT": [Fraction(4, 5), Fraction(1, 5)], "RP": [Fraction(1, 5), Fraction(4, 5)]}
    mean = {arm: _mean(p, levels.values()) for arm, p in shares.items()}
    shift = math.log2(mean["RP"] / mean["WT"])
    comparators = 0.0  # Cnga3 and Pde6c have one level in both states and both arms.
    same = list(levels.values())
    return dict(
        states={k: {"Gnat2": v, "Cnga3": Fraction(1), "Pde6c": Fraction(1)} for k, v in levels.items()},
        share_high={arm: p[0] for arm, p in shares.items()},
        mean_Gnat2=mean,
        log2_fc_Gnat2=shift,
        log2_fc_comparators=comparators,
        S=shift - comparators,
        within_state_log2_fc={k: math.log2(v / v) for k, v in levels.items()},
        decomposition=decompose(shares["WT"], shares["RP"], same, same),
        S_standardised_to_WT_shares=math.log2(_mean(shares["WT"], same) / _mean(shares["WT"], same)),
        between_cell_cv2={arm: between_cell_cv2(p, same) for arm, p in shares.items()},
    )


def observed_fractions(true_numbers, recovery):
    """Captured share of each class. ``recovery`` is the capture probability, one if absent."""
    seen = {k: Fraction(n) * Fraction(recovery.get(k, 1)) for k, n in true_numbers.items()}
    total = sum(seen.values())
    return {k: v / total for k, v in seen.items()}


def fraction_twins():
    """Two retinas with different true cone numbers and identical captured composition."""
    intact = {"rod": 2800, "cone": 300, "other": 2700}
    lost = {"rod": 2800, "cone": 150, "other": 2700}
    half = {"rod": Fraction(1, 2), "other": Fraction(1, 2)}
    return dict(
        no_loss=dict(true=intact, recovery={}, observed_fractions=observed_fractions(intact, {})),
        half_lost=dict(true=lost, recovery=half, observed_fractions=observed_fractions(lost, half)),
    )


def veto_survival(load, frequency):
    """Chance that a cell carries no ambient UMI of the veto genes. Poisson zero class."""
    return math.exp(-load * frequency)


def vote_probability(means, need):
    """Chance that at least ``need`` independent Poisson marker counts are above zero."""
    seen = [1 - math.exp(-m) for m in means]
    total = 0.0
    for pattern in product((0, 1), repeat=len(seen)):
        if sum(pattern) >= need:
            total += math.prod(p if hit else 1 - p for p, hit in zip(seen, pattern))
    return total


def selected_pool(shares, recall, levels, reference):
    """Mean of a pool that keeps state ``k`` with probability ``recall[k]``, against the population."""
    _check(shares)
    kept = [Fraction(p) * Fraction(r) for p, r in zip(shares, recall)]
    coverage = sum(kept)
    selected = sum(k * Fraction(m) for k, m in zip(kept, levels)) / coverage
    population = _mean(shares, levels)
    return dict(coverage=coverage,
                population_log2=math.log2(population / Fraction(reference)),
                selected_log2=math.log2(selected / Fraction(reference)))


def between_cell_cv2(shares, levels):
    """Squared coefficient of variation between cells that a mixture of states adds to a gene."""
    _check(shares)
    mean = _mean(shares, levels)
    return _mean(shares, [Fraction(m) ** 2 for m in levels]) / mean ** 2 - 1


def selection_loss(levels, shares, target):
    """Smallest share of cells that must be gone for selection alone to bring the mean down to ``target``.

    Nothing changes inside a cell here. Cells are only removed, the highest first, which is
    the cheapest way to lower a mean. The answer is a lower bound on the loss that a
    selection-only account needs, whether the cells died or went unseen.
    """
    _check(shares)
    rows = sorted((Fraction(level), Fraction(share)) for level, share in zip(levels, shares))
    target = Fraction(target)
    none = {level: Fraction(0) for level, _ in rows}
    if _mean([s for _, s in rows], [l for l, _ in rows]) <= target:
        return dict(loss=Fraction(0), loss_by_level=none)
    if rows[0][0] > target:
        return dict(loss=None, loss_by_level=None)
    kept, mass, total = {}, Fraction(0), Fraction(0)
    for level, share in rows:
        if level <= target or (total + share * level) <= target * (mass + share):
            part = share
        else:
            part = max(Fraction(0), (target * mass - total) / (level - target))
        kept[level] = part
        mass, total = mass + part, total + part * level
    return dict(loss=1 - mass, loss_by_level={level: 1 - kept[level] / share for level, share in rows})


def coverage_bounds(selected_mean, coverage, low, high, reference):
    """Range of the population shift when a share ``1 - coverage`` of the cells is missing from the pool.

    The missing cells can sit anywhere between ``low`` and ``high``. No assumption is made
    about why they are missing.
    """
    seen = Fraction(coverage) * Fraction(selected_mean)
    rest = 1 - Fraction(coverage)
    return dict(low=math.log2((seen + rest * Fraction(low)) / Fraction(reference)),
                high=math.log2((seen + rest * Fraction(high)) / Fraction(reference)))
