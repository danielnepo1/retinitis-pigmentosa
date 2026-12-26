"""Synthetic checks isolate label leakage, unit of analysis and missing contrasts."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
from scipy.sparse import csc_matrix

from retina_discovery import read, single_cell as sc, selectivity
from retina_discovery.catalog import dossier


class Cells(TestCase):
    def test_outcomes_cannot_vote_or_change_qc(self):
        # Last columns must stay below the floor even when all outcomes are detected.
        names = list(sc.GENES.values()) + list(sc.LABELS) + ["Mt-a"] + [str(k) for k in range(198)]
        counts = np.zeros((len(names), 4), dtype=int)
        counts[-198:, :] = 1
        counts[6:8, :2] = 1
        counts[9:11, 2] = 1
        counts[-199, 1] = 50  # must still fail the mitochondrial threshold
        tags = np.arange(1, 5)
        a = sc.prepare(names, csc_matrix(counts), tags)
        counts[:6] = 10000
        b = sc.prepare(names, csc_matrix(counts), tags)
        for k in ("background", "detected", "mito"):
            np.testing.assert_array_equal(a[k], b[k])
        for v in sc.VARIANTS:
            self.assertEqual(sc.select(a, v)[1], sc.select(b, v)[1])
        self.assertEqual(sc.select(b, "primary")[0]["rod"].tolist(), [True, False, False, False])
        self.assertEqual(sc.select(b, "primary")[1]["WT"]["qc"], 1)
        for ix, new in [(0, "Nrl"), (6, "unrelated"), (-199, "no_mito")]:
            modified = names.copy()
            modified[ix] = new
            with self.assertRaises(ValueError):
                sc.prepare(modified, csc_matrix(counts), tags)

    def test_opsins_count_once_and_mixed_stay_out(self):
        examples = ["Opn1mw Opn1sw", "Opn1sw Arr3", "Nrl Nr2e3 Arr3 Opn1mw",
                    "Gngt1 Nr2e3", "Nrl Nr2e3", "Rxrg Arr3"]
        genes = {g: np.array([int(g in s.split()) for s in examples]) for g in sc.LABELS}
        for alternative in (False, True):
            result = sc.classify(genes, alternative)
            self.assertEqual(result["rod"].tolist(), [False, False, False, True, not alternative, False])
            self.assertEqual(result["cone"].tolist(), [False, True, False, False, False, not alternative])
            self.assertEqual(result["mixed"].nonzero()[0].tolist(), [2])

    def test_mouse_weight_zero_handling_and_floor(self):
        # One mouse has four times the cells and four times the relative expression.
        animals = np.repeat([1, 2, 3, 4], [80, 20, 20, 20])
        genes = sc.TARGETS["rod"]
        mask = animals > 0
        data = dict(animals=animals, lib=np.full(len(mask), 100),
                    genes={g: np.where(animals == 1, 4, 1) for g in genes})
        effect = sc.contrast(data, mask, genes, "primary")
        self.assertAlmostEqual(effect["delta"], 1.0)
        self.assertEqual(effect["sex_check"], "includes a tie")
        self.assertEqual(sc.contrast(data, mask, genes, "strict"), {"status": "below cell floor"})
        mask[-1] = False
        self.assertNotIn("delta", sc.contrast(data, mask, genes, "primary"))
        mask[-1] = True
        data["genes"]["Gnat1"][animals == 2] = 0
        self.assertEqual(sc.contrast(data, mask, genes, "primary"), {"status": "zero pooled count"})

    def test_no_implicit_remapping_or_unverified_input(self):
        codes = ["A"*16 + "-" + str(i) for i in range(1, 5)]
        self.assertEqual(sc.animals(codes).tolist(), [1, 2, 3, 4])
        for bad in (codes[:3], codes + codes, codes + ["A"*16 + "_1"], codes + ["A"*16 + "-5"]):
            with self.assertRaises(ValueError):
                sc.animals(bad)
        with self.assertRaisesRegex(ValueError, "outside"):
            sc._bytes(__file__, {})
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad"
            p.write_bytes(b"b")
            with self.assertRaisesRegex(ValueError, "digest"):
                sc._bytes(p, {"bytes": 1, "sha256": sha256(b"a").hexdigest()})

    def test_aggregates_and_indeterminate_sensitivity(self):
        data = dossier()
        r = data["single_cell"]
        self.assertEqual(data["studies"]["D03"]["status"], "REPORTED")
        self.assertEqual(data["composition"]["gate"], "BLOCKED")
        self.assertFalse(data["composition"]["eligible"])
        self.assertEqual(r["n_per_group"], 2)
        self.assertTrue(r["sensitivity"]["rod"]["stable"])
        self.assertFalse(r["sensitivity"]["cone"]["complete"])
        self.assertIsNone(r["variants"]["strict"]["rod_minus_cone"])
        self.assertLess(r["variants"]["primary"]["cone"]["genes"]["Gnat2"], -1)
        for change in (dict(level="F3"), dict(eligible=True), dict(n_per_group=35264)):
            with self.assertRaises(ValueError):
                sc.verify(r | change)
        for change in (1, 2, 3, 4):
            r = read("d03_result")
            row = r["variants"]["primary"]
            if change == 1:
                row["rod"]["delta"] += 0.01
            elif change == 2:
                row["flow"]["rd10"]["mixed"] += 1
            elif change == 3:
                r["sensitivity"]["cone"]["stable"] = True
            else:
                r["variants"]["strict"]["cone"]["delta"] = 0
            with self.assertRaises(ValueError):
                sc.verify(r)

    def test_direction_can_fail_on_sex_or_omission(self):
        r = read("d03_result")["variants"]
        r["primary"]["rod"]["sex_check"] = "discordant"
        self.assertFalse(sc.sensitivity(r)["rod"]["stable"])
        r["primary"]["rod"]["sex_check"] = "both negative"
        r["primary"]["rod"]["genes"]["Pde6a"] = 3
        self.assertFalse(sc.sensitivity(r)["rod"]["stable"])
        r["primary"]["rod"] = dict(status="zero pooled count")
        self.assertFalse(sc.sensitivity(r)["rod"]["complete"])

    def test_post_hoc_common_offset_cancels_and_missing_is_not_zero(self):
        a = dict(genes=dict(Gnat2=2, Cnga3=1, Pde6c=0), status="available")
        b = dict(a, genes={k: v - 5 for k, v in a["genes"].items()})
        self.assertEqual(selectivity.score(a, "cone"), selectivity.score(b, "cone"))
        r, parent = read("selectivity"), read("d03_result")
        self.assertIsNone(r["scores"]["veto"]["cone"])
        self.assertEqual(r["veto"]["cone"]["retained"]["WT"], 0)
        r["veto"]["cone"]["opposing"]["WT"]["Gngt1"] -= 1
        with self.assertRaisesRegex(ValueError, "opposing"):
            selectivity.verify(r, parent)
