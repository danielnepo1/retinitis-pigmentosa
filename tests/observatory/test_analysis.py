"""Independent arithmetic checks on exposed aggregates and synthetic designs only."""
import itertools
import json
import math
import subprocess
import sys
import unittest
from fractions import Fraction as F
from unittest.mock import patch

from retina_discovery import observatory_analysis as obs


class AggregateAnalysis(unittest.TestCase):
    def setUp(self):
        self.report = obs.report()
        self.d03 = self.report["d03"]
        self.d02 = self.report["d02"]

    def test_cli_is_deterministic_and_separates_evidence(self):
        raw = subprocess.check_output([sys.executable, "-m", "retina_discovery.observatory_analysis"],
                                      cwd=obs.ROOT)
        self.assertEqual(raw.decode(), json.dumps(self.report, allow_nan=False, sort_keys=True, indent=2) + "\n")
        self.assertEqual(self.d03["mice"], {"WT": 2, "rd10": 2})
        self.assertEqual((self.d03["level"], self.d02["level"], self.d02["status"]),
                         ("F2", "F1", "BLOCKED"))
        for section in [self.d02, self.d03, self.report["d04"]]:
            self.assertEqual(section["clinical_n"], 0)
            self.assertFalse(section["eligible"])
        self.d03["rows"].clear()
        self.assertEqual(len(obs.report()["d03"]["rows"]), 8)

    def test_source_integrity_and_coverage_fail_closed(self):
        with patch.object(type(obs.ROOT), "read_bytes", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                obs.report()
        for change in ["partial", "missing", "duplicate", "inconsistent"]:
            source = obs._sources()[obs.E4]
            rows = source["rows"]
            if change == "partial":
                rows[0]["cone"]["covered"]["WT"] -= 1
            elif change == "missing":
                rows.pop()
            elif change == "duplicate":
                rows[-1] = rows[0]
            else:
                rows[-1]["cone"]["S"] += 0.1
            with self.subTest(change=change), self.assertRaises(ValueError):
                obs._grid(source)

    def test_six_orders_independent_of_factorial_algorithm(self):
        # Read decimal literals as fractions and visit paths, without Möbius inversion.
        source = json.loads((obs.ROOT / obs.E4).read_text(), parse_float=F)
        table = {}
        for row in source["rows"]:
            cone = row["cone"]
            g, c, p = (cone["genes"][k] for k in ("Gnat2", "Cnga3", "Pde6c"))
            table[frozenset(row["added"])] = dict(
                D=row["rod_minus_cone"], S=cone["S"], GC=g-c, GP=g-p, CP=c-p)
        for allocation in self.d03["attribution"]:
            category = allocation["category"]
            for endpoint in obs.ENDPOINTS:
                total = 0
                for order in itertools.permutations(("rod", "mixed", "unassigned")):
                    prev = frozenset(order[:order.index(category)])
                    total += table[prev | {category}][endpoint] - table[prev][endpoint]
                self.assertAlmostEqual(allocation[endpoint], float(total/6), places=12)
        for subset, values in table.items():
            for key in obs.ENDPOINTS:
                rebuilt = float(table[frozenset()][key]) + sum(
                    term[key] for term in self.d03["factorial"] if set(term["added"]) <= subset)
                self.assertAlmostEqual(rebuilt, float(values[key]), places=12)

    def test_common_dilution_and_null_category_controls(self):
        base = obs._contrasts(0, -1, -0.25, 0)
        diluted = obs._contrasts(0, -2, -1.25, -1)
        self.assertAlmostEqual(diluted["D"] - base["D"], 1)
        for key in ("GC", "GP", "CP", "S"):
            self.assertEqual(diluted[key], base[key])
        fixed = {frozenset(row["added"]): base for row in self.d03["rows"]}
        terms, allocation = obs._factorial(fixed)
        for term in terms + allocation:
            self.assertTrue(all(term[k] == 0 for k in obs.ENDPOINTS))

    def test_mixed_calls_change_comparator_and_direction(self):
        self.assertEqual(len(self.d03["mixed_edges"]), 4)
        for edge in self.d03["mixed_edges"]:
            self.assertGreater(edge["CP_before"], 0)
            self.assertLess(edge["CP_after"], 0)
            self.assertGreater(edge["delta_GC"], 0)
            self.assertLess(edge["delta_GP"], 0)
            w = edge["cnga3_weight_at_zero"]
            self.assertTrue(0.056 < w < 0.089)
            self.assertAlmostEqual(w*edge["delta_GC"] + (1-w)*edge["delta_GP"], 0)
        self.assertEqual(len(self.d03["swaps"]), 6)
        for row in self.d03["swaps"]:
            # Rows compare additions in unassigned, mixed, rod order.
            self.assertGreater(row["D"], 0)
            self.assertEqual(row["S"] < 0, row["second"] == "mixed")

    def test_first_ties_by_vertex_search(self):
        # Enumerate every sign of perturbation on the fixed rod average and
        # three cone estimates. For mixed edges and swaps, use two cone sets
        # with one shared rod average. The limiting gap must reach zero.
        rows = {frozenset(r["added"]): r for r in self.d03["rows"]}

        def perturbed(key, radius, signs):
            row = rows[key]
            rod = self.d03["fixed_rod"] + signs[0]*radius
            g, c, p = [row[k] + signs[i]*radius for i, k in enumerate("GCP", start=1)]
            return dict(GC=g-c, GP=g-p, S=((g-c)+(g-p))/2, D=(3*rod-g-c-p)/3, CP=c-p)

        for name, endpoints in [("all_weights", ["GC", "GP"]), ("equal_weights", ["S"]),
                                ("ordering", ["D"]), ("comparator_sign", ["CP"])]:
            t = self.d03["tipping"][name]
            gaps = [perturbed(s, t, signs)[k] * (1 if rows[s][k] > 0 else -1)
                    for s in rows for k in endpoints for signs in itertools.product([-1, 1], repeat=4)]
            self.assertAlmostEqual(min(gaps), 0, places=12)
        for name, endpoints in [("mixed_direction", ["GC", "GP"]), ("swap_S", ["S"]), ("swap_D", ["D"])]:
            t = self.d03["tipping"][name]
            gaps = []
            for a, b in itertools.combinations(rows, 2):
                match = (a ^ b == {"mixed"}) if name == "mixed_direction" else (len(a) == len(b))
                if match:
                    for signs in itertools.product([-1, 1], repeat=7):
                        x = perturbed(a, t, signs[:4])
                        y = perturbed(b, t, signs[:1] + signs[4:])
                        for k in endpoints:
                            gaps.append((x[k]-y[k]) * (1 if rows[a][k] > rows[b][k] else -1))
            self.assertAlmostEqual(min(gaps), 0, places=12)

    def test_d02_exact_witnesses_and_weak_identification(self):
        d = self.d02
        for w in d["exact_witnesses"]:
            self.assertEqual(w["R"] + w["B"], d["h"])
            self.assertEqual(w["R"] + w["loading"]*w["B"], d["x"])
        self.assertEqual({w["R"] for w in d["exact_witnesses"]}, {-0.5, 0})
        self.assertEqual(obs._shared(0, 0.125, d["error"]), "unbounded")
        self.assertEqual(obs._shared(d["h"], d["x"], d["error"]), "incompatible")
        for key in ("null_R", "pure_bias_R"):
            lo, hi = d["controls"][key]
            self.assertTrue(lo <= 0 <= hi)
        for cap, error, offset in [(1, 0, 0), (-1, 0, 0), (0.5, -1, 0), (0.5, 0, -1)]:
            with self.assertRaises(ValueError):
                obs._residual(0, 0, error, cap, offset)

    def test_d02_ranges_by_solving_for_bias_first(self):
        # Vary both error signs, offset signs and interior loading values.
        for row in self.d02["scenarios"]:
            h, x = F(-1), F(-5, 8)
            cap = F(row["lambda_max"]).limit_denominator()
            values = []
            for i, eh, ex, d in itertools.product(range(17), [-1, 1], [-1, 1], [-1, 1]):
                true_h = h - F(eh, 16)
                true_x = x - F(ex, 16) - d*F(row["offset"])
                bias = (true_h - true_x)/(1 - cap*i/16)
                values.append(true_h - bias)
            self.assertEqual(row["R"], [float(min(values)), float(max(values))])
            self.assertEqual(row["U"], [float(min(values)-F(1, 8)), float(max(values)+F(1, 8))])

    def test_d02_zero_frontiers(self):
        d = self.d02
        self.assertEqual((d["lambda_tie"], d["lambda_tie_u"], d["offset_tie"]), (9/17, 7/15, 1/32))
        for cap, offset, upper in [(F(9, 17), 0, 0), (F(7, 15), 0, -F(1, 8)), (F(1, 2), F(1, 32), 0)]:
            def high(bound):
                return obs._residual(-1, F(-5, 8), F(1, 16), bound, offset)[1]
            self.assertEqual(high(cap), upper)
            self.assertLess(high(cap-F(1, 1000)), upper)
            self.assertGreater(high(cap+F(1, 1000)), upper)

    def test_d04_profile_spans_by_mixing_on_a_simplex(self):
        d04 = self.report["d04"]
        self.assertIsNone(d04["animal_n"])
        self.assertEqual((d04["cells"], d04["level"]), (48, "F2"))
        data = json.loads((obs.ROOT / obs.REGIONAL).read_text())
        for label, groups in [("regions", data["regions"]), ("strata", data["opsin_strata"]["groups"])]:
            columns = list(zip(*(t["means"] for t in groups.values())))
            mixed = []
            for w in itertools.product(range(9), repeat=len(groups)):
                if sum(w) == 8:
                    mixed.append([math.log2(sum(a*b for a, b in zip(w, col))/8) for col in columns])
            for key, i, j in [("GC", 0, 1), ("GP", 0, 2), ("CP", 1, 2)]:
                ratios = [z[i]-z[j] for z in mixed]
                span = d04["spans"][key]
                self.assertAlmostEqual(max(ratios)-min(ratios), span[label], places=12)
                if label == "regions" or key != "CP":
                    self.assertLess(span[label], span["minimum_abs_shift"])

    def test_d04_common_baseline_constructive_check(self):
        # Build a weight explicitly for each CP shift. A separate baseline is
        # allowed for each omission challenge, shared by all eight shifts.
        strata = obs._sources()[obs.REGIONAL]["opsin_strata"]["groups"]
        cp = self.report["d04"]["spans"]["CP"]
        for omitted in [None, *strata]:
            pairs = [t["means"][1:] for k, t in strata.items() if k != omitted]
            (c0, p0), *_, (c1, p1) = sorted(pairs, key=lambda z: z[0]/z[1])
            baseline = math.sqrt(c0*c1/(p0*p1))
            span = cp["strata"] if omitted is None else cp["omit_one"][omitted]
            self.assertGreater(span, cp["common_baseline_span_needed"])
            self.assertAlmostEqual(span, math.log2(c1*p0/(c0*p1)))
            for shift in [0, *(r["CP"] for r in self.d03["rows"])]:
                target = baseline * 2**shift
                w = (target*p0 - c0)/((c1 - c0) - target*(p1 - p0))
                self.assertTrue(0 <= w <= 1)
                ratio = (w*c1 + (1-w)*c0)/(w*p1 + (1-w)*p0)
                self.assertAlmostEqual(math.log2(ratio/baseline), shift, places=12)

    def test_d04_reported_weights_reconstruct_only_the_comparator(self):
        strata = obs._sources()[obs.REGIONAL]["opsin_strata"]["groups"]
        witness = self.report["d04"]["comparator_witness"]
        low, high = [strata[witness[k]]["means"] for k in ("low", "high")]

        def logs(w):
            self.assertTrue(0 <= w <= 1)
            return [math.log2((1-w)*a + w*b) for a, b in zip(low, high)]

        baseline = logs(witness["baseline"])
        for comparison, target in zip(witness["comparisons"], self.d03["rows"], strict=True):
            self.assertEqual(comparison["added"], target["added"])
            g, c, p = [a-b for a, b in zip(logs(comparison["weight"]), baseline)]
            self.assertAlmostEqual(c-p, target["CP"])
            self.assertNotAlmostEqual(g-c, target["GC"])
            self.assertNotAlmostEqual(g-p, target["GP"])
