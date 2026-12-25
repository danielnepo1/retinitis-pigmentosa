"""Frozen observations, zero, absence and refusal of changed files."""

import csv
import json
import unittest
from unittest.mock import patch

from retina_english import source
ROOT = source()
from retina_lab.equipment.archive import Archive, CATALOG


class Archives(unittest.TestCase):
    def test_aggregate_readout(self):
        for key, total, missing, zeros in (
            ("rous", 6612, 6493, 0),
            ("ratio", 40, 0, 0),
            ("rna", 3165, 0, 712),
        ):
            device = CATALOG[key]
            self.assertIsInstance(device, Archive)
            result = device.execute()
            self.assertEqual(result["status"], "EXPLORATÓRIO")
            self.assertEqual(
                (result["records"], result["missing"], result["zeros"]), (total, missing, zeros)
            )
            self.assertEqual(result["observed"], total - missing)
            self.assertNotIn("SRR", json.dumps(result))
            self.assertFalse(device.calibrate()["calibrated"])
            phase = device.source.split("/")[1]
            with (ROOT / "manifests" / phase / "integridade.csv").open(encoding="utf8") as f:
                digest = [r["sha256"] for r in csv.DictReader(f) if r["arquivo"] == device.source]
            self.assertEqual(digest, [result["sha256"]])

    def test_reject_new_data_and_corruption(self):
        device = CATALOG["rna"]
        with patch("pathlib.Path.read_bytes", return_value=b"cpm\n12\n"):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                device.execute()
        for row in [
            dict(cpm="20", contagem="1", biblioteca="100"),
            dict(cpm="0", contagem="0", biblioteca="0"),
        ]:
            with self.assertRaises(ValueError):
                device.measure(row)
        with self.assertRaisesRegex(ValueError, "simulated state"):
            device.execute({"synthetic": 1})
        aligned = device.calibrate(0.0, 1.0)
        self.assertEqual(device.calibrate(), aligned)
        self.assertEqual(device.measure({"cpm": "0", "contagem": "0", "biblioteca": "1"})["qc"], "zero")

    def test_quality(self):
        ratio = CATALOG["ratio"]
        self.assertEqual(ratio.measure({"razao": ""})["qc"], "ausente")
        self.assertEqual(ratio.measure({"razao": "0"})["qc"], "zero")
        for bad in ("NaN", "-1", "inf"):
            with self.assertRaises(ValueError):
                ratio.measure({"razao": bad})
