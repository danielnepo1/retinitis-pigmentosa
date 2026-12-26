import json
import unittest

import numpy as np

from retina_discovery.design import analyze


class Design(unittest.TestCase):
    def test_indistinguishable_bulk_and_null(self):
        report = analyze()
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), analyze())
        self.assertEqual((report["level"], report["clinical_n"], report["eligible"]), ("F1", 0, False))
        examples = report["examples"]
        for name in ("composition", "expression"):
            self.assertEqual(examples[name]["bulk"], [-1, -2])
        for name in ("null", "cancellation"):
            self.assertEqual(examples[name]["bulk"], [0, 0])

    def test_rank_and_recovery_per_age(self):
        report = analyze()
        self.assertEqual((report["bulk_rank"], report["joint_rank"]), (1, 2))
        for name in ("bulk", "repeat_bulk"):
            design = report["designs"][name]
            self.assertEqual(design["rank"], 1)
            self.assertIsNone(design["error_factors"])
        for name, channel in (("counts", "cell_ratio"), ("per_cell", "per_cell")):
            matrix = report["designs"][name]["rows"]
            for ex in report["examples"].values():
                recovered = np.linalg.solve(matrix, [ex["bulk"], ex[channel]])
                np.testing.assert_allclose(recovered, [ex["cell_ratio"], ex["per_cell"]])

    def test_near_duplicate_amplifies_error(self):
        designs = analyze()["designs"]
        self.assertEqual(designs["counts"]["error_factors"], [1, 2])
        self.assertEqual(designs["per_cell"]["error_factors"], [2, 1])
        stress = designs["near_duplicate"]
        self.assertEqual(stress["rank"], 2)
        self.assertGreater(stress["condition_2"], designs["counts"]["condition_2"])
        self.assertEqual(stress["error_factors"], [19, 20])
