"""Adjust the averages of the physical graphs and invariants of the model in minutes."""

import json
import unittest
from unittest.mock import patch

import numpy as np

from retina_matrix import energy, energy_digitize
from retina_matrix.energy_model import Sensor, fit, metrics, step


class EnergyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = energy.report()

    def test_graphical_replay_no_animal_validation(self):
        saved = json.loads((energy.ROOT / "manifests/matrix/energy.json").read_bytes())
        self.assertEqual(saved, self.summary)
        self.assertEqual(saved["fidelity"], "F2")
        self.assertFalse(saved["calibrated"])
        self.assertEqual(saved["digitization"]["points"], 216)
        self.assertEqual(saved["digitization"]["center_fallback"], 6)
        self.assertEqual(saved["dryad"]["bytes"], 5633954818)
        self.assertEqual(len(saved["slopes"]), 3)
        for s in saved["slopes"]:
            self.assertLess(s["pixel_sensitivity"][0], s["reduction"])
            self.assertGreater(s["pixel_sensitivity"][1], s["reduction"])
        depleted, lactate = saved["curves"]
        self.assertAlmostEqual(depleted["mae_ns"], 0.0133825)
        self.assertAlmostEqual(lactate["mae_ns"], 0.086341)
        self.assertLess(depleted["mae_ns"], depleted["persistence_mae_ns"])
        self.assertGreater(lactate["mae_ns"], lactate["wt_mae_ns"])
        self.assertGreater(lactate["mae_ns"], lactate["aligned_wt_mae_ns"])
        sensitivity = lactate["sensitivity"]
        self.assertLess(sensitivity["band_center_mae_ns"], sensitivity["band_center_aligned_wt_mae_ns"])
        for c in (depleted, lactate):
            self.assertLess(max(c["baseline"]["time_min"]), 3.5)
            self.assertGreater(min(c["time_min"]), 3.5)
            self.assertLess(max(c["time_min"]), 23.5)
            self.assertEqual(len(c["predicted_ns"]), 48)

    def test_supplement_windows_are_distinct(self):
        supplement = self.summary["supplement"]
        control = supplement["control"]
        self.assertLess(max(control["time_min"]), 23.5)
        self.assertAlmostEqual(control["slope_ns_min"], 0.0002464)
        rec = supplement["recovery"]
        self.assertEqual(rec["animals"], 2)
        self.assertLess(max(rec["challenge_min"]), rec["return_min"])
        self.assertAlmostEqual(rec["half_recovery_min"], 2.7932057)
        self.assertEqual(len(rec["challenge_min"]), len(rec["predicted_ns"]))
        self.assertLess(rec["mae_ns"], rec["persistence_mae_ns"])

    def test_unseen_response_cannot_change_predictions(self):
        source = json.loads(energy._read(energy.TRACE))["panels"]
        before = energy._curve(source, "2Da", "5B", "test")
        for row in source["5B"]["points"]:
            if row[0] >= 210:
                row[2] += 20
        after = energy._curve(source, "2Da", "5B", "test")
        self.assertNotEqual(before["mae_ns"], after["mae_ns"])
        np.testing.assert_array_equal(before["predicted_ns"], after["predicted_ns"])

    def test_sources_are_pinned(self):
        with patch.dict(energy.HASHES, {energy.TRACE: "0" * 64}), self.assertRaises(ValueError):
            energy.report()
        with self.assertRaises(ValueError):
            energy_digitize.extract_supplement(energy.ROOT / energy.TRACE)

    def test_sensor_domain_and_balance(self):
        reader = Sensor(0.35, saturation=0.4, drift_ns_min=0.003)
        self.assertGreater(reader.read(0.2, 1.8, 1), reader.read(0.7, 1.8, 1))
        self.assertAlmostEqual(reader.read(1, 1.8, 5), 1.815)
        self.assertLess(reader.read(0.2, 1.8, 1), Sensor(0.35).read(0.2, 1.8, 1))
        for a in (0, 0.3, 1):
            for s, d in ((0, 0), (0, 0.45), (0.4, 0), (0.6, 0.3)):
                whole = step(a, 20, s, d)
                state = a
                for _ in range(400):
                    state = step(state, 0.05, s, d)["available"]
                self.assertAlmostEqual(whole["available"], state, places=12)
                self.assertAlmostEqual(whole["reserve"] + whole["available"], 1)
                self.assertAlmostEqual(state - a, whole["inflow"] - whole["outflow"])
        for x in (-1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                reader.read(x, 1.8, 1)
            with self.assertRaises(ValueError):
                step(x, 20, 0.2, 0.3)

    def test_parameters_recovered_only_in_observable_space(self):
        t = np.arange(21, dtype=float)
        expected = 0.3 * (1 - np.exp(-0.4 * np.maximum(0, t - 1.5)))
        result = fit(t, expected, rho=0.5)
        self.assertEqual(result.jacobian_rank, 3)
        self.assertFalse(result.constrained)
        self.assertAlmostEqual(result.rate_min_inv, 0.4)
        self.assertAlmostEqual(result.lag_min, 1.5)
        np.testing.assert_allclose(result.predict(t, 1.8), 1.8 + expected)
        with self.assertRaises(ValueError):
            result.predict([21], 1.8)
        with self.assertRaises(ValueError):
            fit(t, -expected)
        with self.assertRaises(ValueError):
            fit(t, expected, rho=1)

    def test_metric_is_time_weighted(self):
        result = metrics([0, 1, 4], [1, 1, 1], [1, 1, 5])
        self.assertEqual(result["mae_ns"], 1.5)
        self.assertEqual(result["bias_ns"], 1.5)
        with self.assertRaises(ValueError):
            metrics([0, 0], [1, 1], [1, 2])


if __name__ == "__main__":
    unittest.main()
