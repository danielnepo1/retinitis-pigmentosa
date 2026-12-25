"""Totais agregados de tecido e limites das omissões."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from retina_matrix import tissue


class TissueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tissue.report()

    def test_reproduction_and_privacy(self):
        saved = json.loads((tissue.ROOT / "manifests/matrix/tissue.json").read_bytes())
        self.assertEqual(saved, self.data)
        self.assertFalse(saved["calibrated"])
        self.assertEqual(saved["fidelity"], "F2")
        for key in ("amostra", "unidade", "animal", "donor", "SRR30849513", "B7.1"):
            self.assertNotIn('"' + key + '"', json.dumps(saved))

    def test_idua_coverage_flip_and_omission_floor(self):
        low, high, other = self.data["idua"]
        self.assertEqual((low["pairs"], high["pairs"], other["pairs"]), (4, 3, 4))
        self.assertLess(low["paired_log2"], 0)
        self.assertGreater(high["paired_log2"], 0)
        self.assertEqual(low["omission_total"], 4)
        self.assertEqual(low["omission_positive"], low["omission_negative"])
        self.assertEqual(high["omission_total"], 0)
        self.assertLess(other["paired_log2"], low["paired_log2"])

    def test_glia_stage_and_annotation_change(self):
        rows = self.data["glia"]
        self.assertEqual((len(rows), sum(row["eligible"] for row in rows)), (24, 21))
        clrn = {
            (r["study"], r["stage"], r["annotation"]): r["log2_ratio"]
            for r in rows
            if r["gene"] == "CLRN1"
        }
        self.assertIsNone(clrn["PRPF31", "D85", "painel"])
        self.assertGreater(clrn["RPGR", "D40", "publicada"], 0)
        self.assertLess(clrn["RPGR", "D40", "painel"], 0)
        for label in ("painel", "publicada"):
            self.assertGreater(clrn["RPGR", "D150", label], 0)
            self.assertLess(clrn["RPGR", "D200", label], 0)

    def test_organoid_omissions_not_confidence_intervals(self):
        rows = self.data["omissions"]
        self.assertEqual(len(rows), 24)
        g8 = {r["annotation"]: r for r in rows if r["group"] == "G8" and r["gene"] == "CLRN1"}
        self.assertEqual(g8["principal"]["organoids"], [3, 4])
        self.assertEqual(g8["SOX9/VIM"]["omissions"], 7)
        self.assertGreater(g8["principal"]["low"], 0)
        self.assertAlmostEqual(g8["SOX9/VIM"]["low"], -0.32560168)
        self.assertAlmostEqual(g8["SOX9/VIM"]["high"], 0.34692612)
        self.assertEqual(tissue._omit_one([3, 2], [1, 5]), (0, None, None))
        self.assertIsNone(tissue._contrast([0, 1], [2, 1], 2))

    def test_different_source_fails_closed(self):
        with patch.dict(tissue.HASHES, {tissue.POOLS: "0" * 64}), self.assertRaises(ValueError):
            tissue.report()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.tar"
            p.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "GSE220155"):
                tissue.raw_omissions(p)


if __name__ == "__main__":
    unittest.main()
