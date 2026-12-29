"""Check hidden failure modes without opening a matrix or using the network."""
import unittest

from retina_discovery import read, revision
from retina_discovery.catalog import dossier
from retina_discovery.c3_regional import IDS, extrema, extract, grid, strata
from retina_discovery.cycle3 import verify_calls, verify_reference
from retina_discovery.history import _validate
from retina_matrix.validation import digest


class Regional(unittest.TestCase):
    def test_interior_minimum_and_flat_ratio(self):
        a, b = (1, 1, 3), (1, 3, 1)
        result = extrema(a, b)
        self.assertEqual(result["interior"], [0.5])
        self.assertEqual(result["min"], -1)
        self.assertAlmostEqual(result["span"], grid(a, b)["span"])
        self.assertEqual(extrema(a, [x*2 for x in a])["span"], 0)
        with self.assertRaises(ValueError):
            extrema(a, (1, 0, 2))

    def test_unavailable_is_not_zero(self):
        self.assertEqual(strata({"region": [(2, 2, 2, 1, 0)]*2})["status"], "tied boundary")
        for value in ["", "-2", "inf", "NaN"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.parse([[IDS["Gnat2"], "Gnat2", value, "3"]])

    @staticmethod
    def parse(rows):
        return extract(iter([["GeneId", "Symbol", "P21_a", "P21_b"], *rows]),
                       {"P21_b": "inferior", "P21_a": "superior"})

    def test_selection_by_key_and_duplicate_feature(self):
        rows = [[v, k, "0", "2"] for k, v in IDS.items()]
        groups, width = self.parse(rows)
        self.assertEqual(width, 2)
        self.assertEqual(groups["inferior"][0][0], 2)
        self.assertEqual(groups["superior"][0][0], 0)
        with self.assertRaises(ValueError):
            self.parse(rows + rows[:1])
        with self.assertRaises(ValueError):
            extract(iter([["GeneId", "Symbol", "P21_a", "P21_a"]]), {"P21_a": "superior"})

    def test_reference_cannot_gain_animal_key_or_change_scale(self):
        for fields in ({"animal_n": 48}, {"protocol_sha256": ""}):
            with self.assertRaises(ValueError):
                verify_reference(read("cycle3/regional") | fields, read("selectivity")["scores"]["primary"]["cone"])
        with self.assertRaises(ValueError):
            verify_reference(read("cycle3/regional"), -1)


class Boundaries(unittest.TestCase):
    def test_no_new_target_from_regional_cohort(self):
        events = dossier()["history"]
        self.assertEqual(events[-1]["status"], "REPORTED")
        attempted = events[1] | dict(id="D02", revision="D01", previous=digest(events[-1]),
                                     targets=["GSE203481"])
        with self.assertRaisesRegex(ValueError, "already exposed"):
            _validate(events + [attempted])

    def test_overlay_is_closed_and_preserves_every_prior_record(self):
        old = revision.edition_one()
        new = revision.cycle_three_edition()
        self.assertEqual(new.keys() - old.keys(), revision.C3_ADD)
        for name in old.keys() - revision.C3_REPLACE:
            self.assertEqual(old[name], new[name])
        lines = (revision.DATA/"cycle3.sha256").read_text().splitlines()
        for forbidden in ("manifests/discovery/selectivity.json", "docs/discovery/COMPOSITION.md",
                          "manifests/discovery/history/000007.json", "data/reference.csv", "../file"):
            with self.assertRaises(ValueError):
                revision.cycle_three(old, lines + ["a"*64+"  "+forbidden])
        for bad in (lines[:-1], lines+lines[:1]):
            with self.assertRaises(ValueError):
                revision.cycle_three(old, bad)

    def test_reject_filled_or_reclassified_failures(self):
        for edit in ({"delta": 0}, {"S": 0}):
            data = read("cycle3/singlecell")
            data["variants"]["strict"]["cone"].update(edit)
            with self.assertRaises(ValueError):
                verify_calls(data, read("cycle3/discordance"))
        overlap = read("cycle3/discordance")
        overlap["primary_among_alternate_cones"]["WT"]["mixed"] += 1
        with self.assertRaises(ValueError):
            verify_calls(read("cycle3/singlecell"), overlap)

    def test_full_grid_and_missingness(self):
        from scripts.c3_subsets import discriminate
        record = read("cycle3/subsets")
        rows = record["rows"]
        self.assertFalse(discriminate(rows))
        self.assertEqual(discriminate(rows), record["positive_iff_unassigned"])
        with self.assertRaises(ValueError):
            discriminate(rows[:-1]+[rows[0]])
        rows[0]["rod_minus_cone"] = None
        self.assertIsNone(discriminate(rows))

    def test_exporter_refuses_changed_shared_code_or_teaching_asset(self):
        from unittest.mock import patch
        from scripts import consultation_export
        for name in ("retina_discovery/revision.py", "retina_matrix/web/learn.js"):
            inventory = revision.updates() | {name: "0"*64}
            with patch.object(consultation_export, "updates", return_value=inventory):
                with self.assertRaisesRegex(ValueError, "Edition mismatch"):
                    consultation_export.build()

    def test_reported_subset_rows_and_aggregate_references(self):
        from retina_discovery import DOCS
        text = (DOCS/"cycle3/DISCORDANCE.md").read_text().split("## D03-E4")[1]
        rows = [line.split(" | ") for line in text.splitlines() if line.startswith("| ")][1:]
        result = read("cycle3/subsets")
        for entry, line in zip(result["rows"], rows, strict=True):
            cone = entry["cone"]
            self.assertEqual(line[1], " / ".join(str(cone["retained"][g]) for g in ("WT", "rd10")))
            for value, actual in zip([cone["delta"], entry["rod_minus_cone"], cone["S"]], line[2:], strict=True):
                self.assertEqual(f"{value:+.4f}", actual.strip(" |").replace("−", "-"))
        self.assertEqual(len(rows), 8)
        regional = read("cycle3/regional")
        text = (DOCS/"cycle3/REGIONAL.md").read_text()
        for region in regional["regions"].values():
            self.assertIn(" | ".join(f"{x:.4f}" for x in region["means"]), text)
        self.assertIn(f'{regional["extrema"]["span"]:.11f}', text)
        self.assertIn(f'{regional["opsin_strata"]["span"]:.6f}', text)
