"""Calibração de RHO e separação das informações por posição da proteína."""

from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import numpy as np

from retina_matrix import rho


class RhoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = rho.run()

    def test_real_replay(self):
        saved = json.loads((rho.ROOT / "manifests/matrix/rho.json").read_bytes())
        self.assertEqual(self.data, saved)
        self.assertEqual(self.data["audit"]["rows"], 4350)
        self.assertLess(self.data["audit"]["largest_difference"], 1e-7)
        self.assertFalse(self.data["calibrated_sensor"])
        self.assertFalse(self.data["eligible"])
        self.assertEqual(self.data["fidelity"], "F2")
        self.assertEqual(self.data["decision"], "Ganho não demonstrado")
        self.assertEqual(
            self.data["bootstrap"],
            dict(fixed_draws=10000, fixed_seed=4701, refits=2000, refit_seed=5105),
        )

    def test_scoring_and_shift(self):
        m, s, t, r, temp = self.data["panels"][::2]
        self.assertEqual([m["n"], m["positions"], s["folds"]], [653, 47, 3])
        self.assertEqual([t["n"], t["positions"], r["n"], temp["n"]], [102, 74, 114, 653])
        self.assertEqual([t["name"], t["setup"]], ["Transporte", "dois_basais"])
        self.assertAlmostEqual(t["gain"], -0.021480938)
        self.assertLess(t["ci95"][0], 0)
        self.assertGreater(t["ci95"][1], 0)
        np.testing.assert_allclose(t["refit"], [-0.070669995, -0.023643059, 0.004812527], atol=1e-8)
        shift = self.data["shift"]
        self.assertEqual(
            [shift["train_negative"], shift["test_negative"], shift["outside_A"]], [549, 4, 2]
        )
        self.assertEqual(sum(b["n"] for b in self.data["basal"]), 102)

    def test_plot_and_equal_position_weight(self):
        points = self.data["transfer_points"]
        self.assertEqual(len(set(r["position"] for r in points)), 74)
        self.assertEqual(sum(r["n"] for r in points), 102)
        for model in self.data["panels"][4]["models"]:
            residues = [r["observed"] - r[model["name"]] for r in points]
            self.assertAlmostEqual(np.mean(residues), model["bias"], places=8)
        np.testing.assert_allclose(rho._position([1, 3, 2, 7], [1, 1, 1, 2]), [2, 7])

    def test_transfer_seal_does_not_see_holdout(self):
        # Alterar somente as respostas externas de Roushar em cópia na memória.
        local = deepcopy(rho._load())
        local[6][local[-1]] += 10
        # A auditoria histórica rejeitaria o teste perturbado. Conferir aqui só o canal da previsão.
        with (
            patch.object(rho, "_load", return_value=local),
            patch.object(rho, "_audit", return_value={}),
        ):
            changed = rho.run()
        self.assertEqual(changed["seal"], self.data["seal"])
        self.assertEqual(changed["transfer_coefficients"], self.data["transfer_coefficients"])
        self.assertEqual(changed["panels"][:4], self.data["panels"][:4])
        for before, after in zip(self.data["transfer_points"], changed["transfer_points"], strict=True):
            for model in rho.MODELS:
                self.assertEqual(before[model], after[model])
        self.assertNotEqual(changed["panels"][4]["models"], self.data["panels"][4]["models"])
        self.assertTrue(all(r["coverage"] == 0 for r in changed["intervals"]))

    def test_holdout_by_position_and_segment(self):
        _, p, g, x, ok, mc, *_ = rho._load()
        take = ok & np.isfinite(mc)
        for group in [p[take], g[take]]:
            affected = group == group[0]
            original = rho._grouped(x[take], mc[take], group)
            other = rho._grouped(x[take], mc[take] + 7 * affected, group)
            for name in rho.MODELS:
                np.testing.assert_array_equal(other[name][affected], original[name][affected])

    def test_calibration_labels_never_change_internal_fit(self):
        _, p, _, x, ok, mc, _, _, ext = rho._load()
        train = ok & np.isfinite(mc)
        first = rho._calibrate(x[train], mc[train], p[train], x[ok & ext])
        self.assertEqual(first["rank"], 18)
        self.assertEqual(len(first["positions"]), 19)
        perturbed = mc.copy()
        perturbed[np.isin(p, first["positions"])] += 15
        other = rho._calibrate(x[train], perturbed[train], p[train], x[ok & ext])
        for k in rho.MODELS:
            a, b = first["models"][k], other["models"][k]
            np.testing.assert_equal(a["center"], b["center"])
            self.assertGreater(b["halfwidth"], a["halfwidth"])
        self.assertEqual([i["covered"] for i in self.data["intervals"]], [59, 71, 72])

    def test_reject_overlap_nonfinite_and_stale(self):
        keys, p, _, x, ok, mc, _, _, ext = rho._load()
        train = ok & np.isfinite(mc)
        test = ok & ext

        def submit(values, positions):
            return rho._transfer(x[train], mc[train], p[train], values, positions, keys[test])

        duplicate = p[test].copy()
        duplicate[0] = p[train][0]
        invalid = x[test].copy()
        invalid[1, 1] = np.inf
        with self.assertRaises(ValueError):
            submit(x[test], duplicate)
        with self.assertRaises(ValueError):
            submit(invalid, p[test])
        with patch.dict(rho.SOURCES, {rho.PAIRS: "0" * 64}), self.assertRaises(ValueError):
            rho._load()
