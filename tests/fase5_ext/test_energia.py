"""Testes offline da extensão de energia. Não exigem as planilhas externas."""
import csv
from pathlib import Path
import tempfile
import unittest

import numpy as np

from scripts.fase5_ext import energia as e


def sheet():
    table = {"A5": "E18.5 Dataset", "K5": "P4 Dataset"}
    for key, columns, n_wt in (("A", "BCDEFGH", 3), ("K", "LMNOPQRSTUVW", 6)):
        for i, c in enumerate(columns):
            table[c+"6"] = "sample_"+c
            table[c+"7"] = "WT" if i < n_wt else "KO"
        analytes = list(e.ANALYTES)
        if key == "A":
            analytes.remove("Glucose")
            analytes.reverse()
        for row, a in enumerate(analytes, 8):
            table[key+str(row)] = "NAD" if a == "NAD+" else a
            for c in columns:
                table[c+str(row)] = row
    return table


class TestEnergy(unittest.TestCase):
    def test_match_by_key_preserve_stages(self):
        blocks = e.blocks(sheet())
        self.assertEqual(len(blocks["E18.5"]["KO"]["ATP"]), 4)
        self.assertNotIn("Glucose", blocks["E18.5"]["WT"])
        np.testing.assert_array_equal(blocks["P4"]["KO"]["NAD+"], np.full(6, 8))
        np.testing.assert_array_equal(blocks["E18.5"]["WT"]["NAD+"], np.full(3, 12))

    def test_no_imputation_or_pseudoreplication(self):
        for cell, bad in (("B6", "sample_L"), ("L8", "N/A"), ("C8", 0),
                          ("S12", -1), ("M9", np.nan), ("K35", "NAD"), ("B7", "KO")):
            with self.subTest(cell=cell), self.assertRaises(ValueError):
                e.blocks({**sheet(), cell: bad})

    def test_reuse_animal_in_all_analytes(self):
        x = np.array([1., 2., 9.])
        res = e.paired_means({"A": x, "B": 2*x}, np.random.default_rng(1))
        self.assertEqual(len(res["A"]), 10_001)
        self.assertEqual(res["A"][0], x.mean())
        np.testing.assert_array_equal(res["A"] * 2, res["B"])

    def test_missing_cache_offline_and_changed_hash(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                e.sources(Path(d), False)
            (Path(d) / "71185-fig5-data2.xlsx").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "divergente"):
                e.sources(Path(d), True)

    def test_blind_to_test_atp(self):
        def predict(atp):
            predictions = []
            r = {"ATP": np.array([atp]), "NAD+": np.array([1.4])}
            e.evaluate("blind", r, .5, [], predictions)
            return [(row["previsto"], row["erro_abs"]) for row in predictions]

        left, right = predict(.25), predict(5)
        self.assertEqual([a for a, _ in left], [1., 1.4, 1.2])
        self.assertEqual([a for a, _ in left], [a for a, _ in right])
        self.assertNotEqual(left, right)

    def test_unit_perturbation_and_state(self):
        for m, x in e.scenarios(1., 1., 1., 1.).items():
            np.testing.assert_allclose(x, np.ones(3), atol=1e-12, rtol=0, err_msg=m)
        r = e.rules(.5, 2., .5, 1.5)
        self.assertEqual((r["Conjunta"], r["Alternativas"], r["Estado"]), (.5, 1., 2.))

    def test_four_conditions_exclude_shared_control(self):
        def rows(file):
            with (e.OUT / file).open(encoding="utf-8") as f:
                return list(csv.DictReader(f))
        group = rows("marcadores.csv")
        self.assertEqual([r["grupo"] for r in group], list(e.GROUPS))
        self.assertEqual(group[0]["erro_abs_atp"], "")
        for row in rows("arr3_mae.csv"):
            actual = sum(float(g["erro_abs_"+row["regra"]]) for g in group[1:]) / 4
            self.assertAlmostEqual(float(row["mae"]), actual, places=8)
        self.assertEqual({r["modelo"] for r in rows("rmn_mae.csv")}, set(e.COMMON))

    def test_decision_boundary_and_scale(self):
        with (e.OUT / "previsoes.csv").open(encoding="utf-8") as f:
            rows = {(r["contraste"], r["modelo"]): r for r in csv.DictReader(f)}
        raw = rows["P4", "Proporcional a NAD+"]
        audit = rows["P4 relativo", "Proporcional a NAD+"]
        self.assertLess(float(raw["ganho_q025_animais"]), 0)
        self.assertGreater(float(raw["ganho_q975_animais"]), 0)
        self.assertLess(float(audit["ganho"]) * float(raw["ganho"]), 0)
        self.assertEqual(audit["ganho_q025_animais"], "")


if __name__ == "__main__":
    unittest.main()
