"""Dados estritamente sintéticos para testar o contrato de futuras séries por animal."""

import csv
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

from retina_matrix import energy, energy_series


def rows(ncal=9):
    result = []
    for role, n in (("train", 3), ("interval", ncal), ("test", 2), ("transfer", 2)):
        mutant = role == "transfer"
        for i in range(n):
            for minute in range(-3, 20):
                delta = (0.2 + 0.0001 * i + 0.02 * mutant) * (
                    1 - math.exp(-0.25 * max(0, minute - 1.25))
                )
                lifetime = 1.8 + 0.001 * i + 0.001 * minute + delta
                result.append(
                    dict(
                        kind="synthetic",
                        study="fixture",
                        protocol="test",
                        control_sha256="a" * 64,
                        sensor="ATeam1.03",
                        region="mouse_rods",
                        genotype="P23H/+" if mutant else "WT",
                        strain="group2" if mutant else "group1",
                        age_weeks=8 if mutant else 10,
                        condition="depletion",
                        group=role,
                        batch=f"batch-{role}",
                        animal=f"mouse-{role}-{i}",
                        session="session-one",
                        slice="A",
                        minute=minute,
                        lifetime_ns=lifetime,
                        noise_ns=0.003,
                        drift_ns_min=0.001,
                    )
                )
    return result


def run(records):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "example.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=energy_series.COLUMNS)
            writer.writeheader()
            writer.writerows(records)
        return energy.evaluate_csv(path)


class InternalContractTests(unittest.TestCase):
    def test_disjoint_and_grouped(self):
        result = run(rows())
        self.assertEqual(result["origin"], "synthetic")
        self.assertEqual(result["fidelity"], "F1")
        self.assertFalse(result["calibrated"])
        self.assertNotIn("mouse-test-0", json.dumps(result, allow_nan=False))
        data = result["conditions"]["depletion"]
        self.assertEqual(data["age_weeks"]["transfer"], [8, 8])
        self.assertEqual(data["interval_animals"], 9)
        self.assertEqual(data["train_animals"], 3)
        self.assertIsNone(data["training_spread"]["within_animal_session_rms_ns"])
        self.assertAlmostEqual(data["fit"]["rate_min_inv"], 0.25)
        self.assertAlmostEqual(data["fit"]["lag_min"], 1.25)
        test = data["evaluations"]["test"]
        self.assertEqual(test["intervals"]["whole_animal_coverage"], 1.0)
        self.assertGreater(test["gain_over"]["persistence"]["ci95_ns"][0], 0)
        self.assertIsNone(data["evaluations"]["transfer"]["intervals"])

    def test_future_change_only_changes_evaluation(self):
        series = rows(ncal=8)
        reference = run(series)["conditions"]["depletion"]
        self.assertIsNone(reference["evaluations"]["test"]["intervals"])
        for row in series:
            if row["group"] == "test" and row["minute"] >= 0:
                row["lifetime_ns"] += 0.3
        comparison = run(series)["conditions"]["depletion"]
        for field in ("fit", "rho_train", "training_spread"):
            self.assertEqual(reference[field], comparison[field])
        self.assertNotEqual(reference["evaluations"]["test"], comparison["evaluations"]["test"])
        self.assertEqual(reference["evaluations"]["transfer"], comparison["evaluations"]["transfer"])

    def test_repeated_sessions_do_not_multiply_animals(self):
        series = rows(ncal=0)
        original = run(series)["conditions"]["depletion"]
        extra = [dict(r, session="session-two") for r in series if r["animal"] == "mouse-train-0"]
        repeated = run(series + extra)["conditions"]["depletion"]
        self.assertEqual(repeated["training_spread"]["animals_with_repeats"], 1)
        self.assertEqual(repeated["training_spread"]["within_animal_session_rms_ns"], 0)
        self.assertEqual(repeated["train_animals"], 3)
        self.assertAlmostEqual(original["fit"]["amplitude_ns"], repeated["fit"]["amplitude_ns"])
        keys = [("a", 1, 1, 1), ("a", 1, 2, 1), ("a", 2, 1, 1), ("b", 1, 1, 1)]
        np.testing.assert_allclose(energy_series._weights(keys), [0.25, 0.25, 0.5, 1])

    def test_invalid_series_rejected(self):
        for key, value in (
            ("batch", "batch-train"),
            ("animal", "mouse-train-0"),
            ("minute", 21),
            ("age_weeks", -1),
            ("kind", "retrospective"),
            ("lifetime_ns", float("nan")),
            ("control_sha256", "missing"),
            ("noise_ns", 0),
            ("sensor", "other"),
            ("group", "test"),
        ):
            series = rows(ncal=0)
            series[-1][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                run(series)
        series = rows(ncal=0)
        for bad in ([], series[:-1], series + series[:1], [s for s in series if s["group"] != "test"]):
            with self.assertRaises(ValueError):
                run(bad)


if __name__ == "__main__":
    unittest.main()
