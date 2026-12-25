import csv
import unittest
from pathlib import Path
from scripts.fase5 import metab, metab_dados


class DomainTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[2] / "manifests/fase5/metab_leituras.csv"
        with path.open(encoding="utf-8") as stream:
            self.readings = list(csv.DictReader(stream))

    def test_scale_and_lactate_holdout(self):
        groups = metab.reductions(self.readings)
        self.assertAlmostEqual(groups[-1]["reducao"], 82/252.5)
        expected = metab.score_lactate(groups)
        self.readings[-1]["y_media"] = self.readings[-2]["y_media"]
        changed = metab.score_lactate(metab.reductions(self.readings))
        for first, second in zip(expected, changed, strict=True):
            self.assertEqual(first["previsto"], second["previsto"])
            self.assertEqual(second["observado"], 0)
            self.assertGreaterEqual(first["erro_absoluto"], first["erro_min_px"])
            self.assertLessEqual(first["erro_absoluto"], first["erro_max_px"])

    def test_nonpositive_slope_and_conflicting_scale(self):
        for item in ({"y_media": "1435"}, {"y_topo": "1000"}):
            bad = [dict(self.readings[0], **item)] + self.readings[1:]
            with self.assertRaises(ValueError):
                metab.reductions(bad)

    def test_duplicate_or_missing_condition(self):
        for last in ([], self.readings[:1]):
            with self.assertRaises(ValueError):
                metab.reductions(self.readings[:-1] + last)

    def test_null_nad_change(self):
        results = metab.energy_predictions(2, 2, 4, 1, 2)
        gains = {row["modelo"]:row["previsto"] for row in results}
        for name in ["Proporcional", "Reta RDY–RCS", "M0", "M1", "M2", "M3", "M3 somente N"]:
            self.assertAlmostEqual(gains[name], 1)
        # M4 assumes a second perturbation even with an unchanged NAD+ input.
        self.assertGreater(gains["M4"], 1)

    def test_nad_response_has_no_target_atp(self):
        results = metab.energy_predictions(2, 3, 4, 1, 3)
        for row in results:
            self.assertNotIn("observado", row)
        gains = {row["modelo"]:row["previsto"] for row in results}
        self.assertAlmostEqual(gains["Reta RDY–RCS"], 2)
        self.assertAlmostEqual(gains["M1"], 1)
        self.assertAlmostEqual(gains["M0"], 1)
        with self.assertRaises(ValueError):
            metab.energy_predictions(0, 3, 4, 1, 3)

    def test_cone_anchor_ignores_both_test_media(self):
        with (metab_dados.MANIFESTS / "metab_xue.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        _, scored, interaction = metab.cone_contrasts(rows)
        self.assertLess(interaction[0]["maximo_px"], 0)
        for row in rows:
            if row["meio"] != "lactato" and row["painel"] == "4B":
                row["y_teste"] = row["y_controle"]
        _, changed, _ = metab.cone_contrasts(rows)
        self.assertEqual([r["previsto"] for r in scored], [r["previsto"] for r in changed])
        self.assertEqual(changed[-1]["erro"], 0)
        with self.assertRaises(ValueError):
            metab.cone_contrasts(rows[:-1])

    def test_no_pooling_by_column(self):
        with (metab.OUT / "feng_grupos.csv").open(encoding="utf-8") as stream:
            data = list(csv.DictReader(stream))
        expected = {"NAD+":8, "ATP":10, "OCR":10, "ERG":12}
        self.assertEqual(len(data),16)
        for row in data:
            self.assertEqual(int(row["n"]), expected[row["ensaio"]])
        with self.assertRaises(ValueError):
            metab.extract_feng({"A2":"Figure 4a", "B2":"ATP"})


if __name__ == "__main__":
    unittest.main()
