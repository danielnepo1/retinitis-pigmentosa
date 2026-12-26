import json
import unittest
from dataclasses import FrozenInstanceError
from unittest.mock import patch

import numpy as np

from retina_discovery import composition, read
from retina_discovery.composition import SyntheticRule, residual, simulate


class Measurement(unittest.TestCase):
    def test_same_bulk_different_explanations(self):
        for c, r, b in [(-1, 0, 0), (0, -1, 0), (0, 0, -1), (-1, 0.5, -0.5)]:
            y = simulate(c, r, b)
            self.assertEqual(y, -1)
            self.assertEqual(residual(y, c, b), r)
        # An unmodelled error stays in the residual even with perfect counts and B.
        self.assertEqual(residual(simulate(-1, 0.5, 0.5, 0.25), -1, 0.5), 0.75)

    def test_rank_with_shared_and_independent_channels(self):
        model = composition.analyze()
        self.assertEqual((model["level"], model["clinical_n"], model["eligible"]), ("F1", 0, False))
        self.assertEqual(model["columns"], ["C", "R", "B"])
        for key, expected in [("bulk", []), ("repeat_bulk", []), ("counts", ["C"]),
                              ("shared_bias", ["C"]), ("bias_control", ["C", "R", "B"]),
                              ("per_cell", ["C", "R", "B"])]:
            design = model["designs"][key]
            self.assertEqual(design["identified"], expected)
            rows = np.array(design["rows"])
            if "R" not in expected:
                np.testing.assert_array_equal(rows @ [0, 1, -1], np.zeros(len(rows)))
            else:
                latent = [-1, 0.5, 0.25]
                np.testing.assert_allclose(np.linalg.solve(rows, rows @ latent), latent)
        self.assertEqual((model["bulk_rank"], model["counts_rank"], model["joint_rank"]), (1, 2, 3))

    def test_bias_envelope_and_closed_boundary(self):
        rule = SyntheticRule(margin=0.3, bias=(-0.1, 0.2))
        cases = [
            ((-0.1, 0.2), [-0.3, 0.3], "WITHIN_MARGIN"),
            ((0.5, 0.6), [0.3, 0.7], "INDETERMINATE"),
            ((-0.6, -0.4), [-0.8, -0.3], "INDETERMINATE"),
            ((-1, 1), [-1.2, 1.1], "INDETERMINATE"),
            ((0.6, 0.7), [0.4, 0.8], "OUTSIDE_MARGIN"),
            ((-0.7, -0.6), [-0.9, -0.5], "OUTSIDE_MARGIN"),
        ]
        for pair, bounds, state in cases:
            result = rule.assess(pair, controls_passed=True)
            self.assertEqual((result["bounds"], result["state"]), (bounds, state))
            self.assertEqual((result["level"], result["clinical_n"], result["eligible"]),
                             ("F1", 0, False))

    def test_widening_bias_prevents_overconfident_decision(self):
        states = [SyntheticRule(0.25, (-b, b)).assess((-0.5, -0.4), controls_passed=True)["state"]
                  for b in (0, 0.2)]
        self.assertEqual(states, ["OUTSIDE_MARGIN", "INDETERMINATE"])

    def test_missing_inputs_block_and_rule_cannot_change_after_scoring(self):
        bias = [0, 0]
        rule = SyntheticRule(0.3, bias)
        bias[1] = 1
        self.assertEqual(rule.bias, (0, 0))
        for result in (rule.assess(None, controls_passed=True),
                       rule.assess((8, 9), controls_passed=False),
                       SyntheticRule(None, (0, 0)).assess((8, 9), controls_passed=True),
                       SyntheticRule(0.3, None).assess((8, 9), controls_passed=True)):
            self.assertEqual(result["state"], "BLOCKED")
        with self.assertRaises(FrozenInstanceError):
            rule.margin = 1

    def test_reject_malformed_controls_bounds_and_contrasts(self):
        rule = SyntheticRule(0.3, (0, 0))
        for value in (True, "1", float("nan"), float("inf")):
            self.assertRaises(ValueError, simulate, 0, 0, value)
            self.assertRaises(ValueError, residual, 0, value, 0)
            self.assertRaises(ValueError, SyntheticRule, value, (0, 0))
        for value in ((), (1,), (2, 1), (False, 1), (0, float("inf"))):
            self.assertRaises(ValueError, SyntheticRule, 0.3, value)
            self.assertRaises(ValueError, rule.assess, value, controls_passed=True)
        self.assertRaises(ValueError, SyntheticRule, 0, (0, 0))
        self.assertRaises(ValueError, rule.assess, (0, 0), controls_passed=1)


class Metadata(unittest.TestCase):
    def test_no_access_to_outcomes_or_automatic_release(self):
        with patch.object(composition, "read", wraps=read) as fetch:
            screen = composition.screen()
            fetch.assert_called_once_with("eligibility")
        self.assertEqual(json.loads(json.dumps(screen, allow_nan=False)), composition.screen())
        self.assertEqual((screen["study"], screen["status"], screen["gate"]),
                         ("D02", "PROPOSED", "BLOCKED"))
        self.assertFalse(screen["eligible"])
        self.assertIsNone(screen["margin"])
        self.assertIsNone(screen["sample_size_rule"])
        self.assertEqual(screen["excluded"], ["GSE169527", "GSE334684"])
        items = {item["id"]: item for item in screen["candidates"]}
        self.assertEqual(set(items), {"GSE183206", "GSE296646", "PRJNA707351", "GSE281959"})
        self.assertIn("D03", items["GSE183206"]["use"])
        self.assertIn("Cell-resolved retinal RNA", items["GSE281959"]["missing"])
        self.assertIn("Bulk retinal RNA", items["GSE183206"]["missing"])
        for row in items.values():
            self.assertFalse(row["eligible"])
            self.assertIn("Independent regional rod and cone counts", row["missing"])
            self.assertIn(row["id"], row["url"])

    def test_reject_promotions_unexpected_fields_and_repeated_sources(self):
        for key, value in [("eligible", True), ("margin", 0.01), ("excluded", []),
                           ("candidates", [])]:
            with patch.object(composition, "read", return_value={**read("eligibility"), key: value}):
                self.assertRaises(ValueError, composition.screen)
        for key, value in [("id", "GSE169527"), ("id", "GSE281959"), ("observations", []),
                           ("modality", "counts")]:
            record = read("eligibility")
            record["candidates"][0][key] = value
            with patch.object(composition, "read", return_value=record):
                self.assertRaises(ValueError, composition.screen)
