"""Interpolator Assays and public household audit without individual profiles."""

import json
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np
from retina_matrix import oct

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "manifests/matrix/oct.json"


def _planes(n=7):
    z = np.arange(n)[None, :, None, None] * 2
    layers = np.array([50, 75, 95, 102, 106])[None, None, None, :]
    return np.broadcast_to(z + layers, (3, n, oct.WIDTH, 5)).copy().astype(float)


class GeometryTest(unittest.TestCase):
    def test_exact_planes_and_clipping(self):
        plane = _planes()[0]
        for alpha in (None, *oct.ALPHAS):
            pred, count = oct._predict(plane[::2], alpha)
            self.assertEqual(count, 0)
            np.testing.assert_array_equal(pred, plane[1::2])
        anchors = plane[::2].copy()
        anchors[0, :, -1] = 500
        pred, count = oct._predict(anchors, 0)
        self.assertGreater(count, 0)
        self.assertTrue((np.diff(pred, axis=-1) >= 0).all())
        self.assertTrue((pred >= 0).all() and (pred <= 511).all())

    def test_masks_and_missingness(self):
        data = _planes()
        data[1, 1, 0, 0] = 0
        data[0, 1, 0, 1] = 3
        volume = oct._prepare("T", data)
        self.assertEqual(volume.qc, dict(crossings=1, zero_border=1, no_consensus=1))
        self.assertTrue(np.isnan(volume.median[1, 0]).all())
        np.testing.assert_array_equal(volume.median[1, 1], data[0, 1, 1])
        data[:2, 0, 0, 0] = 0
        with self.assertRaisesRegex(ValueError, "Anchor lacks consensus"):
            oct._prepare("T", data)
        self.assertEqual(oct._json(np.array([0, np.nan])), [0, None])

    def test_sealed_predictions(self):
        samples = [oct._prepare(f"V{i:02}", _planes()) for i in range(20)]
        groups = oct._folds([v.code for v in samples])
        self.assertEqual(len(set.union(*map(set, groups))), 20)
        self.assertEqual([len(g) for g in groups], [4] * 5)
        first = oct._fit(samples)
        # Remove the same fold error from the smoothing choice and do not pass
        # measurements of hidden cuts to the reconstructor.
        for v in samples:
            if v.code in groups[0]:
                v.median[1::2, :, -1] += 100
        second = oct._fit(samples)
        for v in samples:
            if v.code not in groups[0]:
                continue
            self.assertEqual(first[v.code], second[v.code])
            for pred, _ in oct._predictions(v, second[v.code]).values():
                np.testing.assert_array_equal(pred, _planes()[0, 1::2])
                self.assertEqual(oct._loss(pred, v.median[1::2]), 100)

    def test_compare_before_averaging(self):
        data = _planes()
        data[:, 1, ::2, -1] += 1
        data[:, 1, 1::2, -1] -= 1
        out = oct._view([oct._prepare("T", data)], {"T": 0})
        self.assertEqual(out["observed"], out["spline"])
        self.assertEqual(out["error_spline"][1], [1.0] * 128)
        self.assertEqual(out["error_linear"][0], [0.0] * 128)

    def test_local_disagreement(self):
        data = _planes()
        data[1, 1, :, -1] += 3
        data[2, 1, :, -1] += 6
        data[1:, 1, 0, -1] = 0
        out = oct._view([oct._prepare("T", data)], {"T": 0})
        self.assertEqual(out["missing"], [[1, 0]])
        self.assertEqual(out["disagreement"][1], [4.0] * 128)
        self.assertEqual(out["error_linear"][1], [3.0] * 128)

    def test_aggregate_only(self):
        data = json.loads(MANIFEST.read_bytes())
        self.assertEqual(data["sha256"], oct.SHA256)
        self.assertEqual((data["volumes"], data["scans"], data["hidden"]), (20, 530, 255))
        self.assertNotIn(".E2E", str(data))
        self.assertEqual(data["view"]["count"], 12)
        self.assertEqual(data["view"]["hidden"], list(range(1, 19, 2)))
        for key in ["linear", "spline"]:
            a = np.array(data["view"][key])
            self.assertEqual(a.shape, (5, 19, 128))
            self.assertTrue((np.diff(a, axis=0) >= 0).all())
            np.testing.assert_array_equal(a[:, ::2], np.array(data["view"]["observed"])[:, ::2])
        self.assertGreater(data["gain"]["mean"], 0)
        # The gain in thickness does not guarantee location gain.
        self.assertGreater(
            data["metrics"]["spline"]["border_mae"][0], data["metrics"]["linear"]["border_mae"][0]
        )

    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wrong.zip"
            path.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                oct.volumes(path)

    @unittest.skipUnless(
        os.environ.get("OCT5K_ZIP"), "Defina OCT5K_ZIP para executar nos dados originais."
    )
    def test_full_dataset(self):
        path = Path(os.environ["OCT5K_ZIP"])
        self.assertEqual(oct.evaluate(path), json.loads(MANIFEST.read_bytes()))
        names = oct.volumes(path)
        self.assertEqual(len(names), 20)
        view = oct.outer_view(path, names[0])
        self.assertEqual(view["count"], 1)
        self.assertEqual(view["unit"], "px")
        json.dumps(view, allow_nan=False)
