"""Coverage and exclusion checks for D03-E3. No external matrices required."""

import json
import unittest

import numpy as np

from retina_discovery import c3_discordance as audit


class Discordance(unittest.TestCase):
    def test_record_and_cross_tabulation(self):
        result = json.loads((audit.DATA / "cycle3/discordance.json").read_text())
        self.assertEqual(result["receipts_sha256"], audit.RECEIPTS)
        for path, digest in audit.RECEIPTS.items():
            audit.authenticate(audit.DATA / path, digest)
        self.assertFalse(result["eligible"])
        self.assertEqual((result["level"], result["clinical_n"], result["correction"]), ("F2", 0, "BLOCKED"))
        self.assertLessEqual(result["replay_max_error"], 1e-12)
        self.assertTrue(result["context_matches"])
        rows = result["variants"]
        for group in audit.GROUPS:
            x = result["primary_among_alternate_cones"][group]
            self.assertEqual(sum(x.values()), rows["alternate"]["cone"]["retained"][group])
            self.assertEqual(x["cone"], rows["agreement"]["cone"]["retained"][group])
            self.assertEqual(sum(x.values()) - x["rod"], rows["without_primary_rods"]["cone"]["retained"][group])
            self.assertEqual(x["cone"] + x["unassigned"],
                             rows["without_primary_rods_or_mixed"]["cone"]["retained"][group])
        for key in ("without_primary_rods", "without_primary_rods_or_mixed"):
            row = rows[key]
            self.assertEqual(row["rod"], rows["alternate"]["rod"])
            self.assertEqual(row["cone"]["covered"], {"WT": 2, "rd10": 2})
            self.assertAlmostEqual(row["rod_minus_cone"], row["rod"]["delta"] - row["cone"]["delta"])
            self.assertGreater(row["rod_minus_cone"], 0)
            self.assertLess(row["cone"]["S"], 0)
        self.assertLess(rows["primary"]["rod_minus_cone"], 0)

    def test_removals_cannot_add_calls(self):
        qc = np.array([True, True, True, True, False, True])
        p = audit.assign(np.array([True, True, False, False, False, False]),
                         np.array([False, True, True, False, True, True]), qc)
        a = audit.assign(np.zeros(6, dtype=bool), np.array([True]*5 + [False]), qc)
        m = audit.restrict(p, a)
        self.assertEqual(m["without_primary_rods"].tolist(), [False, True, True, True, False, False])
        self.assertEqual(m["without_primary_rods_or_mixed"].tolist(), [False, False, True, True, False, False])

    def test_coverage_uses_each_animal(self):
        libs = np.repeat([1, 2, 3, 4], [20, 30, 20, 40])
        denom = np.full(len(libs), 100)
        keep = np.ones(len(libs), dtype=bool)
        genes = audit.PANELS["cone"]
        signals = {k: np.ones(len(libs), dtype=int) for k in genes}
        signals["Gnat2"][libs <= 2] = 2

        def evaluate():
            return audit.summary(keep, genes, libs, denom, signals)

        self.assertAlmostEqual(evaluate()["delta"], 1/3)
        self.assertAlmostEqual(evaluate()["S"], 1)
        keep[0] = False
        self.assertEqual(evaluate()["status"], "below cell floor")
        self.assertEqual(evaluate()["covered"]["rd10"], 1)
        self.assertIsNone(audit.difference(-1, evaluate()["delta"]))
        keep[0] = True
        signals["Cnga3"][libs == 1] = 0
        self.assertEqual(evaluate()["status"], "zero pooled count")
        self.assertIsNone(evaluate()["S"])

    def test_wrong_digest_blocks(self):
        with self.assertRaises(ValueError):
            audit.authenticate(audit.DATA / "cycle3/discordance_protocol.json", "0"*64)
