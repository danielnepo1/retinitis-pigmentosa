"""Exact permutation arithmetic for contrasts between a few animals, with or without strata.

The unit is the animal. Every assignment that keeps the number of treated animals in each
stratum is enumerated, so nothing is sampled. Rational arithmetic keeps ties exact.

Two-sided p-values follow the doubling rule that the repository already locked for the
litter-stratified Müller contrast: ``min(1, 2 * min(upper, lower))``. The absolute-value
rule is reported beside it only to show where the two disagree.
"""

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, product
import math


@dataclass(frozen=True)
class Stratum:
    name: str
    members: tuple
    treated: frozenset


@dataclass(frozen=True)
class Design:
    strata: tuple
    dropped_strata: list = field(default_factory=list)

    @classmethod
    def from_arms(cls, strata, treated, drop=()):
        """``strata`` maps a stratum name to ``{arm: [animals]}``. A stratum left with one arm is dropped."""
        gone, kept, lost = set(drop), [], []
        for name in sorted(strata):
            arms = {arm: [a for a in animals if a not in gone] for arm, animals in strata[name].items()}
            cases = arms.get(treated, [])
            controls = [a for arm, animals in arms.items() if arm != treated for a in animals]
            if cases and controls:
                kept.append(Stratum(name, tuple(sorted(cases + controls)), frozenset(cases)))
            else:
                lost.append(name)
        return cls(tuple(kept), lost)

    @classmethod
    def unstratified(cls, treated, control):
        return cls((Stratum("all", tuple(sorted([*treated, *control])), frozenset(treated)),))

    @property
    def defined(self):
        return bool(self.strata)

    @property
    def observed(self):
        return frozenset(a for s in self.strata for a in s.treated)

    def count(self):
        if not self.strata:
            return 0
        return math.prod(math.comb(len(s.members), len(s.treated)) for s in self.strata)

    def assignments(self):
        """Every set of treated animals that keeps the treated count of each stratum."""
        if not self.strata:
            return
        choices = [combinations(s.members, len(s.treated)) for s in self.strata]
        for parts in product(*choices):
            yield frozenset(a for part in parts for a in part)

    def weights(self, rule="size"):
        if rule == "equal":
            return [Fraction(1, len(self.strata))] * len(self.strata)
        if rule != "size":
            raise ValueError("weights must be 'size' or 'equal'")
        total = sum(len(s.members) for s in self.strata)
        return [Fraction(len(s.members), total) for s in self.strata]


def _statistic(design, weights, values, treated):
    """Weighted sum over strata of mean(treated) minus mean(control)."""
    total = Fraction(0)
    for s, w in zip(design.strata, weights):
        cases = [values[a] for a in s.members if a in treated]
        controls = [values[a] for a in s.members if a not in treated]
        total += w * (sum(cases) / len(cases) - sum(controls) / len(controls))
    return total


def _exact(design, values):
    if not design.defined:
        raise ValueError("no stratum holds both arms")
    missing = [a for s in design.strata for a in s.members if a not in values]
    if missing:
        raise ValueError(f"no value for {sorted(missing)}")
    return {a: Fraction(values[a]) for s in design.strata for a in s.members}


def minimum_two_sided(assignments):
    """Smallest two-sided p-value that the doubling rule can return."""
    return min(Fraction(1), Fraction(2, assignments))


def exact_test(design, values, weights="size"):
    """Observed statistic and exact p-values. The observed assignment counts in both tails."""
    values, w = _exact(design, values), design.weights(weights)
    observed = _statistic(design, w, values, design.observed)
    every = [_statistic(design, w, values, a) for a in design.assignments()]
    n = len(every)
    upper = Fraction(sum(t >= observed for t in every), n)
    lower = Fraction(sum(t <= observed for t in every), n)
    return dict(
        observed=observed, assignments=n, p_upper=upper, p_lower=lower,
        p_two_sided_doubling=min(Fraction(1), 2 * min(upper, lower)),
        p_two_sided_absolute=Fraction(sum(abs(t) >= abs(observed) for t in every), n),
        minimum_two_sided=minimum_two_sided(n),
    )


def breakpoints(design, values, weights="size"):
    """Shifts at which another assignment becomes as extreme as the observed one.

    Subtracting a shift ``d`` from every treated animal moves the statistic of assignment
    ``a`` by ``-d * c_a``, where ``c_a`` is the statistic of the treatment indicator itself.
    The observed assignment has ``c = 1`` and every other one has less. Assignment ``a``
    therefore ties with the observed one at exactly one shift. Without strata and for a
    single swap that shift is the difference between one treated and one control animal.
    """
    values, w = _exact(design, values), design.weights(weights)
    marker = {a: Fraction(int(a in design.observed)) for a in values}
    observed = _statistic(design, w, values, design.observed)
    out = []
    for a in design.assignments():
        if a == design.observed:
            continue
        out.append((observed - _statistic(design, w, values, a)) / (1 - _statistic(design, w, marker, a)))
    return sorted(out)


def shift_interval(design, values, alpha=Fraction(1, 20), weights="size"):
    """Confidence set for a constant shift, by inverting the exact two-sided doubling test.

    The set is every shift that the test does not reject at ``alpha``. It is unbounded
    whenever the smallest attainable p-value is above ``alpha``. No finite interval is
    invented in that case.
    """
    points = breakpoints(design, values, weights)
    n, alpha = len(points) + 1, Fraction(alpha)
    rank = math.floor(alpha * n / 2)
    middle = len(points) // 2
    estimate = points[middle] if len(points) % 2 else (points[middle - 1] + points[middle]) / 2
    out = dict(assignments=n, alpha=alpha, attainable_level=1 - minimum_two_sided(n),
               estimate=estimate, finite=rank >= 1)
    if rank >= 1:
        return out | dict(low=points[rank - 1], high=points[-rank])
    return out | dict(low=-math.inf, high=math.inf)


def design_table(strata, treated, unverified):
    """What each design of a small cohort can show, before any value is read."""
    def members(drop):
        cases = [a for arms in strata.values() for a in arms.get(treated, []) if a not in drop]
        controls = [a for arms in strata.values() for arm, xs in arms.items() if arm != treated
                    for a in xs if a not in drop]
        return cases, controls

    designs = {
        "unstratified, all animals": Design.unstratified(*members(())),
        f"unstratified, without {unverified}": Design.unstratified(*members((unverified,))),
        "by litter, all animals": Design.from_arms(strata, treated),
        f"by litter, without {unverified}": Design.from_arms(strata, treated, drop=(unverified,)),
    }
    rows = []
    for name, d in designs.items():
        n = d.count()
        rows.append(dict(
            design=name, assignments=n, minimum_two_sided_p=minimum_two_sided(n),
            p_below_0_05_possible=minimum_two_sided(n) <= Fraction(1, 20),
            finite_95_interval_possible=math.floor(Fraction(1, 20) * n / 2) >= 1,
            highest_level_with_a_finite_interval=1 - minimum_two_sided(n)))
    return rows
