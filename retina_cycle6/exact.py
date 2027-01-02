"""Exact permutation arithmetic, written again from the text of the plans.

Nothing here imports a Cycle 5 module. Values are turned into exact fractions, so a comparison
between two assignments is never decided by floating-point rounding: two statistics are equal
when the fractions are equal. `near` lists the assignments that a tolerance would have merged.
"""

from fractions import Fraction
from itertools import combinations
from math import comb

NEAR = Fraction(1, 10 ** 9)


def smallest_two_sided(cases, controls):
    """Smallest p of the doubling rule, min(1, 2 x the smaller tail): 2 / C(n, k), whatever the group sizes."""
    return min(Fraction(1), Fraction(2, comb(cases + controls, cases)))


def smallest_absolute(cases, controls):
    """Smallest p of the absolute-value rule: 2 / C(n, k) for equal groups, 1 / C(n, k) otherwise."""
    return Fraction(2 if cases == controls else 1, comb(cases + controls, cases))


def mean(values):
    values = [Fraction(v) for v in values]
    return sum(values) / len(values)


def difference(case, control):
    return mean(case) - mean(control)


def test(case, control, statistic=None):
    """Exact test over every assignment of the units to two groups of the observed sizes.

    `statistic(case_units, control_units)` is computed again for every assignment. The default is the
    difference of means. A statistic of None (not computable under that assignment) counts as at least
    as extreme in every tail. p is min(1, 2 min(upper, lower)), the observed assignment counted in both;
    p_absolute is the share of assignments with |statistic| >= |observed|.
    """
    statistic = statistic or difference
    units, k = list(case) + list(control), len(case)
    observed = statistic(list(case), list(control))
    if observed is None:
        raise ValueError("the statistic is not computable for the observed assignment")
    upper = lower = absolute = undefined = near = total = 0
    for chosen in combinations(range(len(units)), k):
        inside = set(chosen)
        value = statistic([units[i] for i in chosen], [units[i] for i in range(len(units)) if i not in inside])
        total += 1
        if value is None:
            undefined += 1
            upper, lower, absolute = upper + 1, lower + 1, absolute + 1
            continue
        upper += value >= observed
        lower += value <= observed
        absolute += abs(value) >= abs(observed)
        near += value != observed and abs(value - observed) <= NEAR
        near += abs(value) != abs(observed) and value != observed and abs(abs(value) - abs(observed)) <= NEAR
    p_upper, p_lower = Fraction(upper, total), Fraction(lower, total)
    return dict(observed=observed, assignments=total, undefined=undefined, near=near, p_upper=p_upper,
                p_lower=p_lower, p=min(Fraction(1), 2 * min(p_upper, p_lower)), p_absolute=Fraction(absolute, total),
                smallest_p=smallest_two_sided(k, len(units) - k), smallest_p_absolute=smallest_absolute(k, len(units) - k))


def shift_set(case, control, alpha=Fraction(1, 20)):
    """The shifts d that the doubling test of `case - d` against `control` does not reject at alpha.

    Direct search. For the difference of means, the statistic of every assignment is linear in d, so the
    p value can only change where the statistic of another assignment crosses the observed one. p is
    evaluated at every crossing and between neighbouring crossings, and the smallest and largest shift
    with p >= alpha are returned. `estimate` is the median of the crossings (one per other assignment).
    """
    case, control = [Fraction(v) for v in case], [Fraction(v) for v in control]
    k, n = len(case), len(case) + len(control)
    units = case + control
    observed_fixed = difference(case, control)
    lines = []  # statistic of an assignment at shift d is fixed - slope * d; the observed one has slope 1
    for chosen in combinations(range(n), k):
        inside = set(chosen)
        fixed = mean([units[i] for i in chosen]) - mean([units[i] for i in range(n) if i not in inside])
        moved_in = sum(1 for i in chosen if i < k)
        slope = Fraction(moved_in, k) - Fraction(k - moved_in, n - k)
        lines.append((fixed, slope))
    crossings = sorted((observed_fixed - fixed) / (1 - slope) for fixed, slope in lines if slope != 1)

    def p_at(d):
        here = observed_fixed - d
        upper = sum(fixed - slope * d >= here for fixed, slope in lines)
        lower = sum(fixed - slope * d <= here for fixed, slope in lines)
        return min(Fraction(1), 2 * Fraction(min(upper, lower), len(lines)))

    middle = (crossings[(len(crossings) - 1) // 2] + crossings[len(crossings) // 2]) / 2
    if smallest_two_sided(k, n - k) >= alpha:  # no shift can be rejected: the set is the whole line
        return dict(finite=False, low=None, high=None, estimate=middle, crossings=len(crossings))
    distinct = sorted(set(crossings))
    probes = list(distinct) + [(a + b) / 2 for a, b in zip(distinct, distinct[1:])]
    kept = [d for d in probes if p_at(d) >= alpha]
    return dict(finite=True, low=min(kept), high=max(kept), estimate=middle, crossings=len(crossings))


def holm(ps):
    """Holm step-down adjusted p values, in the order given."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adjusted, running = [None] * len(ps), Fraction(0)
    for rank, i in enumerate(order):
        running = max(running, min(Fraction(1), (len(ps) - rank) * Fraction(ps[i])))
        adjusted[i] = running
    return adjusted


def stratified_count(strata):
    """Number of assignments that keep the group sizes inside every stratum: product of C(n_s, k_s)."""
    total = 1
    for size, cases in strata:
        total *= comb(size, cases)
    return total


def midranks(values):
    """Ranks from 1, ties sharing the mean of their positions."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks, start = [None] * len(values), 0
    while start < len(order):
        stop = start
        while stop + 1 < len(order) and values[order[stop + 1]] == values[order[start]]:
            stop += 1
        for position in range(start, stop + 1):
            ranks[order[position]] = Fraction(start + stop + 2, 2)
        start = stop + 1
    return ranks


def spearman(first, second):
    """Rank correlation with mid-ranks. None when one side is constant."""
    a, b = midranks(list(first)), midranks(list(second))
    ma, mb = mean(a), mean(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    if va == 0 or vb == 0:
        return None
    return float(top) / (float(va) ** 0.5 * float(vb) ** 0.5)


def pairings(items):
    """Every way to split an even number of items into unordered pairs."""
    items = list(items)
    if not items:
        yield []
        return
    first = items[0]
    for index in range(1, len(items)):
        rest = items[1:index] + items[index + 1:]
        for tail in pairings(rest):
            yield [(first, items[index])] + tail


def rank(matrix):
    """Rank of a small matrix of rationals, by elimination."""
    rows = [[Fraction(v) for v in row] for row in matrix]
    done = 0
    for column in range(len(rows[0]) if rows else 0):
        pivot = next((r for r in range(done, len(rows)) if rows[r][column] != 0), None)
        if pivot is None:
            continue
        rows[done], rows[pivot] = rows[pivot], rows[done]
        for r in range(len(rows)):
            if r != done and rows[r][column] != 0:
                factor = rows[r][column] / rows[done][column]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[done])]
        done += 1
    return done
