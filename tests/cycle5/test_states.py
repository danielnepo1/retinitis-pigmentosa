"""Per-cell selection bound: how many control-like cells must be missing if selection alone moved a pool?

Synthetic counts only.
"""

from fractions import Fraction as F
import math
import unittest

import numpy as np

from retina_cycle5 import controls, states

HIGH, LOW = 4 / 7.5, 1 / 4.5        # Gnat2 share of the three cone outcomes with Gnat2 at 4 and at 1
HALF = 2 / 5.5                      # the same share with Gnat2 halved


def cells(rng, n, shares, weights, spread=0.0, depth=19):
    """Gnat2 counts and totals of the three outcomes for ``n`` cells drawn from a mixture of states."""
    state = rng.choice(len(shares), size=n, p=weights)
    logit = np.log(np.array(shares)[state] / (1 - np.array(shares)[state])) + rng.normal(0, spread, n)
    total = rng.poisson(depth, n) + 1
    return rng.binomial(total, 1 / (1 + np.exp(-logit))), total


def cohort(seed, wt, rp, animals=6, n=150, spread=0.3):
    rng = np.random.default_rng(seed)
    out = []
    for arm, (shares, weights) in (("WT", wt), ("RP", rp)):
        for i in range(animals):
            x, m = cells(rng, n, shares, weights, spread)
            out.append(dict(animal=f"{arm}{i}", arm=arm, x=x, m=m))
    return out


class Mixing(unittest.TestCase):
    def test_two_states_are_recovered_from_counts(self):
        rng = np.random.default_rng(1)
        x, m = cells(rng, 4000, [HIGH, LOW], [0.8, 0.2])
        weights, _ = states.npmle(states.likelihood(x, m))
        near = lambda value: weights[np.abs(states.GRID - value) <= 0.08].sum()
        self.assertAlmostEqual(near(HIGH), 0.8, delta=0.06)
        self.assertAlmostEqual(near(LOW), 0.2, delta=0.06)

    def test_a_restricted_fit_never_beats_the_free_fit(self):
        rng = np.random.default_rng(2)
        table = states.likelihood(*cells(rng, 300, [HIGH, LOW], [0.5, 0.5]))
        _, free = states.npmle(table)
        _, held = states.npmle(table, allowed=states.GRID > 0.4)
        self.assertLessEqual(held, free + 1e-9)
        self.assertLess(held, free - 5)

class SelectionBound(unittest.TestCase):
    """Keeping only the control-like cells of lowest share is the cheapest way for selection to lower a mean."""

    def weights(self, **mass):
        w = np.zeros(len(states.GRID))
        for index, value in mass.items():
            w[int(index[1:])] = value
        return w

    def mean(self, w):
        return float(w @ states.GRID)

    def test_an_arm_at_the_control_mean_needs_no_selection(self):
        w = self.weights(i10=0.3, i25=0.7)
        self.assertEqual(states.selection_bound(self.mean(w), w, 1000)["lower"], 0.0)

    def test_the_mandated_two_state_shift_needs_three_cones_in_four_missing(self):
        control, arm = self.weights(i10=0.2, i25=0.8), self.weights(i10=0.8, i25=0.2)
        self.assertAlmostEqual(states.selection_bound(self.mean(arm), control, 10**9)["lower"], 0.75, places=6)
        self.assertEqual(float(controls.selection_loss([F(4), F(1)], [F(4, 5), F(1, 5)], F(8, 5))["loss"]), 0.75)

    def test_uncertainty_about_the_arm_mean_lowers_the_bound(self):
        control, arm = self.weights(i10=0.2, i25=0.8), self.weights(i10=0.8, i25=0.2)
        shrunk = states.selection_bound(self.mean(arm), control, 10**9, error=0.02)["lower"]
        self.assertLess(shrunk, 0.75)
        self.assertGreater(shrunk, 0.55)

    def test_a_mean_below_every_control_cell_is_bounded_by_what_the_control_sample_can_exclude(self):
        control = self.weights(i25=1.0)
        self.assertAlmostEqual(states.selection_bound(float(states.GRID[10]), control, 450)["lower"], 1 - 3 / 450)

    def test_a_shift_upward_is_read_in_the_other_direction(self):
        control, arm = self.weights(i10=0.8, i25=0.2), self.weights(i10=0.2, i25=0.8)
        b = states.selection_bound(self.mean(arm), control, 10**9)
        self.assertEqual(b["lower"], 0.0)
        self.assertAlmostEqual(b["upper"], 0.75, places=6)


class Cohorts(unittest.TestCase):
    def test_reweighting_states_that_the_control_already_has_gives_a_bound_below_its_true_cost(self):
        r = states.cohort_test(cohort(3, ([HIGH, LOW], [0.8, 0.2]), ([HIGH, LOW], [0.2, 0.8])))
        self.assertEqual(r["verdict"], "SELECTION_BOUND")
        self.assertLessEqual(r["p_upper"], F(1, 20))
        self.assertLessEqual(r["bound"]["RP"], 0.75)
        self.assertGreater(r["bound"]["RP"], 0.45)

    def test_a_uniform_halving_needs_most_cones_missing(self):
        r = states.cohort_test(cohort(4, ([HIGH], [1.0]), ([HALF], [1.0])))
        self.assertEqual(r["verdict"], "SELECTION_NEEDS_MOST_CONES")
        self.assertLessEqual(r["p_upper"], F(1, 20))
        self.assertGreaterEqual(r["bound"]["RP"], states.MOST)

    def test_a_new_state_in_four_cones_in_five_needs_most_cones_missing(self):
        r = states.cohort_test(cohort(5, ([HIGH], [1.0]), ([HIGH, LOW], [0.2, 0.8])))
        self.assertEqual(r["verdict"], "SELECTION_NEEDS_MOST_CONES")
        self.assertGreater(r["bound"]["RP"], 0.9)

    def test_a_new_state_in_one_cone_in_five_is_priced_only_by_how_far_it_moves_the_mean(self):
        r = states.cohort_test(cohort(10, ([HIGH], [1.0]), ([HIGH, LOW], [0.8, 0.2])))
        self.assertEqual(r["verdict"], "SELECTION_BOUND")
        self.assertGreater(r["bound"]["RP"], states.EFFECT_MIN)
        self.assertLess(r["bound"]["RP"], 0.5)      # about one half would match the mean exactly

    def test_identical_arms_give_no_bound(self):
        r = states.cohort_test(cohort(6, ([HIGH], [1.0]), ([HIGH], [1.0])))
        self.assertEqual(r["verdict"], "NO_BOUND")
        self.assertLess(r["bound"]["RP"], 0.10)

    def test_two_animals_per_arm_cannot_carry_the_test(self):
        r = states.cohort_test(cohort(7, ([HIGH], [1.0]), ([HALF], [1.0]), animals=2))
        self.assertEqual(r["verdict"], "INSUFFICIENT")
        self.assertEqual(r["reason"], "FEWER_THAN_4_ANIMALS_PER_ARM")

    def test_animals_with_few_informative_cells_are_not_used(self):
        r = states.cohort_test(cohort(8, ([HIGH], [1.0]), ([HALF], [1.0]), n=12))
        self.assertEqual(r["verdict"], "INSUFFICIENT")

    def test_per_animal_values_are_reported(self):
        r = states.cohort_test(cohort(4, ([HIGH], [1.0]), ([HALF], [1.0])))
        self.assertEqual(len(r["animals"]), 12)
        self.assertEqual(set(r["animals"][0]), {"animal", "arm", "cells", "available", "share", "bound", "upper"})

    def test_every_animal_is_scored_on_the_same_number_of_cells(self):
        animals = cohort(9, ([HIGH], [1.0]), ([HIGH], [1.0]))
        rng = np.random.default_rng(9)
        for a in animals:
            if a["arm"] == "RP":
                a["x"], a["m"] = cells(rng, 450, [HIGH], [1.0], 0.3)
        r = states.cohort_test(animals)
        self.assertEqual({a["cells"] for a in r["animals"]}, {r["cells_per_animal"]})
        self.assertLessEqual(r["cells_per_animal"], 150)
        self.assertEqual(max(a["available"] for a in r["animals"]), 450)


class Bounds(unittest.TestCase):
    def test_death_alone_needs_three_cones_in_four_gone_to_make_the_control_shift(self):
        r = controls.selection_loss([F(4), F(1)], [F(4, 5), F(1, 5)], target=F(8, 5))
        self.assertEqual(r["loss"], F(3, 4))
        self.assertEqual(r["loss_by_level"], {F(4): F(15, 16), F(1): F(0)})

    def test_no_loss_is_needed_when_the_target_is_not_lower(self):
        self.assertEqual(controls.selection_loss([4, 1], [F(4, 5), F(1, 5)], target=F(17, 5))["loss"], 0)

    def test_selection_cannot_reach_below_the_lowest_state(self):
        self.assertIsNone(controls.selection_loss([4, 1], [F(4, 5), F(1, 5)], target=F(1, 2))["loss"])

    def test_a_continuum_also_needs_most_cells_gone(self):
        levels = [F(k, 10) for k in range(5, 16)]                  # eleven equally common levels, mean 1
        r = controls.selection_loss(levels, [F(1, 11)] * 11, target=F(3, 5))
        self.assertEqual(r["loss"], F(8, 11))                     # only the levels 0.5, 0.6 and 0.7 may stay

    def test_cones_missing_from_the_pool_widen_what_the_population_can_be(self):
        r = controls.coverage_bounds(selected_mean=F(25, 7), coverage=F(21, 50), low=F(1), high=F(4), reference=F(4))
        self.assertAlmostEqual(r["low"], math.log2(0.52), places=12)
        self.assertAlmostEqual(r["high"], math.log2(0.955), places=12)

    def test_full_coverage_leaves_no_room(self):
        r = controls.coverage_bounds(selected_mean=F(2), coverage=F(1), low=F(1), high=F(4), reference=F(4))
        self.assertEqual(r["low"], r["high"])


if __name__ == "__main__":
    unittest.main()
