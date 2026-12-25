"""Tests of scientific boundaries, in addition to the identity of artifacts."""

import json
import unittest
from unittest.mock import patch

import numpy as np

from retina_origins import DATA, design, empirical
from retina_origins.__main__ import run, verify
from retina_origins.registry import registry, panel, table


class Records(unittest.TestCase):
    def test_scope(self):
        data = registry()
        self.assertEqual(len(data["questions"]), 16)
        self.assertEqual(len(data["relations"]), 16)
        self.assertEqual(len(panel(data)["campaigns"]), 5)
        for item in panel(data)["campaigns"]:
            self.assertEqual(len(set(item["hipoteses"])), 3)
            self.assertIn("INDETERMINATE", item["resultado"])
            self.assertIn("F2", item["nivel"])

    def test_graph_keeps_rivals_uncertainty_and_feedback(self):
        edges = registry()["relations"].values()
        self.assertEqual({r["sinal"] for r in edges if (r["de"], r["para"]) == ("G", "B")},
                         {"+", "−"})
        self.assertIn("?", {r["sinal"] for r in edges})
        self.assertTrue({("B", "X"), ("X", "E"), ("E", "B")} <=
                        {(r["de"], r["para"]) for r in edges if r["atraso"] == "1"})

    def test_missing_edge_despite_all_compartments(self):
        def omit(file, prefix, fields):
            data = table(file, prefix, fields)
            if prefix == "E":
                del data["E01"]
            return data

        with patch("retina_origins.registry.table", side_effect=omit):
            with self.assertRaisesRegex(ValueError, "Incomplete relationships"):
                registry()

    def test_tamper_blocks_before_analysis(self):
        with patch("retina_origins.__main__.hashes", return_value={}):
            with self.assertRaisesRegex(ValueError, "Input"):
                run()

    def test_no_unknown_references(self):
        with patch("retina_origins.registry.read_rows", return_value=[]):
            with self.assertRaisesRegex(ValueError, "Unknown reference"):
                registry()

    def test_replay_and_no_promotion(self):
        self.assertEqual(verify()["status"], "PASS")
        d = json.loads((DATA / "results.json").read_bytes())
        self.assertEqual(d["clinical_n"], 0)
        self.assertEqual(d["F3"], "BLOCKED")
        self.assertEqual(d["F4"], "BLOCKED")
        self.assertEqual(d["F1"]["bench"]["audit"]["clinical_n"], 0)


class Measurements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = empirical.analyze()

    def test_blocked_targets_do_not_influence_fit(self):
        groups = np.array([1, 2, 3, 3, 4])
        x = np.array([[0., 1.], [3., 1.], [100., 5.], [0., 2.], [1., 2.]])
        y = np.arange(len(groups), dtype=float)
        original = empirical.holdout(x, y, groups)
        y[groups == 3] += 10000
        changed = empirical.holdout(x, y, groups)
        np.testing.assert_array_equal(changed[groups == 3], original[groups == 3])
        self.assertFalse(np.allclose(original, changed))

    def test_constant_control_and_constant_feature(self):
        x = np.ones((6, 2))
        y = np.full(6, 0.8)
        np.testing.assert_allclose(empirical.holdout(x, y, np.arange(6)), y)

    def test_response_is_not_a_predictor(self):
        rows = [dict(posicao=str(i), T=i, escuro_UA=2, resposta=i/10) for i in range(5)]
        result = empirical.compare(rows, "posicao")
        self.assertEqual(result, empirical.compare(
            [r | dict(luz_UA=9e5, diferenca_UA=-1e5) for r in rows], "posicao"))

    def test_transfer_stays_negative_and_chen_blocked(self):
        r = self.results["P1"]
        self.assertGreater(r["archived_transfer"]["M3"], r["archived_transfer"]["M0"])
        self.assertEqual(r["chen"]["Light"], "BLOQUEADO")
        self.assertFalse(r["incremental_gain_supported"])
        self.assertEqual(r["position"]["positions"], 33)
        self.assertAlmostEqual(r["position"]["gain"], .007192239, places=8)

    def test_stock_not_turnover(self):
        r = self.results["P2"]
        self.assertLess(r["stock_rank"], r["parameters"])
        self.assertAlmostEqual(r["ratio"], .52999213)
        self.assertLess(r["leave_one"][1], 1)

    def test_denominators_and_uncertainty(self):
        r = self.results["P3"]
        self.assertEqual(r["cone_uV"]["8"]["n"], [6, 8])
        self.assertEqual(r["onl_um"]["8"]["n"], [5, 7])
        self.assertAlmostEqual(r["cone_uV"]["6"]["delta"], 60.36709625)
        self.assertLess(r["cone_uV"]["8"]["review_bonferroni"][0], 0)
        self.assertNotIn("welch95", r["onl_um"]["6"])

    def test_lactate_does_not_mirror_3pg(self):
        r = self.results["P4"]
        self.assertFalse(r["common_direction"])
        self.assertEqual([x["predicted_signs"] for x in r["contrasts"]],
                         [True, True, True, False, False, False])
        self.assertFalse(any(x["stable"] for x in r["contrasts"]))

    def test_marginals_not_cell_fates(self):
        rows = self.results["P5"]["models"]
        self.assertLess(rows["rd1"]["cGMP"]["gap"], 0)
        self.assertAlmostEqual(rows["rd10"]["cGMP"]["adverse"], 2.98)
        self.assertLess(rows["Cngb1"]["cGMP"]["adverse_minus_rounding"], 0)
        self.assertLess(rows["cpfl1"]["calpaina"]["adverse_minus_rounding"], 0)
        with self.assertRaisesRegex(ValueError, "Repeated model"):
            empirical.p5(empirical.read_rows(empirical.ROOT / "manifests/origins/picos.csv") * 2)


class Synthetic(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((DATA / "design.json").read_bytes())

    def test_equivalent_architectures_and_selective_input(self):
        a = design.trajectory(self.spec, "G1", .5, 0)
        b = design.trajectory(self.spec, "G1", 0, .5)
        self.assertEqual(a, b)
        self.assertEqual(design.identify(self.spec, False)["status"], "INDETERMINADO")
        self.assertEqual(design.identify(self.spec, True)["rank"], 2)
        self.assertEqual(design.identify(self.spec | {"clamp": []}, True)["rank"], 1)

    def test_separate_states_and_clock(self):
        seq = design.trajectory(self.spec, "G1", 0, .5)
        self.assertEqual({s["state"] for s in seq},
                         {"healthy", "compensado", "disfuncional", "degenerativo"})
        self.assertLess(seq[2]["function"], 1)
        self.assertEqual(seq[2]["structure"], 1)
        self.assertLess(seq[3]["structure"], 1)
        self.assertEqual(seq[3]["cells"], 1)
        self.assertLess(seq[4]["cells"], 1)
        self.assertTrue(all(s["cells"] == 1 for s in design.trajectory(self.spec, "WT", .5, 0)))

    def test_derivatives_and_domain(self):
        a = design.trajectory(self.spec, "G2", .1, .5, True)
        b = design.trajectory(self.spec, "G2", .1, .51, True)
        for x, y in zip(a, b):
            self.assertAlmostEqual((x["function"] - y["function"]) / .01, x["sensitivity"][1])
        for invalid in [-1, .9, float("nan")]:
            with self.assertRaises(ValueError):
                design.trajectory(self.spec, "G1", .5, invalid)

    def test_blind_boundary(self):
        self.assertEqual(design.marker_contrasts({}, {"blinded": True}), [])
        self.assertEqual(design.marker_contrasts({"qc_passed": False}, {"blinded": False}), [])
