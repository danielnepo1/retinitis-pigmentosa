"""Reprodução em escala de grupo. Nenhum teste usa estados sintéticos."""

import json
import unittest
from unittest.mock import patch

from retina_campaigns import evidence as e


class TestEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {k: e.assess(k) for k in "ABCD"}

    def test_reanalysis_is_not_calibration(self):
        for k, data in self.data.items():
            with self.subTest(k=k):
                self.assertEqual(data["fidelity"], "F2")
                self.assertEqual(data["mode"], "REANÁLISE")
                self.assertTrue(data["limitations"])
                self.assertTrue(data["dataset_hashes"])
                self.assertTrue(all((e.ROOT / path).is_file() for path in data["sources"]))
                self.assertEqual(data, json.loads(json.dumps(data, allow_nan=False)))
        with self.assertRaises(ValueError):
            e.assess("Chen")

    def test_surface_and_transfer(self):
        metrics = {r["label"]: r["value"] for r in self.data["A"]["metrics"]}
        self.assertEqual(metrics["Discordâncias em Scott"], 9)
        self.assertEqual(metrics["Mantidas com margens"], 5)
        self.assertAlmostEqual(metrics["MAE da média na transferência"], 0.268599, places=6)
        self.assertAlmostEqual(metrics["MAE de M3 na transferência"], 0.449454, places=6)
        self.assertAlmostEqual(metrics["Roushar · MAE M3"], 0.108081621)
        self.assertAlmostEqual(metrics["Roushar · MAE S"], 0.109621223)
        self.assertAlmostEqual(e._position_mae([(1, 0, 0), (1, 0, 0), (2, 1, 0)]), 0.5)
        self.assertIn("S02", " ".join(self.data["A"]["limitations"]))

    def test_unfavourable_results(self):
        feng = {m["label"]: m["value"] for m in self.data["B"]["metrics"]}
        self.assertAlmostEqual(feng["ATP RCS · Persistência"], 0.487738858)
        self.assertAlmostEqual(feng["ATP RCS · Proporcional"], 0.737722177)
        lee = {m["label"]: m["value"] for m in self.data["C"]["metrics"]}
        self.assertAlmostEqual(lee["SMART · ciclo"], -0.3543691945)
        self.assertAlmostEqual(lee["SMART · progenitor"], 4.036568682)
        self.assertLess(lee["RPGR D150 · CLRN1"] * lee["RPGR D200 · CLRN1"], 0)

    def test_scale_limits(self):
        integration = self.data["D"]
        atp, constant, p20, p50 = [m["value"] for m in integration["metrics"]]
        self.assertAlmostEqual(atp, 0.5253797742)
        self.assertAlmostEqual(constant, 0.4873583261)
        self.assertLess(p20 * p50, 0)
        self.assertEqual(sum(c["status"] == "BLOQUEADO" for c in integration["connections"]), 2)
        self.assertEqual(e.regions(), {"macula": 19.50431185, "temporal": 42.17902755})

    def test_reference_tampering(self):
        with patch.dict(e.PINNED, {e._REGIONS: "0" * 64}):
            with self.assertRaisesRegex(ValueError, "Fonte divergente"):
                e.regions()
            with self.assertRaisesRegex(ValueError, "Fonte divergente"):
                e.assess("D")

    def test_bibliography(self):
        self.assertEqual(len(e._catalog()), 26149)
        self.assertEqual(e.library("38450284"), [])  # Retratação no índice.
        self.assertTrue(e.library("43134629")[0]["preprint"])
        self.assertEqual(e.library("40133314")[0]["author"], "Lee")
        self.assertEqual(e.library("glia Müller"), e.library("glia muller"))
        self.assertTrue(e.library("retinose pigmentar"))
        self.assertTrue(e.library("rodopsina"))
        self.assertEqual(len({i["pmid"] for i in e.library()}), 30)
        with self.assertRaises(ValueError):
            e.library("a" * 121)
