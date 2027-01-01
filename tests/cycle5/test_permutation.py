"""Exact permutation arithmetic for small animal cohorts. No biological value is used here."""

from fractions import Fraction as F
import itertools
import math
import random
import unittest

from retina_cycle5 import permutation as perm

LITTERS = {"N1": {"WT": ["WT_1", "WT_2"], "Het": ["Het_1"]},
           "N2": {"WT": ["WT_3", "WT_4"], "Het": ["Het_3", "Het_4", "Het_5"]}}


def design(litters=LITTERS, drop=()):
    return perm.Design.from_arms(litters, treated="Het", drop=drop)


class Counts(unittest.TestCase):
    def test_four_against_four_without_strata_has_70_assignments(self):
        d = perm.Design.unstratified(["a", "b", "c", "d"], ["e", "f", "g", "h"])
        self.assertEqual(d.count(), 70)

    def test_three_against_four_without_strata_has_35(self):
        d = perm.Design.unstratified(["a", "b", "c"], ["e", "f", "g", "h"])
        self.assertEqual(d.count(), 35)

    def test_full_cohort_stratified_by_litter_has_30(self):
        self.assertEqual(design().count(), 30)
        self.assertEqual(len(list(design().assignments())), 30)

    def test_without_het_5_it_has_18(self):
        self.assertEqual(design(drop=["Het_5"]).count(), 18)

    def test_a_litter_left_with_one_arm_carries_no_contrast(self):
        d = design(drop=["Het_1"])
        self.assertEqual(d.count(), 10)
        self.assertEqual([s.name for s in d.strata], ["N2"])
        self.assertEqual(d.dropped_strata, ["N1"])

    def test_one_eligible_animal_leaves_nothing_to_compare(self):
        keep = {"Het_3"}
        every = [a for arms in LITTERS.values() for xs in arms.values() for a in xs]
        d = design(drop=[a for a in every if a not in keep])
        self.assertEqual(d.count(), 0)
        self.assertFalse(d.defined)

    def test_the_observed_assignment_is_among_the_enumerated_ones(self):
        d = design()
        self.assertIn(d.observed, set(d.assignments()))


class PValues(unittest.TestCase):
    def test_complete_separation_four_against_four_gives_2_over_70_under_both_conventions(self):
        d = perm.Design.unstratified(["a", "b", "c", "d"], ["e", "f", "g", "h"])
        values = dict(zip("abcdefgh", [10, 11, 12, 13, 1, 2, 3, 4]))
        t = perm.exact_test(d, values)
        self.assertEqual(t["p_two_sided_doubling"], F(2, 70))
        self.assertEqual(t["p_two_sided_absolute"], F(2, 70))
        self.assertEqual(t["p_upper"], F(1, 70))

    def test_unequal_groups_make_the_two_conventions_disagree(self):
        d = perm.Design.unstratified(["a", "b", "c"], ["e", "f", "g", "h"])
        values = dict(zip("abcefgh", [10, 11, 12, 0, 1, 2, 3]))
        t = perm.exact_test(d, values)
        self.assertEqual(t["p_two_sided_doubling"], F(2, 35))
        self.assertEqual(t["p_two_sided_absolute"], F(1, 35))

    def test_minimum_two_sided_p_under_doubling_is_two_over_the_count(self):
        self.assertEqual(perm.minimum_two_sided(70), F(2, 70))
        self.assertEqual(perm.minimum_two_sided(35), F(2, 35))
        self.assertEqual(perm.minimum_two_sided(30), F(2, 30))
        self.assertEqual(perm.minimum_two_sided(18), F(2, 18))

    def test_only_the_unstratified_full_cohort_can_reach_five_percent(self):
        self.assertTrue(perm.minimum_two_sided(70) <= F(1, 20))
        for n in (35, 30, 18):
            self.assertTrue(perm.minimum_two_sided(n) > F(1, 20))

    def test_stratified_statistic_weights_litters_by_size(self):
        d = design()
        values = {"WT_1": 0, "WT_2": 2, "Het_1": 5, "WT_3": 1, "WT_4": 3, "Het_3": 4, "Het_4": 6, "Het_5": 8}
        # N1: 5 - 1 = 4, weight 3/8. N2: 6 - 2 = 4, weight 5/8.
        self.assertEqual(perm.exact_test(d, values)["observed"], F(4))

    def test_complete_separation_inside_both_litters_gives_2_over_30(self):
        d = design()
        values = {"WT_1": 0, "WT_2": 2, "Het_1": 5, "WT_3": 1, "WT_4": 3, "Het_3": 4, "Het_4": 6, "Het_5": 8}
        t = perm.exact_test(d, values)
        self.assertEqual(t["assignments"], 30)
        self.assertEqual(t["p_two_sided_doubling"], F(2, 30))

    def test_a_tie_with_the_observed_statistic_counts_in_both_tails(self):
        d = perm.Design.unstratified(["a"], ["b", "c"])
        t = perm.exact_test(d, {"a": 1, "b": 1, "c": 0})
        # Statistics: a 1/2 (observed), b 1/2 (tie), c -1.
        self.assertEqual(t["p_upper"], F(2, 3))
        self.assertEqual(t["p_lower"], F(1))
        self.assertEqual(t["p_two_sided_doubling"], F(1))

    def test_missing_value_is_refused(self):
        d = perm.Design.unstratified(["a"], ["b"])
        with self.assertRaises(ValueError):
            perm.exact_test(d, {"a": 1})


class Intervals(unittest.TestCase):
    def brute_force_p(self, d, values, delta):
        shifted = {k: (v - delta if k in d.observed else v) for k, v in values.items()}
        return perm.exact_test(d, shifted)["p_two_sided_doubling"]

    def test_four_against_four_has_a_finite_interval_from_min_minus_max_to_max_minus_min(self):
        d = perm.Design.unstratified(["a", "b", "c", "d"], ["e", "f", "g", "h"])
        values = dict(zip("abcdefgh", [F(3), F(5), F(4), F(9), F(1), F(2), F(6), F(0)]))
        i = perm.shift_interval(d, values, alpha=F(1, 20))
        self.assertTrue(i["finite"])
        self.assertEqual((i["low"], i["high"]), (F(3) - F(6), F(9) - F(0)))
        self.assertEqual(i["attainable_level"], 1 - F(2, 70))

    def test_three_against_four_has_no_finite_95_percent_interval(self):
        d = perm.Design.unstratified(["a", "b", "c"], ["e", "f", "g", "h"])
        values = dict(zip("abcefgh", [10, 11, 12, 0, 1, 2, 3]))
        i = perm.shift_interval(d, values, alpha=F(1, 20))
        self.assertFalse(i["finite"])
        self.assertEqual((i["low"], i["high"]), (-math.inf, math.inf))
        self.assertEqual(i["attainable_level"], 1 - F(2, 35))

    def test_at_its_attainable_level_three_against_four_gives_min_minus_max_to_max_minus_min(self):
        d = perm.Design.unstratified(["a", "b", "c"], ["e", "f", "g", "h"])
        values = dict(zip("abcefgh", [10, 11, 12, 0, 1, 2, 3]))
        i = perm.shift_interval(d, values, alpha=F(2, 35))
        self.assertTrue(i["finite"])
        self.assertEqual((i["low"], i["high"]), (10 - 3, 12 - 0))

    def test_litter_strata_have_no_finite_95_percent_interval_with_30_or_18_assignments(self):
        values = {"WT_1": 0, "WT_2": 2, "Het_1": 5, "WT_3": 1, "WT_4": 3, "Het_3": 4, "Het_4": 6, "Het_5": 8}
        for drop in ((), ("Het_5",)):
            i = perm.shift_interval(design(drop=drop), values, alpha=F(1, 20))
            self.assertFalse(i["finite"], drop)

    def test_litter_strata_at_the_attainable_level_use_the_widest_litter_bounds(self):
        values = {"WT_1": 0, "WT_2": 2, "Het_1": 5, "WT_3": 1, "WT_4": 3, "Het_3": 4, "Het_4": 6, "Het_5": 8}
        i = perm.shift_interval(design(), values, alpha=F(2, 30))
        # N1: [5 - 2, 5 - 0]. N2: [4 - 3, 8 - 1].
        self.assertEqual((i["low"], i["high"]), (1, 7))

    def test_interval_agrees_with_test_inversion_on_random_small_cohorts(self):
        rng = random.Random(20261231)
        for _ in range(40):
            nt, nc = rng.choice([(2, 2), (2, 3), (3, 3), (3, 4), (4, 4)])
            names = [f"t{i}" for i in range(nt)] + [f"c{i}" for i in range(nc)]
            d = perm.Design.unstratified(names[:nt], names[nt:])
            values = {n: F(rng.randint(-30, 30), rng.randint(1, 4)) for n in names}
            alpha = perm.minimum_two_sided(d.count())
            i = perm.shift_interval(d, values, alpha=alpha)
            self.assertTrue(i["finite"])
            if i["low"] == i["high"]:
                continue
            eps = F(1, 10 ** 9)
            self.assertGreater(self.brute_force_p(d, values, i["low"] + eps), alpha)
            self.assertGreater(self.brute_force_p(d, values, i["high"] - eps), alpha)
            self.assertLessEqual(self.brute_force_p(d, values, i["low"] - eps), alpha)
            self.assertLessEqual(self.brute_force_p(d, values, i["high"] + eps), alpha)

    def test_stratified_interval_agrees_with_test_inversion(self):
        rng = random.Random(7)
        d = design()
        every = [a for s in d.strata for a in s.members]
        for _ in range(20):
            values = {a: F(rng.randint(-40, 40), rng.randint(1, 3)) for a in every}
            alpha = F(4, 30)
            i = perm.shift_interval(d, values, alpha=alpha)
            eps = F(1, 10 ** 9)
            self.assertGreater(self.brute_force_p(d, values, i["low"] + eps), alpha)
            self.assertLessEqual(self.brute_force_p(d, values, i["low"] - eps), alpha)
            self.assertGreater(self.brute_force_p(d, values, i["high"] - eps), alpha)
            self.assertLessEqual(self.brute_force_p(d, values, i["high"] + eps), alpha)

    def test_point_estimate_is_the_median_breakpoint(self):
        d = perm.Design.unstratified(["a", "b"], ["c", "d"])
        values = {"a": 5, "b": 9, "c": 1, "d": 2}
        # Four single swaps give 3, 4, 7 and 8. Swapping both pairs gives 7 - 3/2.
        self.assertEqual(perm.shift_interval(d, values, alpha=F(1, 3))["estimate"], F(11, 2))


class Table(unittest.TestCase):
    def test_design_table_reports_what_each_design_can_and_cannot_show(self):
        rows = {r["design"]: r for r in perm.design_table(LITTERS, treated="Het", unverified="Het_5")}
        self.assertEqual(rows["unstratified, all animals"]["assignments"], 70)
        self.assertEqual(rows["unstratified, without Het_5"]["assignments"], 35)
        self.assertEqual(rows["by litter, all animals"]["assignments"], 30)
        self.assertEqual(rows["by litter, without Het_5"]["assignments"], 18)
        self.assertTrue(rows["unstratified, all animals"]["finite_95_interval_possible"])
        for name in ("unstratified, without Het_5", "by litter, all animals", "by litter, without Het_5"):
            self.assertFalse(rows[name]["finite_95_interval_possible"], name)
            self.assertFalse(rows[name]["p_below_0_05_possible"], name)


if __name__ == "__main__":
    unittest.main()
