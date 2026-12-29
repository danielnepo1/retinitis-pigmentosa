"""Independent integer and analytical checks of the D02-F1-C3 grid."""

import itertools
import math
import unittest

from retina_discovery import c3_bench, read


class IdentifiabilityBench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_record = c3_bench.run()

    def test_replay_never_promotes_or_sets_margin(self):
        record = self.run_record
        self.assertEqual(record, read("cycle3/bench"))
        self.assertEqual((record["level"], record["clinical_n"], record["eligible"]),
                         ("F1", 0, False))
        for key, bounds in [("envelope", [-0.75, -0.25]),
                            ("wider_envelope", [-1.125, 0.125])]:
            rule = record[key]
            self.assertEqual(rule["state"], "BLOCKED")
            self.assertIsNone(rule["margin"])
            self.assertFalse(rule["controls_passed"])
            self.assertEqual(rule["bounds"], bounds)

    def test_rank_and_nonidentifiability_witnesses(self):
        designs = self.run_record["designs"]
        self.assertEqual([d["rank"] for d in designs], [1, 2, 2, 3, 4])
        self.assertEqual([set(d["identified"]) for d in designs],
                         [set(), {"C"}, {"C"}, {"C", "B", "R"}, {"C", "U", "M", "B", "R"}])
        self.assertEqual([d["collisions"] for d in designs],
                         [[list("ABCDE")], [list("BCD")], [list("BCD")], [list("BD")], []])
        # Beyond the finite templates, each row below is a direction of ambiguity.
        for n, shift in [(1, (1, -1, 0, 0)), (3, (0, 1, 0, -1)), (4, (0, 1, -1, 0))]:
            products = [sum(x * y for x, y in zip(self.run_record["channels"][key], shift))
                        for key in designs[-1]["channels"]]
            self.assertEqual(products[:n], [0] * n)
            self.assertNotEqual(products[n], 0)

    def test_independent_scaled_grid(self):
        # Columns Y,K,X,Z,W derived directly from the protocol, in eighths.
        readings = [(-8, -8, 0, 0, 0), (-8, 0, -8, 0, 0), (-8, 0, -8, -8, 0),
                    (-8, 0, -8, 0, -8), (-8, -4, -4, -1, -1)]
        for size, design in enumerate(self.run_record["designs"], 1):
            self.assertEqual(design["channels"], list("YKXZW"[:size]))
            scaled = [tuple(round(8 * x) for x in design["expected"][key])
                      for key in "ABCDE"]
            self.assertEqual(scaled, [v[:size] for v in readings])
            for (e, a), grid in zip([(0, 0), (1, 1), (2, 2), (4, 4), (4, 2)],
                                    design["stress"], strict=True):
                self.assertEqual((8 * grid["error_radius"], 8 * grid["assumed_radius"]), (e, a))
                # Count the number of closed boxes containing each integer observation.
                total = empty = ambiguous = wrong = 0
                for truth in scaled:
                    for pos in itertools.product(*(sorted({x - e, x, x + e}) for x in truth)):
                        distances = [max(map(lambda x, y: abs(x - y), pos, v)) for v in scaled]
                        total += 1
                        included = sum(d <= a for d in distances)
                        empty += included == 0
                        ambiguous += included > 1
                        wrong += included == 1 and distances[scaled.index(truth)] > a
                covered = total if e <= a else 5
                self.assertEqual((grid["total"], grid["empty"], grid["ambiguous"],
                                  grid["wrong"], grid["correct"], grid["covered"]),
                                 (total, empty, ambiguous, wrong, total - empty - ambiguous - wrong,
                                  covered))
                # Underreported radius: out of 27 sign triples, 6 yield ±2e and 2 yield ±3e.
                residual = None if size < 4 else total if e <= a else total * 19 // 27
                self.assertEqual(grid["residual_covered"], residual)

    def test_precision_floor_and_minimum_integers(self):
        for case in self.run_record["precision"]:
            h, f, n = case["half_width_sd"], case["bias_fraction"], case["per_arm"]
            if f >= 1:
                self.assertIsNone(n)
            else:
                self.assertLessEqual(1.96 * math.sqrt(2 / n) + h * f, h)
                self.assertGreater(1.96 * math.sqrt(2 / (n - 1)) + h * f, h)
        for pair in [(True, 0), (0, 0), (-1, 0), (1, -1), (1, float("inf")), (float("nan"), 0)]:
            self.assertRaises(ValueError, c3_bench.required_per_arm, *pair)
