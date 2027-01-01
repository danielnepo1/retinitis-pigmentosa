"""T: exact permutation arithmetic of Cycle 6, against values that can be worked by hand."""

from fractions import Fraction as F
import unittest

from retina_cycle6 import exact


class Exact(unittest.TestCase):
    def test_complete_separation(self):
        three = exact.test([1, 2, 3], [7, 8, 9])
        self.assertEqual((three["assignments"], three["p"], three["p_lower"], three["p_absolute"]), (20, F(1, 10), F(1, 20), F(1, 10)))
        six = exact.test([0, 1, 2, 3, 4, 5], [10, 11, 12, 13, 14, 15])
        self.assertEqual((six["assignments"], six["p"]), (924, F(1, 462)))

    def test_smallest_p(self):
        self.assertEqual(exact.smallest_two_sided(3, 6), F(1, 42))   # doubling rule: 2 / 84
        self.assertEqual(exact.smallest_two_sided(4, 3), F(2, 35))
        self.assertEqual(exact.smallest_absolute(4, 3), F(1, 35))    # absolute-value rule, unequal groups
        self.assertEqual(exact.smallest_absolute(3, 3), F(1, 10))
        self.assertEqual(exact.smallest_two_sided(2, 2), F(1, 3))
        self.assertEqual(exact.smallest_two_sided(1, 1), F(1))

    def test_ties_count_in_both_tails(self):
        found = exact.test([1, 1], [1, 1])
        self.assertEqual((found["p_upper"], found["p_lower"], found["p"]), (F(1), F(1), F(1)))

    def test_statistic_is_computed_again_for_every_assignment(self):
        calls = []
        def centred(case, control):  # a statistic that depends on who the controls are
            calls.append(tuple(control))
            base = sum(control) / len(control)
            return sum(v - base for v in case) / len(case)
        exact.test([1, 2], [5, 6], centred)
        self.assertEqual(len(set(calls)), 6)

    def test_undefined_statistic_counts_as_extreme(self):
        found = exact.test([1, 2], [3, 4], lambda case, control: None if 4 in case and 3 in case else F(sum(case) - sum(control)))
        self.assertEqual(found["undefined"], 1)
        self.assertEqual(found["p_lower"], F(2, 6))

    def test_shift_set(self):
        case, control = [10, 11, 12, 13, 14, 15], [0, 1, 2, 3, 4, 5]
        found = exact.shift_set(case, control)
        self.assertTrue(found["finite"] and found["low"] <= 10 <= found["high"])
        for d, inside in ((found["low"], True), (found["high"], True), (found["low"] - 1, False), (found["high"] + 1, False)):
            self.assertEqual(exact.test([v - d for v in case], control)["p"] >= F(1, 20), inside)
        self.assertFalse(exact.shift_set([1, 2, 3], [4, 5, 6])["finite"])  # 3 against 3 cannot reach 1/20

    def test_holm(self):
        self.assertEqual(exact.holm([F(1, 100), F(1, 50), F(1, 2)]), [F(3, 100), F(1, 25), F(1, 2)])
        self.assertEqual(exact.holm([F(1, 2), F(1, 100)]), [F(1, 2), F(1, 50)])

    def test_pairings_and_strata(self):
        self.assertEqual(len(list(exact.pairings(range(6)))), 15)
        self.assertEqual(exact.stratified_count([(3, 1), (5, 3)]), 30)
        self.assertEqual(exact.stratified_count([(3, 1), (4, 2)]), 18)

    def test_rank_of_a_confounded_design(self):
        rows = [[1, 1, 1, 1]] * 6 + [[1, 0, 0, 0]] * 6  # intercept, genotype, strain, series: one partition
        self.assertEqual(exact.rank(rows), 2)
        self.assertEqual(exact.rank([[1, 0, 0], [1, 1, 0], [1, 0, 1], [1, 1, 1]]), 3)

    def test_midranks_and_spearman(self):
        self.assertEqual(exact.midranks([3, 1, 3]), [F(5, 2), F(1), F(5, 2)])
        self.assertAlmostEqual(exact.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertIsNone(exact.spearman([1, 1, 1], [1, 2, 3]))


if __name__ == "__main__":
    unittest.main()
