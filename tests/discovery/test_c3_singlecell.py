"""Numerical and exclusion controls for the outcome-disjoint RNA label sensitivity."""

import json
import math
import unittest

import numpy as np

from retina_discovery import c3_singlecell as check


class IndependentReplay(unittest.TestCase):
    def test_receipt_and_coverage(self):
        self.assertEqual(check.digest(check.LOCK), check.LOCK_SHA)
        record = json.loads((check.DATA / "cycle3/singlecell.json").read_text())
        self.assertEqual(record["protocol_sha256"], check.LOCK_SHA)
        self.assertEqual(record["correction"], "BLOCKED")
        self.assertEqual(record["replay_max_error"], check.replay(record))
        rows = record["variants"]
        for row in rows.values():
            for group, flow in row["flow"].items():
                self.assertEqual(sum(flow[k] for k in ("rod", "cone", "mixed", "unassigned")), flow["qc"])
                self.assertLessEqual(flow["qc"], flow["total"])
                for k, genes in check.CLASSES.items():
                    score = row[k]
                    if score["status"] == "available":
                        self.assertEqual(score["covered"][group], 2)
                        g, c, p = [score["genes"][name] for name in genes]
                        self.assertAlmostEqual(score["S"], g - (c+p)/2, places=12)
                        self.assertAlmostEqual(score["delta"], (g+c+p)/3, places=12)
                    else:
                        self.assertIsNone(score["S"])
                        self.assertIsNone(row["rod_minus_cone"])
        for v in ("alternate", "agreement"):
            self.assertLess(rows[v]["cone"]["S"], 0)
        self.assertGreater(rows["alternate"]["rod_minus_cone"], 0)
        self.assertLess(rows["agreement"]["rod_minus_cone"], 0)
        for group in check.GROUPS:
            for k in check.CLASSES:
                agreement = rows["agreement"]["flow"][group][k]
                for v in ("primary", "alternate"):
                    self.assertLessEqual(agreement, rows[v]["flow"][group][k])

    def test_null_or_status_discrepancy_fails(self):
        for expected, observed in ((None, 0), (1, True), (0.0, math.nan), (0.0, 2e-12), ({"x": 1}, {})):
            with self.assertRaises(ValueError):
                check.compare(expected, observed)

    def test_weighting_zero_floor_and_denominator(self):
        # Two capture pools differ by 10x in size. Both mice get equal weight.
        pools = [[20, 80, 4, 1, 1], [200, 800, 10, 10, 10], [20, 80, 1, 1, 1], [20, 80, 1, 1, 1]]
        def score():
            return check.estimate(pools, check.CLASSES["cone"], 20)
        self.assertAlmostEqual(score()["delta"], 1/3)
        self.assertEqual(score()["S"], 1)
        pools[0][1] *= 4
        self.assertAlmostEqual(score()["delta"], -2/3)
        self.assertEqual(score()["S"], 1)
        pools[0][2] = 0
        self.assertEqual(score()["status"], "zero pooled count")
        self.assertIsNone(score()["S"])
        pools[0][0] = 19
        self.assertEqual(score()["status"], "below cell floor")
        self.assertEqual(score()["covered"], {"WT": 2, "rd10": 1})
        self.assertIsNone(score()["delta"])
        pools.pop()
        with self.assertRaises(ValueError):
            score()

    def test_qc_vote_union_and_mixed_exclusions(self):
        values = {k: np.zeros(5, dtype=int) for k in check.IDS}
        for key in ("Opn1mw", "Opn1sw"):
            values[key][:] = 1
        for key in ("Gngt2", "Pde6h"):
            values[key][:4] = 1
        values["Arr3"][1:4] = 1
        values["Nrl"][2] = values["Nr2e3"][2] = 1

        def evaluate(variant):
            return check.select(values, np.full(5, 500), np.full(5, 200), np.array([50, 50, 50, 51, 0]), variant)

        self.assertEqual(evaluate("primary")["cone"].tolist(), [False, True, False, False, False])
        self.assertEqual(evaluate("alternate")["cone"].tolist(), [True, True, False, False, False])
        self.assertTrue(evaluate("agreement")["mixed"][2])
        self.assertFalse(evaluate("strict")["qc"].any())
        baseline = evaluate("agreement")
        for gene in check.OUTCOMES:
            values[gene][:] = 100
        for k, arr in evaluate("agreement").items():
            np.testing.assert_array_equal(arr, baseline[k])
