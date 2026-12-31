"""Exact identifiability controls of Cycle 5. Evidence grade F1: arithmetic, no biological sample."""

from fractions import Fraction as F
import math
import unittest

from retina_cycle5 import controls


class MixtureControl(unittest.TestCase):
    """Two cone states with Gnat2 = 4 and 1. Only the share of the high state changes."""

    def setUp(self):
        self.c = controls.mixture_control()

    def test_mean_gnat2_is_3_4_then_1_6(self):
        self.assertEqual(self.c["mean_Gnat2"], {"WT": F(17, 5), "RP": F(8, 5)})

    def test_pooled_shift_is_log2_of_8_over_17(self):
        self.assertAlmostEqual(self.c["log2_fc_Gnat2"], math.log2(8 / 17), places=12)
        self.assertAlmostEqual(self.c["log2_fc_Gnat2"], -1.0875, places=4)

    def test_comparators_do_not_move_so_S_equals_the_gnat2_shift(self):
        self.assertEqual(self.c["log2_fc_comparators"], 0.0)
        self.assertEqual(self.c["S"], self.c["log2_fc_Gnat2"])

    def test_no_state_changes_its_own_expression(self):
        self.assertEqual(self.c["within_state_log2_fc"], {"high": 0.0, "low": 0.0})

    def test_the_whole_shift_is_composition(self):
        d = self.c["decomposition"]
        self.assertEqual(d, {"composition": F(-9, 5), "within": F(0), "total": F(-9, 5)})

    def test_shift_standardised_to_wt_composition_is_zero(self):
        self.assertEqual(self.c["S_standardised_to_WT_shares"], 0.0)

    def test_it_would_meet_the_registered_thresholds_for_S(self):
        # The G6 and M1 minimum is S <= -0.50. A pure composition shift clears it.
        self.assertLess(self.c["S"], -0.50)


class Decomposition(unittest.TestCase):
    def test_the_two_terms_always_add_up_to_the_difference_in_means(self):
        shares_a, shares_b = [F(7, 10), F(2, 10), F(1, 10)], [F(1, 10), F(3, 10), F(6, 10)]
        levels_a, levels_b = [F(4), F(2), F(1)], [F(3), F(2), F(1, 2)]
        d = controls.decompose(shares_a, shares_b, levels_a, levels_b)
        mean = lambda p, m: sum(x * y for x, y in zip(p, m))
        self.assertEqual(d["composition"] + d["within"], mean(shares_b, levels_b) - mean(shares_a, levels_a))
        self.assertEqual(d["total"], d["composition"] + d["within"])

    def test_a_uniform_change_inside_every_state_is_all_within(self):
        shares = [F(4, 5), F(1, 5)]
        d = controls.decompose(shares, shares, [F(4), F(1)], [F(2), F(1, 2)])
        self.assertEqual(d["composition"], 0)
        self.assertEqual(d["within"], F(-17, 10))

    def test_shares_must_sum_to_one(self):
        with self.assertRaises(ValueError):
            controls.decompose([F(1, 2), F(1, 3)], [F(1, 2), F(1, 2)], [1, 1], [1, 1])


class ObservedFractions(unittest.TestCase):
    """Captured fractions identify (true number x recovery) up to scale, never the true number."""

    def test_half_the_cones_lost_can_look_exactly_like_no_loss(self):
        twins = controls.fraction_twins()
        self.assertEqual(twins["no_loss"]["observed_fractions"], twins["half_lost"]["observed_fractions"])
        self.assertEqual(twins["no_loss"]["true"]["cone"], 2 * twins["half_lost"]["true"]["cone"])

    def test_equal_loss_in_every_class_leaves_fractions_unchanged(self):
        before = controls.observed_fractions({"rod": 7000, "cone": 300, "other": 2700}, {})
        after = controls.observed_fractions({"rod": 3500, "cone": 150, "other": 1350}, {})
        self.assertEqual(before, after)

    def test_constant_numbers_with_half_recovery_halve_the_observed_cone_share(self):
        numbers = {"rod": 7000, "cone": 300, "other": 2700}
        full = controls.observed_fractions(numbers, {})
        fragile = controls.observed_fractions(numbers, {"cone": F(1, 2)})
        self.assertEqual(full["cone"], F(3, 100))
        self.assertEqual(fragile["cone"], F(150, 9850))

    def test_rod_death_raises_the_cone_share_without_a_single_new_cone(self):
        healthy = controls.observed_fractions({"rod": 7000, "cone": 300, "other": 2700}, {})
        rods_gone = controls.observed_fractions({"rod": 2800, "cone": 300, "other": 2700}, {})
        self.assertGreater(rods_gone["cone"], healthy["cone"])


class MarkerVotes(unittest.TestCase):
    def test_veto_survival_is_the_poisson_zero_class(self):
        self.assertAlmostEqual(controls.veto_survival(300, 0.01), math.exp(-3.0), places=15)
        self.assertEqual(controls.veto_survival(0, 0.5), 1.0)

    def test_more_ambient_rod_rna_removes_more_true_cones(self):
        self.assertLess(controls.veto_survival(300, 0.008), controls.veto_survival(150, 0.004))

    def test_two_of_three_votes_matches_the_binomial_formula(self):
        lam = 0.7
        p = 1 - math.exp(-lam)
        self.assertAlmostEqual(controls.vote_probability([lam] * 3, 2), 3 * p * p * (1 - p) + p ** 3, places=15)

    def test_halving_every_marker_lowers_the_chance_of_being_called_a_cone(self):
        full = controls.vote_probability([2.0, 1.0, 0.5], 2)
        half = controls.vote_probability([1.0, 0.5, 0.25], 2)
        self.assertLess(half, full)


class SelectedPool(unittest.TestCase):
    """A pool of classified cells is not the population when recognition depends on the state."""

    def test_state_dependent_recognition_hides_most_of_a_true_deficit(self):
        r = controls.selected_pool(shares=[F(2, 5), F(3, 5)], recall=[F(9, 10), F(1, 10)],
                                   levels=[F(4), F(1)], reference=F(4))
        self.assertEqual(r["coverage"], F(21, 50))
        self.assertAlmostEqual(r["population_log2"], math.log2(2.2 / 4), places=12)
        self.assertAlmostEqual(r["selected_log2"], math.log2((F(150, 100) / F(42, 100)) / 4), places=12)
        self.assertGreater(r["selected_log2"], r["population_log2"] + 0.6)

    def test_state_blind_recognition_keeps_the_estimate_and_only_loses_cells(self):
        r = controls.selected_pool(shares=[F(2, 5), F(3, 5)], recall=[F(1, 2), F(1, 2)],
                                   levels=[F(4), F(1)], reference=F(4))
        self.assertEqual(r["selected_log2"], r["population_log2"])
        self.assertEqual(r["coverage"], F(1, 2))


class Dispersion(unittest.TestCase):
    """A mixture changes the spread between cells. A uniform change does not."""

    def test_between_cell_cv2_of_the_control(self):
        self.assertEqual(controls.between_cell_cv2([F(4, 5), F(1, 5)], [4, 1]), F(13 * 25, 289) - 1)
        self.assertEqual(controls.between_cell_cv2([F(1, 5), F(4, 5)], [4, 1]), F(9, 16))

    def test_uniform_scaling_leaves_cv2_unchanged(self):
        shares = [F(4, 5), F(1, 5)]
        self.assertEqual(controls.between_cell_cv2(shares, [4, 1]),
                         controls.between_cell_cv2(shares, [F(32, 17), F(8, 17)]))

    def test_one_state_has_no_between_cell_spread(self):
        self.assertEqual(controls.between_cell_cv2([F(1)], [F(8, 5)]), 0)


if __name__ == "__main__":
    unittest.main()
