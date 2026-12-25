"""Somente verificações sintéticas de progressão. Nenhum arquivo de participante."""

import json
import unittest
from unittest.mock import patch

import numpy as np

from retina_matrix import progression as p


class ProgressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = p.report()

    def test_access_gate_no_real_input(self):
        r = self.report
        self.assertEqual(r["status"], "BLOQUEADO POR ACESSO")
        self.assertEqual(
            (r["clinical_n"], r["synthetic"], r["eligible"], r["fidelity"]), (0, True, False, "F1")
        )
        self.assertEqual(r, json.loads((p.ROOT / "manifests/matrix/progression.json").read_bytes()))
        text = json.dumps(r, allow_nan=False)
        for forbidden in ("participant_id", "sintetico-", "visit_id", "eye_id", "readings_raw"):
            self.assertNotIn(forbidden, text)
        with self.assertRaises(TypeError):
            p.report([])
        sample = p._fixtures()[10]
        with self.assertRaises(PermissionError):
            p._selection([sample | {"kind": "clinical"}])
        with self.assertRaises(PermissionError):
            p._selection([sample | {"code": "unlabeled"}])
        with patch.dict(p._FILES, {next(iter(p._FILES)): "0" * 64}), self.assertRaises(ValueError):
            p.report()

    def test_flow_and_robustness(self):
        self.assertEqual(self.report["bootstrap"], dict(draws=2000, seed=4702))
        for kind, n in [("primary", 74), ("sensitivity", 61)]:
            r = self.report[kind]
            self.assertEqual(r["n"], n)
            self.assertEqual(r["flow"]["total"], n + sum(r["exclusions"].values()))
            self.assertEqual(len(r["folds"]), 5)
            self.assertEqual(sum(r["folds"]), n)
            self.assertGreaterEqual(min(r["folds"]), 10)
            self.assertEqual(r["transition_loci"], [6, 6])
            self.assertEqual((r["censored"], r["readings"]), (3, 4860))
            self.assertEqual(sum(r["months"].values()), n)
            self.assertEqual(sum(s["n"] for s in r["subgroups"][:4]), n)
            self.assertEqual(sum(s["n"] for s in r["subgroups"][4:6]), n)
            self.assertEqual(sum(s["n"] for s in r["subgroups"][6:]), n)
            self.assertGreater(sum(m["negative"] for m in r["models"]), 0)
            self.assertFalse(any(m["negative"] for m in r["floor_zero"]["models"]))
            for result in (r, r["floor_zero"]):
                losses = {m["name"]: m["mae"] for m in result["models"]}
                for test in result["contrasts"]:
                    self.assertTrue(test["conditional"])
                    self.assertAlmostEqual(
                        test["delta_mae"], losses["A"] - losses[test["name"][-1]], places=7
                    )
                    self.assertLessEqual(test["ci95"][0], test["ci95"][1])

    def test_central_repeat_quality_and_censoring(self):
        b = p._fixtures()[10]["baseline"]
        samples = b["repeats"]
        for i, s in enumerate(samples):
            s["readings"][:2] = [("C", i), ("C", i + 2)]
        samples[0]["reliability"] = 30
        samples[1]["reliability"] = 30.1
        valid, points = p._perimetry(b, False)
        self.assertEqual(len(valid["repeats"]), 2)
        self.assertEqual(points["C"], 2)
        with self.assertRaises(ValueError):
            p._perimetry(b, True)
        samples[1]["reliability"] = 10
        samples[0]["false_positive"] = 15
        with self.assertRaises(ValueError):
            p._perimetry(b, True)
        samples[0]["false_positive"] = 14.9
        self.assertEqual(len(p._perimetry(b, True)[0]["repeats"]), 3)
        with self.assertRaises(ValueError):
            p._points(samples[0]["readings"][1:])
        samples[0]["readings"][0] = ("C", None)
        with self.assertRaises(ValueError):
            p._perimetry(b, False)

    def test_original_eye_transition_eligibility_and_window(self):
        row = p._fixtures()[10]
        for change in [
            dict(age=7),
            dict(bcva=53),
            dict(meridians=[11] * 7 + [9]),
            dict(ush2a=False),
            dict(rod_cone=False),
        ]:
            self.assertFalse(p._eligible(row | change))
        self.assertTrue(p._eligible(row | dict(age=8, bcva=54, meridians=[10] * 8)))
        self.assertEqual(p._selection([row | dict(eyes=[])])[0], [])
        trial = row["visits"][0]

        def follow(*visits):
            return p._followup(list(visits), row["code"], "L")

        early = trial | dict(month=42, visit_id="B", ez=6.0)
        late = trial | dict(month=54, visit_id="A", ez=0.0)
        self.assertEqual(follow(early, late), late)
        self.assertEqual(follow(late, early | dict(month=47))["ez"], 6.0)
        self.assertIsNone(follow(early | dict(month=41)))
        self.assertIsNone(follow(late | dict(month=55)))
        for invalid in (
            dict(ez_unit="um"),
            dict(ez=-1),
            dict(repeats=[]),
            dict(eye_id="R"),
            dict(nominal="60m"),
        ):
            with self.assertRaises(ValueError):
                follow(trial | invalid)
        with self.assertRaises(ValueError):
            follow(early, early)

    def test_insufficient_or_singular_no_bootstrap(self):
        rows = p._fixtures()
        with patch.object(p, "_contrasts", side_effect=AssertionError("pontuação indevida")):
            self.assertEqual(p._evaluate(rows[:59])["state"], "blocked")
            for row in rows:
                row["baseline"]["ez"] = 1.0
            self.assertEqual(p._evaluate(rows)["reason"], "Matriz singular")
        with self.assertRaises(ValueError):
            p._selection([rows[0], rows[0]])
        with self.assertRaises(ValueError):
            p._ols(np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]]), np.ones(3), np.ones((1, 2)))

    def test_test_labels_cannot_affect_own_fold(self):
        clean = p._fixtures()
        cohort, _ = p._selection(clean)
        before, folds, bins = p._predict(cohort)
        held = {r[0] for r, group in zip(cohort, folds, strict=True) if group == 0}
        for row in clean:
            if row["code"] in held:
                row["visits"][0]["ez"] += 123
        after, new_folds, new_bins = p._predict(p._selection(clean)[0])
        np.testing.assert_equal(folds, new_folds)
        np.testing.assert_equal(bins, new_bins)
        for model in before:
            np.testing.assert_array_equal(before[model][folds == 0], after[model][folds == 0])
        self.assertFalse(np.allclose(before["A"][folds != 0], after["A"][folds != 0]))

    def test_counterexample_transition_is_useless(self):
        rows = p._fixtures()
        for row in rows:
            for visit in row["visits"]:
                visit["ez"] = row["baseline"]["ez"]
        cohort, _ = p._selection(rows)
        models, _, _ = p._predict(cohort)
        truth = np.array([r[2] for r in cohort])
        np.testing.assert_array_equal(models["P"], truth)
        np.testing.assert_allclose(models["A"], truth, atol=1e-12)
        self.assertAlmostEqual(p._contrasts(truth, models)[0]["delta_mae"], 0.0)
