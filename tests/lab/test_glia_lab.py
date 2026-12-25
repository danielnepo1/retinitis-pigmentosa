"""Contrasts and safeguards of the review of glia."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from retina_lab.adapters import glia

from retina_english import source
ROOT = source()


class GliaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = glia.analyze(ROOT)
        cls.data = cls.report["details"]

    def test_inputs_and_determinism(self):
        for path in glia.FILES:
            self.assertTrue((ROOT / path).is_file())
        self.assertEqual(glia.analyze(ROOT), json.loads(json.dumps(self.report, allow_nan=False)))

    def test_primary_rejected_with_each_control(self):
        self.assertTrue(self.data["criterio_5E"]["aumento_contrariado"])
        smart = self.data["prox1"]["SMART"]
        primary = smart["principal"]["ciclo"]
        # By file, without considering the number of cells recovered.
        self.assertAlmostEqual(primary["interacao_pp"], -100 * ((1 / 575 + 2 / 574) / 2 + 1 / 1073))
        self.assertTrue(all(x < 0 for x in primary["por_controle_d4_pp"]))
        self.assertAlmostEqual(smart["estrito"]["ciclo"]["interacao_pp"], -1.37869, places=5)
        self.assertGreater(smart["principal"]["progenitor"]["interacao_pp"], 4)
        self.assertEqual(smart["principal"]["ciclo_e_progenitor"]["interacao_pp"], 0)
        secondary = self.data["prox1"]["10x"]["principal"]
        self.assertAlmostEqual(secondary["ciclo"]["interacao_pp"], 3.32116, places=5)
        self.assertLess(secondary["progenitor"]["interacao_pp"], 0)

    def test_invalid_design(self):
        rows = glia._read(ROOT, "prox1_perfis")
        for invalid in (rows[1:], rows + rows[:1], [dict(rows[0], positivas="-1"), *rows[1:]]):
            with self.assertRaises(ValueError):
                glia._interaction(invalid, "SMART", "principal", "ciclo")

    def test_pools_and_threshold(self):
        pairs = self.data["muller"]
        self.assertEqual(len(pairs), 24)
        self.assertEqual(sum(x["elegivel"] for x in pairs.values()), 21)
        zero = pairs["PRPF31/85/painel/CLRN1"]
        self.assertEqual(zero["controle"]["cpm"], 0)
        self.assertIsNone(zero["log2_razao"])
        low = pairs["RPGR/90/publicada/CLRN1"]
        self.assertGreater(low["afetada"]["cpm"], 0)
        self.assertIsNone(low["log2_razao"])
        self.assertAlmostEqual(pairs["PRPF31/285/painel/CLRN1"]["log2_razao"], -0.32861, 5)
        self.assertTrue(all(self.data["inversao_5F_clrn1_rpgr_150_200"].values()))

    def test_duplicate_pool_rejected(self):
        rows = glia._read(ROOT, "organoides_pseudobulk")
        rows.append(next(r for r in rows if r["classe"] == "Glia_de_Muller" and r["gene"] == "CLRN1"))
        with patch.object(glia, "_read", return_value=rows), self.assertRaises(ValueError):
            glia._organoids(ROOT)

    def test_equal_projection_does_not_choose_mechanism(self):
        contrasts = self.data["ambiguidade"]["rd10"]
        self.assertAlmostEqual(contrasts["35"]["delta_escala_planilha"], 0.12232, 5)
        self.assertGreater(
            contrasts["35"]["delta_escala_planilha"], contrasts["60"]["delta_escala_planilha"]
        )
        for row in contrasts.values():
            self.assertEqual(row["residuos_ajuste"], {"preservacao": 0, "integracao": 0})
