"""Eligibility table of Cycle 5: registers, aliases and public design fields. Every accession here is invented."""

import unittest

from retina_cycle5 import cohorts, eligibility

CYCLE3 = {"candidates": [{"id": "GSE1", "project": "PRJNA1", "decision": "DEVELOPMENT_ONLY", "reason": "Used before."},
                         {"id": "PRJNA9", "project": "PRJNA9", "decision": "EXCLUDED", "reason": "Sorted cells."}],
          "excluded_history": ["GSE2"]}
G6 = {"additional_exclusions": ["GSE3"]}
M1 = {"excluded": ["GSE1", "GSE2", "GSE4", "GSE6"],
      "screened": [{"accession": "GSE5", "decision": "NOT_ELIGIBLE", "reasons": ["SORTED_NOT_DROPLET"]}]}


def series(project, organism="Mus musculus", **attributes):
    return {"bioprojects": [project], "sra_studies": [], "super_series": [], "sub_series": [], "samples": 12,
            "design": {"organisms": [organism], "library_sources": ["transcriptomic single cell"], "samples": 12,
                       "attributes": {k: list(v) for k, v in attributes.items()}}}


ALIASES = {"GSE1": dict(series("PRJNA1", genotype=["rd10", "wild type"]), sub_series=["GSE11"]),
           "GSE2": series("PRJNA2"), "GSE3": series("PRJNA3"),
           "GSE4": series("PRJNA4", genotype=["Pde6b rd10/rd10", "wild type"], age=["P21"]),
           "GSE5": series("PRJNA5"), "GSE6": series("PRJNA6", organism="Homo sapiens")}


def scanned(models, arms, single_cell=True):
    return {"single_cell": single_cell, "sorted": False, "models": models, "arms": arms, "arms_treated": {},
            "biosamples": sum(arms.values()), "runs": sum(arms.values()), "gsm": 0, "release": ["2026-01-02"],
            "filetypes": ["fastq"]}


SCAN = {"projects": {"PRJNA1": scanned(["WT", "rd10"], {"rd10|P21": 2, "WT|P21": 2}),
                     "PRJNA4": scanned(["WT", "rd10"], {"rd10|P21": 6, "WT|P21": 6}),
                     "PRJNA7": scanned(["P23H", "WT"], {"P23H|P30": 4, "WT|P30": 4}),
                     "PRJNA8": scanned(["WT", "rd10"], {"rd10|P21": 6, "WT|P21": 6})},
        "held": {"PRJNA1": {"runs_kept_by_the_retina_filter": 4, "degeneration_label": True, "single_cell": True},
                 "PRJNA9": {"runs_kept_by_the_retina_filter": 0, "degeneration_label": False, "single_cell": False}}}
LEADS = [{"id": "E-MTAB-1", "aliases": [], "note": "Named by a web inventory. Design not read."}]


class Register(unittest.TestCase):
    def setUp(self):
        self.r = eligibility.register(CYCLE3, G6, M1, ALIASES)

    def test_a_cycle_three_candidate_is_closed_for_both_contracts_under_its_recorded_decision(self):
        e = self.r["GSE1"]
        self.assertEqual((e["status"], e["g6_excluded"], e["m1_excluded"]), ("DEVELOPMENT_ONLY", True, True))

    def test_a_project_or_a_sub_series_resolves_to_its_registered_series(self):
        self.assertIs(self.r["PRJNA1"], self.r["GSE1"])
        self.assertIs(self.r["GSE11"], self.r["GSE1"])

    def test_history_and_additional_exclusions_close_g6(self):
        self.assertTrue(self.r["GSE2"]["g6_excluded"])
        self.assertTrue(self.r["GSE3"]["g6_excluded"])
        self.assertFalse(self.r["GSE3"]["m1_excluded"])

    def test_a_series_named_only_by_the_cone_method_stays_open_for_g6(self):
        e = self.r["GSE4"]
        self.assertEqual((e["status"], e["g6_excluded"], e["m1_excluded"]), (None, False, True))

    def test_a_cohort_screened_under_the_cone_method_keeps_that_decision(self):
        self.assertEqual(self.r["GSE5"]["m1_decision"], ("NOT_ELIGIBLE", ["SORTED_NOT_DROPLET"]))


class Table(unittest.TestCase):
    def setUp(self):
        self.rows = eligibility.table(eligibility.register(CYCLE3, G6, M1, ALIASES), SCAN, ALIASES, LEADS)
        self.by = {row["id"]: row for row in self.rows}

    def test_every_accession_has_exactly_one_row(self):
        self.assertEqual(sorted(self.by), ["E-MTAB-1", "GSE1", "GSE2", "GSE3", "GSE4", "GSE5", "GSE6", "PRJNA7",
                                           "PRJNA8", "PRJNA9"])
        self.assertEqual(len(self.rows), len(self.by))

    def test_no_row_is_eligible_and_no_row_reports_opened_outcomes(self):
        self.assertNotIn("ELIGIBLE", {row["c5_class"] for row in self.rows})
        self.assertEqual({row["outcomes_opened"] for row in self.rows}, {False})

    def test_a_registered_decision_is_kept(self):
        self.assertEqual(self.by["GSE1"]["c5_class"], "DEVELOPMENT_ONLY")
        self.assertEqual(self.by["GSE1"]["g6_status"], "EXCLUDED_BY_G6_RULE")
        self.assertEqual(self.by["PRJNA9"]["c5_class"], "INELIGIBLE")

    def test_an_excluded_series_without_a_recorded_decision_is_ineligible(self):
        self.assertEqual((self.by["GSE3"]["c5_class"], self.by["GSE3"]["g6_status"]),
                         ("INELIGIBLE", "EXCLUDED_BY_G6_RULE"))

    def test_a_series_closed_only_for_the_cone_method_is_screened_for_g6_and_left_to_its_custodian(self):
        row = self.by["GSE4"]
        self.assertEqual((row["c5_class"], row["m1_status"], row["reserve"]),
                         ("BLOCKED_BY_DATA", "EXCLUDED_BY_M1_RULE", "LEAVE_UNOPENED_FOR_G6_CUSTODIAN"))
        self.assertIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", row["g6_reasons"])

    def test_another_organism_is_ineligible_from_series_fields_alone(self):
        self.assertEqual((self.by["GSE6"]["c5_class"], self.by["GSE6"]["g6_reasons"]),
                         ("INELIGIBLE", ["OTHER_ORGANISM"]))

    def test_an_unregistered_project_is_classified_by_the_public_screens(self):
        self.assertEqual((self.by["PRJNA7"]["c5_class"], self.by["PRJNA7"]["reserve"]),
                         ("INELIGIBLE", "LEAVE_UNOPENED_FOR_M1_SELECTION"))
        self.assertEqual((self.by["PRJNA8"]["c5_class"], self.by["PRJNA8"]["reserve"]),
                         ("BLOCKED_BY_DATA", "RESERVED_PENDING_OWNER_DECISION"))

    def test_a_lead_is_listed_as_not_read(self):
        row = self.by["E-MTAB-1"]
        self.assertEqual((row["c5_class"], row["g6_status"], row["read"]),
                         ("BLOCKED_BY_DATA", "NOT_SCREENED", "identifier_only"))

    def test_a_lead_whose_project_was_scanned_is_not_listed_twice(self):
        leads = [{"id": "E-MTAB-2", "aliases": ["PRJNA7"], "note": "Alias reported by a web inventory."}]
        rows = eligibility.table(eligibility.register(CYCLE3, G6, M1, ALIASES), SCAN, ALIASES, leads)
        self.assertNotIn("E-MTAB-2", [row["id"] for row in rows])
        self.assertIn("E-MTAB-2", next(row for row in rows if row["id"] == "PRJNA7")["aliases"])

    def test_rows_can_be_written_with_the_registered_columns(self):
        self.assertTrue(all(set(row) == set(cohorts.COLUMNS) for row in self.rows))


class Recall(unittest.TestCase):
    def test_recall_on_held_cohorts_is_counted(self):
        self.assertEqual(eligibility.sensitivity(SCAN), {
            "held": 2, "kept_by_the_tissue_filter": 1, "with_a_degeneration_label": 1, "kept_and_labelled": 1,
            "declared_or_hinted_single_cell": 1})

    def test_counts_by_class_are_reported(self):
        rows = eligibility.table(eligibility.register(CYCLE3, G6, M1, ALIASES), SCAN, ALIASES, LEADS)
        self.assertEqual(eligibility.counts(rows)["c5_class"],
                         {"BLOCKED_BY_DATA": 3, "DEVELOPMENT_ONLY": 1, "INELIGIBLE": 6})


if __name__ == "__main__":
    unittest.main()
