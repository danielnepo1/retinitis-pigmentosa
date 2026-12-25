"""RHO • contracts of local reanalysis."""

import json
import unittest
from pathlib import Path

from retina_lab.adapters import rho

from retina_english import source
ROOT = source()


class RhoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = rho.analyze(ROOT)
        json.dumps(result, allow_nan=False)
        cls.details = result["details"]

    def test_scott_is_not_chen(self):
        self.assertEqual(
            self.details["Chen"], dict.fromkeys(["Light", "Dark", "abundância"], "BLOQUEADO")
        )
        self.assertEqual(
            self.details["Quadrantes T e sinal, corte 0,70"], {"−−": 10, "−+": 1, "+−": 9, "++": 14}
        )
        self.assertEqual(
            self.details["Sensibilidade posterior com margens"],
            ["T4K", "M39R", "L125R", "A164V", "V345M"],
        )

    def test_position_weights_and_held_out(self):
        directed = self.details["Scott por posição"]
        self.assertEqual((directed["trocas"], directed["posições"]), (34, 33))
        self.assertAlmostEqual(directed["MAE"]["T"], 0.307480632)
        self.assertEqual(self.details["Ganho B − M3 no dirigido"], "ganho não demonstrado")
        transfer = self.details["Transferência"]
        self.assertEqual(transfer["posições"], 20)
        self.assertAlmostEqual(transfer["MAE"]["M0"], 0.268598581)
        self.assertAlmostEqual(transfer["MAE"]["M3"], 0.449453867)
        self.assertAlmostEqual(
            self.details["Mesmo teste com fundo descontado"]["MAE"]["M3"], 0.495609179
        )

    def test_reference_and_collapse(self):
        rows = list(rho._rows(ROOT, rho.MANIFEST + "colonias.csv"))
        summary = rho._colonies(rows, subtract_blank=True)
        self.assertEqual(len(summary), 23)
        self.assertNotIn("I256L", summary)
        self.assertLess(summary["N15S"], 0)
        with self.assertRaises(ValueError):
            rho._colonies(rows + [rows[0]])
        with self.assertRaises(ValueError):
            rho._colonies([r for r in rows if r["troca"] != "WT"])

    def test_constant_control(self):
        self.assertEqual(
            rho._predict([(0.0, 1.0), (0.7, 1.0), (2.0, 1.0)], 100.0), {"M0": 1.0, "T": 1.0}
        )
        with self.assertRaises(ValueError):
            rho._number("NaN")

    def test_perturbing_both_labels_at_position_164(self):
        y = {r["troca"]: float(r["resposta"]) for r in rho._rows(ROOT, rho.MANIFEST + "s2.csv")}
        ref = rho._index(r for r in rho._rows(ROOT, rho.F4 + "matriz.csv") if r["troca"] in y)
        original = rho._predict_held_out("A164E", "posição", y, ref)
        y.update(A164V=50.0, A164E=70.0)
        self.assertEqual(original, rho._predict_held_out("A164E", "posição", y, ref))
        with self.assertRaises(ValueError):
            rho._predict_held_out("A164E", "transferência", y, ref)
