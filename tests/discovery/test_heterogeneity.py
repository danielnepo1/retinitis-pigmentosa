"""Controls for exploratory contrasts. Public count files stay outside Git."""

import unittest
from unittest.mock import patch

from retina_discovery import heterogeneity as study, read
from retina_discovery.transfer import ARMS


def toy():
    # Deliberate within-library correlation across the marker families.
    return {lib: [i, i + 2, i - 2] for ids in ARMS.values() for i, lib in enumerate(ids)}


class Heterogeneity(unittest.TestCase):
    def test_paired_common_shifts_cancel_in_every_draw(self):
        ratios = toy()
        for lib in ARMS["rd10"]:
            ratios[lib] = [v - 3 for v in ratios[lib]]
        rows = study._contrasts(ratios)
        self.assertLess(rows["rd10_P24"]["families"][0], 0)
        for r in rows.values():
            self.assertEqual(r["h"], 0)
            self.assertEqual(r["ci"], [0, 0])
            self.assertEqual(r["omit_library"], [0, 0])
            self.assertFalse(r["stable"])

    def test_known_age_difference_and_suffix_only_pattern(self):
        ratios = toy()
        for lib in ARMS["P23H12"]:
            ratios[lib][1] += 2
        for lib in ("D2", "D3"):
            ratios[lib][0] += 3
        rows = study._contrasts(ratios)
        self.assertEqual(rows, study._contrasts(dict(reversed(ratios.items()))))
        early, late, change = (rows[k] for k in ("P23H_P12", "P23H_P18", "P18_minus_P12"))
        self.assertEqual(early["h"], -1)
        self.assertEqual(early["ci"], [-1, -1])
        self.assertTrue(early["stable"])
        self.assertEqual(late["h"], 1)
        self.assertEqual(late["omit_library"], [0.6, 1.2])
        self.assertEqual(late["without_suffix"], 0)
        self.assertFalse(late["stable"])
        self.assertEqual(change["h"], 2)
        self.assertEqual(change["ci"], [1, 3])
        self.assertEqual(change["without_suffix"], 1)
        self.assertTrue(change["stable"])

    def test_reject_wrong_archive_or_extracted_panel(self):
        with self.assertRaisesRegex(ValueError, "Unexpected GEO release"):
            study.run(__file__, __file__)
        with patch.object(study, "extract", return_value={}):
            with self.assertRaisesRegex(ValueError, "D01 panel mismatch"):
                study.run(__file__, __file__)

    def test_aggregate_consistency_and_scope(self):
        record = read("heterogeneity")
        study.verify(record)
        rows = record["contrasts"]
        self.assertEqual([key for key, r in rows.items() if r["stable"]], ["P23H_P18"])
        self.assertAlmostEqual(rows["P23H_P18"]["h"], 0.2695008681)
        for edit in (dict(eligible=True), dict(clinical_n=False), dict(seed=4701),
                     dict(parent_sha256=""), dict(level="F3"), dict(contrasts={})):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                study.verify(record | edit)

    def test_reject_inconsistent_summaries(self):
        for edit in (dict(ci=[0.2, 0.1]), dict(stable=False), dict(h=True),
                     dict(omit_library=[0, 0.2]), dict(omit_library=[0.2, 0.8]),
                     dict(without_suffix=0.5),
                     dict(families=[1, 2, 3]), dict(ci=[0.1, float("inf")]), dict(extra=[])):
            record = read("heterogeneity")
            record["contrasts"]["P23H_P18"].update(edit)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                study.verify(record)
        record = read("heterogeneity")
        row = record["contrasts"]["P23H_P18"]["families"]
        row[1], row[2] = row[2], row[1]
        with self.assertRaisesRegex(ValueError, "marker mismatch"):
            study.verify(record)
