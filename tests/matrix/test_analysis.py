"""Verificação independente por contrastes instrumentais com solução conhecida."""

from unittest import TestCase

from retina_matrix.scientist.analysis import analyze


def fixture(treatment=(0.6, 0.6, 0.6), **other):
    arms = {"treatment": treatment, "negative": (0.2,) * 3, **other}
    p = {
        "groups": [{"name": name, "role": name} for name in arms],
        "batches": 3,
        "n_per_group": 6,
        "technical": 2,
        "models": ["rho"],
        "primary": {"model": "rho", "time": 3, "direction": "increase", "margin": 0.1},
        "instrument": {"noise": 0.01, "lod": 0.02, "saturation": 1.0, "resolution": 0.002},
        "bootstrap": 500,
        "seed": 100,
    }
    qc = [{"batch": b, "model": "rho", "passed": True} for b in (1, 2, 3)]
    rows, allocation = [], {}
    for arm, values in arms.items():
        for batch, value in enumerate(values, 1):
            for _ in range(2):
                animal = str(len(allocation))
                allocation[animal] = arm
                for tech in (1, 2):
                    rows.append(
                        {
                            "model": "rho",
                            "animal": animal,
                            "batch": batch,
                            "technical": tech,
                            "time": 3,
                            "value": value,
                            "unit": "u.a.",
                            "status": "ok",
                        }
                    )
    return p, {"qc": qc, "readings": rows}, allocation


class AnalysisTest(TestCase):
    def test_weighting_bootstrap_and_held_out_baseline(self):
        p, run, arms = fixture()
        rows = run["readings"]
        rows[0].update(value=None, status="ausente")
        rows[2]["value"] = rows[3]["value"] = 0.8
        # Lote 1 = (0,6 + 0,8)/2 − 0,2, pesos iguais apesar da perda técnica.
        result = analyze(p, run, arms)
        self.assertEqual(result["verdict"], "CORROBORADO_IN_SILICO")
        self.assertEqual(result["n"], {"treatment": 6, "negative": 6})
        self.assertAlmostEqual(result["effect"], (0.5 + 0.4 + 0.4) / 3)
        self.assertAlmostEqual(result["sensitivity"]["batch"][1], 0.45)
        self.assertAlmostEqual(result["baseline"]["null_mae"], result["effect"])
        self.assertAlmostEqual(result["baseline"]["model_mae"], (0.1 + 0.05 + 0.05) / 3)
        self.assertLess(result["ci"][0], result["effect"])
        self.assertGreater(result["ci"][1], result["effect"])
        rows.reverse()
        self.assertEqual(result, analyze(p, run, arms))

    def test_minimum_effect_and_direction(self):
        r = analyze(*fixture((0.2,) * 3))
        self.assertEqual(r["verdict"], "REFUTADO")
        self.assertEqual(r["baseline"]["null_mae"], 0)
        p, run, arms = fixture((0.05,) * 3)
        self.assertEqual(analyze(p, run, arms)["verdict"], "REFUTADO")
        p["primary"]["direction"] = "decrease"
        signed = analyze(p, run, arms)
        self.assertEqual(signed["verdict"], "CORROBORADO_IN_SILICO")
        self.assertAlmostEqual(signed["effect"], -0.15)
        p["primary"]["margin"] = 0.15
        self.assertEqual(analyze(p, run, arms)["verdict"], "INCONCLUSIVO")

    def test_censoring_is_distinct_from_zero(self):
        p, run, arms = fixture()
        rows = run["readings"]
        for row, status in zip(rows[::2], ("zero", "abaixo_ld", "saturado", "ausente")):
            row.update(status=status, value=0 if status == "zero" else None)
        result = analyze(p, run, arms)
        self.assertEqual(result["counts"]["zero"], 1)
        self.assertEqual(result["n"]["treatment"], 6)
        self.assertAlmostEqual(result["effect"], (0.3 + 5 * 0.6) / 6 - 0.2)
        lo, hi = result["sensitivity"]["missing"]
        self.assertAlmostEqual(lo, (1 + 8 * 0.6) / 12 - 0.2)
        self.assertAlmostEqual(hi - lo, (1 + 0.02) / 12)
        rows[1].update(status="ausente", value=None)
        rows[0].update(status="ausente", value=None)
        self.assertEqual(analyze(p, run, arms)["verdict"], "BLOQUEADO_POR_DADOS")

    def test_sensitivities_can_withhold_support(self):
        p, run, arms = fixture()
        p["instrument"]["noise"] = 0.2
        self.assertEqual(analyze(p, run, arms)["verdict"], "INCONCLUSIVO")
        p, run, arms = fixture()
        for row in run["readings"][::2]:
            if arms[row["animal"]] == "treatment":
                row.update(status="ausente", value=None)
        result = analyze(p, run, arms)
        self.assertGreater(result["ci"][0], p["primary"]["margin"])
        self.assertEqual(result["verdict"], "INCONCLUSIVO")
        # Uma divergência restrita a um lote impede a conclusão.
        varying = analyze(*fixture((0.95, 0.2, 0.2)))
        self.assertEqual(varying["verdict"], "INCONCLUSIVO")
        self.assertLess(varying["baseline"]["gain"], 0)

    def test_optional_controls(self):
        self.assertEqual(analyze(*fixture(positive=(0.2,) * 3))["verdict"], "BLOQUEADO_POR_DADOS")
        blocked = analyze(*fixture(sham=(0.6,) * 3))
        self.assertEqual(blocked["verdict"], "INCONCLUSIVO")
        self.assertIn("sham", blocked["reason"])
        r = analyze(*fixture(positive=(0.04,) * 3, sham=(0.25,) * 3))
        self.assertEqual(r["verdict"], "CORROBORADO_IN_SILICO")
        self.assertLess(r["controls_ci"]["positive"][1], 0)

    def test_qc_first_and_invalid_rows(self):
        p, run, arms = fixture()
        run["qc"][2]["passed"] = False
        del run["readings"]
        self.assertEqual(analyze(p, run, None)["verdict"], "BLOQUEADO_POR_DADOS")
        p, run, arms = fixture()
        for bad in (
            {"unit": "mV"},
            {"value": True},
            {"value": float("nan")},
            {"value": 0},
            {"status": "ausente"},
            {"technical": 2},
            {"batch": 3},
        ):
            with self.subTest(change=bad), self.assertRaises(ValueError):
                rows = run["readings"].copy()
                rows[0] = rows[0] | bad
                analyze(p, run | {"readings": rows}, arms)
        run["readings"].pop()
        with self.assertRaises(ValueError):
            analyze(p, run, arms)
