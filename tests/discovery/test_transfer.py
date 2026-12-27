"""Toy panels check the frozen decision rule before opening the external test."""

import unittest

from unittest.mock import patch

from retina_discovery import read
from retina_discovery.catalog import dossier, verify_summary
from retina_discovery.transfer import (
    TRAIN, TEST, RODS, CONES, controls, evaluate, forecast, libraries, panel, simulate,
)


def toy(contrast):
    return dict(series=TEST, source_sha256="b"*64,
                ratios={k: [float(contrast) if k.startswith("D") else 0.] * 3
                        for k in libraries(TEST)})


class Transfer(unittest.TestCase):
    def setUp(self):
        self.training = dict(series=TRAIN, source_sha256="toy",
                             ratios={k: [-2. if "rd10" in k else 0.] * 3 for k in libraries(TRAIN)})
        self.frozen = dict(prediction=-2., factor=.25)
        self.enterContext(patch("retina_discovery.transfer.forecast", return_value=self.frozen))

    def test_scale_and_controls(self):
        self.assertEqual(controls(), {"equal_scaling": 0, "rod_halving": -1})
        self.assertEqual(simulate(.5, .5), 0)
        p = dict.fromkeys(RODS + CONES, 4)
        for v in [True, 0, -1, 2.3]:
            with self.assertRaises(ValueError):
                panel(p | dict(Gnat1=v))
        with self.assertRaises(ValueError):
            panel(dict.fromkeys(RODS, 4))

    def test_toy_training_rejected_by_real_forecast(self):
        with self.assertRaisesRegex(ValueError, "Unexpected training"):
            forecast(self.training)

    def test_prediction_before_targets(self):
        for y, decision in [(0, "REFUTED"), (self.frozen["prediction"], "SUPPORTED_IN_COMPARISON"),
                            (self.frozen["prediction"]/2, "INDETERMINATE")]:
            result = evaluate(self.training, toy(y), self.frozen)
            self.assertEqual(result["verdict"], decision)
            self.assertFalse(result["eligible"])

    def test_reject_data_loss_and_changes(self):
        test = toy(0)
        with self.assertRaises(ValueError):
            evaluate(self.training, test, self.frozen | dict(prediction=0))
        with self.assertRaises(ValueError):
            evaluate(self.training, test | dict(source_sha256=self.training["source_sha256"]), self.frozen)
        test["ratios"].pop("C2")
        with self.assertRaises(ValueError):
            evaluate(self.training, test, self.frozen)

    def test_replay_and_known_negative(self):
        result = dossier()["result"]
        self.assertEqual(result, read("result"))
        self.assertEqual(result["verdict"], "REFUTED")
        self.assertLess(result["gain_ci"][1], 0)
        self.assertTrue(result["gain_sign_stable"])
        self.assertAlmostEqual(result["observed"], -0.2759114361)
        self.assertEqual(result["clinical_n"], 0)
        with self.assertRaisesRegex(ValueError, "D01 score"):
            verify_summary(read("prediction"), result | dict(gain=1))
        with self.assertRaisesRegex(ValueError, "D01 freeze"):
            verify_summary(read("prediction") | dict(prediction=0), result)

    def test_reject_unknown_release(self):
        from retina_discovery.extract import extract
        with self.assertRaisesRegex(ValueError, "Unexpected GEO"):
            extract(TEST, __file__)
