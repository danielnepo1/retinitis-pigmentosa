"""The yeast controls and surface transfer have their own scales."""

import json
import unittest
from statistics import median
from unittest.mock import patch

from retina_english import source
ROOT = source()
from retina_campaigns import instruments as i


class TestInstruments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = i.audit()

    def test_contract_and_scope(self):
        data = self.report
        self.assertFalse(data["calibrated"])
        self.assertEqual((data["mode"], data["fidelity"]), ("REANÁLISE", "F2"))
        self.assertTrue(all((ROOT / source).is_file() for source in data["sources"]))
        self.assertEqual(data, json.loads(json.dumps(data, allow_nan=False)))
        self.assertNotEqual(data["controls"]["unit"], data["surface"]["unit"])
        self.assertTrue(set(data["dataset_hashes"]).issubset(data["sources"]))

    def test_surface_positions_and_uncertainty(self):
        surface = self.report["surface"]
        train, test = surface["train"], surface["test"]
        self.assertEqual((train["n"], len(train["positions"])), (653, 47))
        self.assertEqual((test["n"], len(test["positions"])), (102, 74))
        self.assertTrue(set(train["positions"]).isdisjoint(test["positions"]))
        self.assertAlmostEqual(surface["mae"]["M0"], 0.558060094)
        self.assertAlmostEqual(surface["mae"]["B"], 0.399834919)
        self.assertAlmostEqual(surface["mae"]["A"], 0.421315857)
        self.assertAlmostEqual(surface["gain"], -0.021480938)
        for key in ("historical_ci95", "historical_refit_ci95"):
            low, high = surface[key]
            self.assertLess(low, surface["gain"])
            self.assertGreater(high, 0)

    def test_yeast_holdouts(self):
        controls = self.report["controls"]
        tables = {fold["test"]: fold for fold in controls["folds"]}
        self.assertEqual(set(tables), {"S5.2", "S5.3", "S5.4", "S5.5"})
        for test, fold in tables.items():
            self.assertEqual(set(fold["train"]), tables.keys() - {test})
            for kind in ("WT", "VETOR"):
                expected = median(tables[t][kind]["observed"] for t in tables if t != test)
                self.assertAlmostEqual(fold[kind]["predicted"], expected)
                if test in ("S5.3", "S5.5"):
                    self.assertEqual(fold[kind]["n"], 1)
                    self.assertIsNone(fold[kind]["observed_range"])
        self.assertEqual(tables["S5.2"]["WT"]["observed_range"], [5.8, 9.9])
        self.assertEqual(tables["S5.2"]["VETOR"]["observed_range"], [1.5, 1.5])
        self.assertAlmostEqual(tables["S5.4"]["net_signal"], 9.595)
        self.assertAlmostEqual(controls["mae"]["WT"], 1.665)
        self.assertAlmostEqual(controls["mae"]["VETOR"], 0.24125)

    def test_rejects_divergent_source(self):
        for source in self.report["dataset_hashes"]:
            with self.subTest(source=source), patch.dict(i._HASHES, {source: "0" * 64}):
                with self.assertRaisesRegex(ValueError, "Diverging source"):
                    i.audit()
