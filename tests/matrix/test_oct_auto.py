"""Contornos extraídos sem rótulos e propagação de erro entre cortes."""

from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from retina_matrix import automatic as auto

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "manifests/matrix/oct_auto.json"


class AutomaticTest(unittest.TestCase):
    def test_contrast_and_bounds(self):
        with self.assertRaisesRegex(ValueError, "sem contraste"):
            auto.segment(np.zeros((512, 512)))
        image = np.zeros((512, 512))
        image[155:225] = 0.45
        image[215:225] = 1
        for paired in (False, True):
            contour = auto.segment(image, paired)
            self.assertEqual(contour.shape, (512, 2))
            self.assertTrue(np.all(np.abs(contour - [155, 225]) <= 1))
            np.testing.assert_array_equal(contour, auto.segment(image * 200 + 20, paired))
            self.assertTrue((contour[:, 1] > contour[:, 0]).all())

    def test_format(self):
        for fmt in ["TIFF", "PNG"]:
            buf = BytesIO()
            Image.new("L", (496, 512)).save(buf, format=fmt)
            if fmt == "PNG":
                with self.assertRaisesRegex(ValueError, "TIFF"):
                    auto._read(buf.getvalue())
            else:
                array, size = auto._read(buf.getvalue())
                self.assertEqual(size, (496, 512))
                self.assertEqual(array.shape, (512, 512))

    def test_holdout_not_sent_to_segmenter(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / auto.ORIGINAL).mkdir()
            contents = [b"anchor1", b"hidden", b"anchor2"]
            files = [f"frame{i}.csv" for i in range(3)]
            for i, b in enumerate(contents):
                (root / auto.ORIGINAL / f"frame{i}.TIFF").write_bytes(b)

            def digest(data):
                return sha256(b"".join(sha256(item).digest() for item in data)).hexdigest()

            with (
                patch.object(auto.oct, "_source"),
                patch.object(auto.oct, "_index", return_value={"v": files}),
                patch.object(auto, "TIFF_SHA256", digest(contents)),
                patch.object(auto, "ANCHOR_SHA256", digest(contents[::2])),
            ):
                selected = auto._verified_anchors("unused", folder)
                self.assertEqual(selected["v"], contents[::2])
                (root / auto.ORIGINAL / "frame1.TIFF").write_bytes(b"tamper")
                with self.assertRaisesRegex(ValueError, "Divergência"):
                    auto._verified_anchors("unused", folder)

    def test_printed_benchmark(self):
        report = json.loads(MANIFEST.read_bytes())
        self.assertEqual(report["images_sha256"], auto.TIFF_SHA256)
        self.assertEqual(report["anchors_sha256"], auto.ANCHOR_SHA256)
        self.assertEqual((report["anchors"], report["hidden"]), (275, 255))
        self.assertGreater(report["degradation"]["spline"]["low"], 0)
        self.assertGreater(report["exploratory"]["degradation"]["spline"]["low"], 0)
        self.assertNotIn(".TIFF", str(report))

    @unittest.skipUnless(
        os.environ.get("OCT5K_ZIP") and os.environ.get("RASTI_ROOT"),
        "Defina OCT5K_ZIP e RASTI_ROOT para reproduzir em TIFFs reais.",
    )
    def test_full_reconstruction(self):
        paths = (os.environ["OCT5K_ZIP"], os.environ["RASTI_ROOT"])
        self.assertEqual(auto.evaluate(*paths), json.loads(MANIFEST.read_bytes()))
        for paired in (False, True):
            local = auto.outer_view(*paths, "V01", paired=paired)
            self.assertEqual(local["count"], 1)
            self.assertEqual(local["layers"], ["ILM", "OBRPE"])
            self.assertEqual(np.array(local["linear"]).shape, (2, 19, 128))
            self.assertEqual(np.array(local["error_spline"]).shape, (19, 128))
            self.assertTrue(np.any(np.array(local["error_linear"])[::2] > 0))
            json.dumps(local, allow_nan=False)
