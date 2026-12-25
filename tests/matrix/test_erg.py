"""Return from the ERG player. The original file is optional and remains out of the project."""

from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from retina_matrix import DATA, erg


def wave(level=0.0):
    t = np.arange(-20, 41, 0.5)
    return np.column_stack((t, np.where(t < 0, 0.0, level)))


def table():
    """One fictional step, twenty results and markers in reverse order."""
    rows = [[""] * 63 for _ in range(23)]
    rows[1][19:21] = ["uV", "ms"]
    rows[1][34] = "cd.s/m²"
    rows[1][42] = "Step 1"
    rows[2][42:] = ["Time (ms)"] + ["Result (nV)"] * 20
    for i, row in enumerate(rows[3:], 1):
        row[14:21] = ["1", "1", str(21 - i), "", "a", str(i - 21), "11"]
        row[36:41] = ["1", "43", "1", str(i), str(43 + i)]
        row[42] = str((i - 1) / 2)
        row[43:] = [str(-1250 * j) for j in range(1, 21)]
    return rows


class ReaderTest(unittest.TestCase):
    def read_fixture(self, rows):
        raw = "\r\n".join("\t".join(row) for row in rows).encode("latin1")
        with TemporaryDirectory() as tmp, patch.object(erg, "SHA256", sha256(raw).hexdigest()):
            path = Path(tmp) / "synthetic.txt"
            path.write_bytes(raw)
            return erg.read(path)

    def test_units_and_result_identity(self):
        traces, marks = self.read_fixture(table())
        self.assertEqual(set(traces), set(marks))
        self.assertEqual(len(marks), 20)
        self.assertEqual(marks[1, 1, 3], [-3.0, 11.0])
        np.testing.assert_array_equal(traces[1, 1, 3][:, 0], np.arange(0, 10, 0.5))
        np.testing.assert_array_equal(traces[1, 1, 3][:, 1], -3.75)

    def test_source_integrity(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "unknown.txt"
            path.write_bytes(b"arquivo incompleto")
            with self.assertRaisesRegex(ValueError, "desconhecido"):
                erg.read(path)

    def test_rejects_unit_and_linkage_errors(self):
        for r, c, invalid, message in [
            (1, 19, "nV", "Escala"),
            (1, 34, "cd/m²", "Escala"),
            (2, 42, "Time (s)", "Escala"),
            (2, 43, "Result (uV)", "Escala"),
            (3, 16, "19", "Marca em duplicata"),
            (3, 39, "2", "Canal em duplicata"),
            (3, 18, "b", "Vínculo incompleto"),
            (3, 38, "3", "Vínculo incompleto"),
        ]:
            with self.subTest(r=r, c=c):
                rows = table()
                rows[r][c] = invalid
                with self.assertRaisesRegex(ValueError, message):
                    self.read_fixture(rows)


class WaveTest(unittest.TestCase):
    def test_median_and_closed_window(self):
        for t in (5, 22.5, 40):
            with self.subTest(minimum_ms=t):
                pts = wave()
                pts[:, 1] += 9
                pts[0, 1] = 1000  # artifact isolated at baseline
                pts[np.isin(pts[:, 0], [4.5, 40.5]), 1] = -100
                pts[pts[:, 0] == t, 1] = -3
                signal, mark = erg.extract(pts)
                self.assertEqual(mark, [-12, t])
                self.assertEqual(len(signal), 81)
                self.assertEqual(signal[int(2 * t)], -12)
                self.assertEqual(signal[0], 0)

    def test_tie_uses_first_minimum(self):
        pts = wave()
        pts[np.isin(pts[:, 0], [11, 19]), 1] = -4
        self.assertEqual(erg.extract(pts)[1], [-4, 11])

    def test_rejects_irregular_or_incomplete_trace(self):
        pts = wave()
        with self.assertRaisesRegex(ValueError, "irregular"):
            erg.extract(np.delete(pts, 50, axis=0))
        for shortened in (pts[1:], pts[pts[:, 0] < 40]):
            with self.assertRaisesRegex(ValueError, "truncada"):
                erg.extract(shortened)
        for bad in (np.inf, np.nan):
            corrupted = pts.copy()
            corrupted[60, 1] = bad
            with self.assertRaisesRegex(ValueError, "irregular"):
                erg.extract(corrupted)

    def test_only_earlier_results_of_same_channel_and_step(self):
        traces, marks = {}, {}
        for step, levels in enumerate([[1, 3], [2, 6, 12]] + [[20]] * 5, 1):
            for channel, sign in [(1, 1), (2, -1)]:
                for rep in reversed(range(1, len(levels) + 1)):
                    key = (step, channel, rep)
                    height = sign * levels[rep - 1]
                    traces[key] = wave(height)
                    marks[key] = [height - 2 * sign, 5 + sign]
        with patch.object(erg, "read", return_value=(traces, marks)):
            result = erg.report(None)
        self.assertEqual((result["markers"], result["repeats"]), (20, 6))
        self.assertEqual((result["mae_uv"], result["mae_ms"], result["p95_ms"]), (2, 1, 1))
        # Each channel has three targets for module 3, 6 and 12.
        # the initial reference is worth 2 and the mean of 2 and 6 is worth 4.
        self.assertEqual(result["repeat_mae_uv"], {"zero": 7, "first": 5.33333, "mean": 4.66667})


class ReportTest(unittest.TestCase):
    def test_published_scope(self):
        report = json.loads((DATA / "erg.json").read_bytes())
        self.assertEqual((report["source"], report["sha256"]), (erg.SOURCE, erg.SHA256))
        self.assertFalse(report["calibrated"])
        self.assertEqual((report["clinical_n"], report["independent_files"]), (0, 1))
        self.assertEqual(
            (report["fidelity"], report["steps"], report["markers"], report["repeats"]),
            ("F2", 7, 20, 6),
        )
        self.assertEqual(report["repeat_mae_uv"], {"zero": 3.54171, "first": 5.74274, "mean": 4.96602})

    @unittest.skipUnless(os.environ.get("ERG_FILE"), "Defina ERG_FILE com o exemplo Celeris PRAC1.TXT.")
    def test_original_file(self):
        path = Path(os.environ["ERG_FILE"])
        traces, marks = erg.read(path)
        keys = {
            (s, c, r)
            for s, n in enumerate([2, 3, 1, 1, 1, 1, 1], 1)
            for c in (1, 2)
            for r in range(1, n + 1)
        }
        self.assertEqual(set(traces), keys)
        self.assertEqual(set(marks), keys)
        self.assertEqual(erg.report(path), json.loads((DATA / "erg.json").read_bytes()))
