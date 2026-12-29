"""Only disjoint F1 files. No study reads, private labels or external fixtures."""

from fractions import Fraction
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import h5py
import numpy as np
from scipy import sparse

from retina_discovery import c4_common as common, c4_g4_ambient as g4, c4_inputs, c4_prereg_bench as bench


def generator():
    return np.random.Generator(np.random.PCG64(bench.SEED))


class Bundle(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.seal = bench.bundle(self.root, "selective", generator())
        self.meta = json.loads((self.root / "input.json").read_bytes())
        self.raw = self.root / "F1-4/raw_feature_bc_matrix.h5"

    def reseal(self):
        self.seal = bench.seal_bundle(self.root, self.meta)
        return self.seal

    def rejected_before_estimation(self, reason):
        with patch.object(g4, "background", side_effect=AssertionError("fit before validation")):
            self.assertEqual(g4.run(self.root, self.seal),
                             {"status": "BLOCKED_INPUT_INCOMPLETE", "reason": reason})

    def test_identity_order_and_sex_are_fixed(self):
        rows = c4_inputs.identities("GSE183206")
        self.assertEqual([r["srx"] for r in rows],
                         ["SRX11985218", "SRX11985219", "SRX11985216", "SRX11985217"])
        self.assertEqual([(r["genotype"], r["sex"]) for r in rows],
                         [("rd10", "M"), ("rd10", "F"), ("WT", "M"), ("WT", "F")])
        self.meta["libraries"][3]["sex"] = "M"
        self.reseal()
        self.rejected_before_estimation("LIBRARY_OR_PAIRING")

    def test_missing_raw_and_manifest_tampering(self):
        self.raw.unlink()
        self.rejected_before_estimation("MISSING_OR_LINKED_FILE")
        self.reseal()
        self.rejected_before_estimation("FILE_INVENTORY")
        self.seal = "0"*64
        self.rejected_before_estimation("CHECKSUM")

    def test_resigned_bad_map_and_aggr(self):
        path = self.root / "barcodes.csv"
        initial = path.read_bytes()
        path.write_bytes(initial.replace(b"-4\r", b"-3\r", 1))
        self.reseal()
        self.rejected_before_estimation("BARCODE_MAP")
        path.write_bytes(initial)
        path = self.root / "aggr.csv"
        lines = path.read_text().splitlines()
        path.write_text("\n".join([lines[0], *reversed(lines[1:])]))
        self.reseal()
        self.rejected_before_estimation("AGGR_ORDER")

    def test_missing_and_insufficient_empty_droplets(self):
        first = self.raw.with_name("filtered_feature_bc_matrix.h5")
        self.raw.write_bytes(first.read_bytes())
        self.reseal()
        self.rejected_before_estimation("NO_UNCALLED")
        with self.assertRaisesRegex(common.Invalid, "INSUFFICIENT_EMPTIES"):
            g4.background(sparse.csc_matrix(np.full((10, 99), 5)))
        with self.assertRaisesRegex(common.Invalid, "EMPTY_DEPTH"):
            g4.background(sparse.csc_matrix(np.full((10, 110), 1)))

    def test_coordinate_and_count_validation(self):
        original = self.raw.read_bytes()
        for key, pos, change, reason in [
            ("indices", 0, lambda d: d[1], "DUPLICATE_COORDINATE"),
            ("indptr", 0, lambda d: 1, "CSC_SCHEMA"),
            ("data", 0, lambda d: 0, "UMI_COUNTS"),
            ("data", 0, lambda d: d[0]+1, "RAW_FILTERED_COUNTS"),
            ("barcodes", 0, lambda d: d[1], "BARCODE_SCHEMA"),
        ]:
            with self.subTest(key=key, reason=reason):
                self.raw.write_bytes(original)
                with h5py.File(self.raw, "r+") as f:
                    data = f["matrix/" + key]
                    data[pos] = change(data)
                self.reseal()
                self.rejected_before_estimation(reason)

    def test_optional_controls_cannot_be_inferred_from_empty_droplets(self):
        (self.root / "labels.csv").unlink()
        result = g4.run(self.root, self.reseal())
        self.assertEqual(result["status"], "INDETERMINATE_NONIDENTIFIABLE")
        self.assertEqual(result["reason"], "MISSING_CONTROLS")

    def test_outcome_mutation_cannot_change_qc_background_doublets_or_votes(self):
        def prepare():
            _, libraries = c4_inputs.load(self.root, self.seal)
            lib = libraries[3]
            return g4.background(lib.uncalled), g4._prepare(lib)

        profile, (masks, mw, audit) = prepare()
        gens = generator()
        for _ in range(4):
            names, raw, blanks = bench._droplets(gens, "selective", False)
        for g in common.TARGETS:
            raw[names.index(g)] = 100000
            blanks[names.index(g)] = 200000
        for stem, data in (("raw", raw), ("filtered", raw[:, :120]), ("negative", blanks)):
            bench._matrix(self.raw.parent / (stem + "_feature_bc_matrix"), "h5", names, data)
        self.reseal()
        second, (after, mw2, audit2) = prepare()
        self.assertEqual(len(profile), len(names)-6)
        self.assertEqual(profile, second)
        self.assertEqual(audit, audit2)
        np.testing.assert_array_equal(mw, mw2)
        self.assertEqual(after.keys(), masks.keys())
        for key in after:
            np.testing.assert_array_equal(masks[key], after[key])

    def test_false_removal_and_residual_are_measured(self):
        _, libs = c4_inputs.load(self.root, self.seal)
        lib = libs[0]
        labels = lib.labels.copy()
        lib.labels = [(kind, kind == "cone" or positive) for kind, positive in labels]
        result = g4._audit(libs)
        self.assertEqual(result["status"], "INDETERMINATE_NONIDENTIFIABLE")
        self.assertAlmostEqual(result["worst"]["false_removal"], 0.30)
        lib.labels = labels
        values = lib.blanks.toarray()
        names = [g for g in lib.features if g not in common.TARGETS]
        for n in (2, 3):
            values[names.index("Gngt1"), :n] = 0
            values[-1, :n] = 120
            lib.blanks = sparse.csc_matrix(values)
            result = g4._audit(libs)
            self.assertAlmostEqual(result["worst"]["blank_residual"], n/48)
            self.assertEqual(result["status"], "PASS_SELECTIVE_RETAINED" if n == 2
                             else "INDETERMINATE_NONIDENTIFIABLE")

    def test_h5_mtx_and_compressed_mtx_agree(self):
        expected = g4.run(self.root, self.seal)
        self.assertEqual(expected["status"], "PASS_SELECTIVE_RETAINED")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            seal = bench.bundle(root, "selective", generator(), "mtx")
            self.assertEqual(g4.run(root, seal), expected)
            meta = json.loads((root / "input.json").read_bytes())
            for path in root.glob("*/*/*"):
                path.with_name(path.name + ".gz").write_bytes(gzip.compress(path.read_bytes(), mtime=0))
                path.unlink()
            seal = bench.seal_bundle(root, dict(meta, format="mtx.gz"))
            self.assertEqual(g4.run(root, seal), expected)


class Estimator(unittest.TestCase):
    def test_fraction_boundaries_and_locality(self):
        depths = np.array([0, 1000, 1000, 1000])
        mask = g4._passes(np.array([0, 3, 4, 5]), depths, Fraction(1, 5), "1/50")
        self.assertEqual(mask.tolist(), [False, True, True, False])
        for value in (5, 10):
            matrix = sparse.csc_matrix(np.array([[value, 50-value]] * 100).T)
            self.assertEqual(g4.background(matrix)[0], Fraction(value, 50))

    def test_marker_conflict_opsin_union_and_forbidden_targets(self):
        self.assertIsNone(common.classify({"Nrl", "Gngt1", "Gngt2", "Pde6h"}))
        self.assertIsNone(common.classify({"Nrl", "Nr2e3", "Rxrg", "Arr3"}))
        self.assertIsNone(common.classify({"Opn1mw", "Opn1sw"})["primary"])
        for gene in common.TARGETS:
            with self.assertRaisesRegex(common.Invalid, "CIRCULAR"):
                common.classify({"Arr3", gene})

    def test_depth_cannot_create_an_extra_animal(self):
        def mouse(scale, gnat):
            return {"rod": common.coverage(20*scale, 10000*scale, [20*scale]*3),
                    "cone": common.coverage(20*scale, 10000*scale, [gnat*scale, 80*scale, 80*scale])}
        wt = mouse(1, 80)
        for scale in (1, 1000):
            pair = common.pair_score(mouse(scale, 20), wt)
            self.assertEqual(pair["S"], Fraction(1, 16))
            self.assertIsInstance(pair["S"], Fraction)
            avg, rows = common.contrasts([(mouse(scale, 20), wt), (wt, wt)])
            self.assertEqual([r["S"] for r in rows], [-2, 0])
            self.assertEqual(avg["S"], -1)
            self.assertAlmostEqual(avg["D"], 1/3)
        for cells, total, count in [(19, 10000, 20), (20, 9999, 20), (20, 10000, 19)]:
            with self.assertRaisesRegex(common.Invalid, "CLASS_COVERAGE"):
                common.coverage(cells, total, [count]*3)
