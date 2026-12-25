"""The local table does not record data by volume in the project."""

from collections import Counter
import csv
import io
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from retina_matrix import ROOT, oct, volumes


def sample(code="V01"):
    data = np.tile([10.0, 20.0, 30.0, 40.0, 50.0], (3, 3, 4, 1))
    data[:, 1, :, -1] += 2
    data[:2, 1, 0, 0] = 0
    return oct._prepare(code, data)


class VolumesTest(unittest.TestCase):
    def test_missing_consensus_and_signed_error(self):
        rows = list(volumes._rows(sample(), 2, 0.05, None))
        self.assertEqual([r["method"] for r in rows], ["linear", "spline"])
        for r in rows:
            self.assertEqual((r["cuts"], r["columns"], r["evaluable"]), (1, 4, 3))
            self.assertEqual((r["reference_px"], r["prediction_px"]), (42, 40))
            self.assertEqual((r["mae_px"], r["bias_px"], r["p95_px"]), (2, -2, 2))
            self.assertEqual((r["ILM_p95_px"], r["OBRPE_p95_px"]), (0, 2))
            self.assertEqual(r["grader_1_mae_px"], 2)
            self.assertEqual(r["degradation_px"], 0)

    def test_distinguish_anchor_error_and_degradation(self):
        v = sample()
        obs = v.median[::2, :, [0, -1]].copy()
        obs[..., 1] += 6
        with patch.object(volumes.automatic, "_automatic", return_value=obs):
            rows = list(volumes._rows(v, 1, 0.0, [b"A", b"B"]))
        self.assertEqual(len(rows), 8)
        for row in rows[2:]:
            self.assertIsNone(row["OPL_p95_px"])
            if row["method"] == "anchors":
                self.assertEqual(row["mae_px"], 6)
                self.assertIsNone(row["degradation_px"])
            else:
                self.assertEqual(row["mae_px"], 4)
                self.assertEqual(row["degradation_px"], 2)

    def test_invalid_coordinates_are_not_dropped(self):
        v = sample()
        pred = v.median[:1].copy()
        for invalid in (np.nan, 5):
            pred[0, 0, -1] = invalid
            with self.assertRaisesRegex(ValueError, "Invalid prediction"):
                volumes._measure(pred, v.median[1::2], v.graders[:, 1::2])

    def test_partition_integrity(self):
        samples = [sample(f"V{i:02}") for i in range(1, 21)]
        folds = volumes._partition(samples)
        self.assertEqual(folds, volumes._partition(samples[::-1]))
        self.assertEqual(Counter(folds.values()), dict.fromkeys(range(1, 6), 4))
        with self.assertRaisesRegex(ValueError, "duplicate volumes"):
            volumes._partition(samples[:-1] + samples[:1])
        with patch.object(oct, "_folds", return_value=[set(list(folds)[:4])] * 5):
            with self.assertRaisesRegex(ValueError, "Partition"):
                volumes._partition(samples)

    def test_bad_zip_no_partial_output(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "bad.zip"
            source.write_bytes(b"nao e o OCT5k")
            result = subprocess.run(
                [sys.executable, "-B", "-m", "retina_matrix.volumes", str(source)],
                capture_output=True,
                cwd=ROOT,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"OCT5k", result.stderr)

    @unittest.skipUnless(os.environ.get("OCT5K_ZIP"), "Defina OCT5K_ZIP.")
    def test_manual_csv(self):
        cmd = [
            sys.executable,
            "-B",
            "-m",
            "retina_matrix.volumes",
            os.path.abspath(os.environ["OCT5K_ZIP"]),
        ]
        raw = subprocess.check_output(cmd, cwd=ROOT, text=True)
        rows = list(csv.DictReader(io.StringIO(raw)))
        self.assertNotIn("Normal Part", raw)
        self.assertEqual(len(rows), 40)
        self.assertEqual(Counter(r["fold"] for r in rows), dict.fromkeys("12345", 8))
        linear = [r for r in rows if r["method"] == "linear"]
        self.assertEqual(sum(int(r["evaluable"]) for r in linear), 130559)
        self.assertAlmostEqual(np.mean([float(r["mae_px"]) for r in linear]), 1.436145, places=6)

    @unittest.skipUnless(
        os.environ.get("OCT5K_ZIP") and os.environ.get("RASTI_ROOT"), "Defina OCT5K_ZIP e RASTI_ROOT."
    )
    def test_with_originals(self):
        rows = volumes.evaluate(os.environ["OCT5K_ZIP"], os.environ["RASTI_ROOT"])
        self.assertEqual(len(rows), 160)
        for mode, expected in [("auto", 3.708328), ("paired", 0.278665)]:
            d = [r["degradation_px"] for r in rows if r["mode"] == mode and r["method"] == "spline"]
            self.assertAlmostEqual(np.mean(d), expected, places=6)
