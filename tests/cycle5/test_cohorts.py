"""Metadata-only cohort screening. Every row here is invented."""

import json
import unittest

from retina_cycle5 import cohorts

SOFT = """^SERIES = GSE000001
!Series_title = A title that reports reduced Gnat2 in cones
!Series_summary = Summary with results
!Series_overall_design = Design text that may carry results
!Series_sample_id = GSM0000001
!Series_sample_id = GSM0000002
!Series_relation = BioProject: https://www.ncbi.nlm.nih.gov/bioproject/PRJNA000001
!Series_relation = SRA: https://www.ncbi.nlm.nih.gov/sra?term=SRP000001
!Series_relation = SubSeries of: GSE000009
^SAMPLE = GSM0000001
!Sample_title = rd10 retina replicate 1 shows loss
!Sample_organism_ch1 = Mus musculus
!Sample_characteristics_ch1 = genotype: Pde6b rd10/rd10
!Sample_characteristics_ch1 = age: P21
!Sample_characteristics_ch1 = tissue: retina
!Sample_characteristics_ch1 = notes: cones look reduced
!Sample_library_source = transcriptomic single cell
!Sample_relation = BioSample: https://www.ncbi.nlm.nih.gov/biosample/SAMN00000001
"""


def run(n, genotype, age="P21", project="PRJNA000001", source="TRANSCRIPTOMIC SINGLE CELL", **more):
    attributes = {"genotype_sam_ss_dpl92": [genotype], "age_sam": [age], "tissue_sam_ss_dpl145": ["retina"]}
    attributes.update({k: [v] for k, v in more.items()})
    return {"acc": f"SRR{n}", "experiment": f"SRX{n}", "biosample": f"SAMN{n}", "sample_name": f"GSM{n}",
            "library_name": f"lib{n}", "bioproject": project, "sra_study": "SRP1", "organism": "Mus musculus",
            "librarysource": source, "platform": "ILLUMINA", "instrument": "NovaSeq", "releasedate": "2026-01-02",
            "datastore_filetype": ["fastq", "sra"], "jattr": json.dumps(attributes)}


def project(rows):
    records = [cohorts.design_row(r) for r in rows]
    return cohorts.aggregate(records)["PRJNA000001"]


class GeoSeries(unittest.TestCase):
    def test_relations_give_the_project_and_the_study(self):
        self.assertEqual(cohorts.series_aliases(SOFT), {
            "series": "GSE000001", "bioprojects": ["PRJNA000001"], "sra_studies": ["SRP000001"],
            "super_series": ["GSE000009"], "sub_series": [], "samples": 2})

    def test_design_reading_drops_titles_summaries_and_unlisted_characteristics(self):
        design = cohorts.series_design(SOFT)
        self.assertEqual(design["GSM0000001"]["attributes"],
                         {"genotype": ["Pde6b rd10/rd10"], "age": ["P21"], "tissue": ["retina"]})
        text = json.dumps(design).lower()
        for word in ("title", "summary", "reduced", "loss", "notes", "look"):
            self.assertNotIn(word, text)


class Rows(unittest.TestCase):
    def test_attribute_keys_lose_their_archive_suffixes(self):
        self.assertEqual(cohorts.normal_key("genotype_sam_ss_dpl92"), "genotype")
        self.assertEqual(cohorts.normal_key("age_sam"), "age")
        self.assertEqual(cohorts.normal_key("source_name_sam"), "source_name")
        self.assertEqual(cohorts.normal_key("geo_accession_exp"), "geo_accession")

    def test_only_design_attributes_are_kept(self):
        record = cohorts.design_row(run(1, "rd10", description_sam="cones degenerate faster"))
        self.assertEqual(sorted(record["attributes"]), ["age", "genotype", "tissue"])
        self.assertEqual(record["dropped_keys"], ["description"])
        self.assertNotIn("degenerate", json.dumps(record))

    def test_a_single_cell_hint_in_an_unlisted_attribute_is_kept_as_a_flag_only(self):
        record = cohorts.design_row(run(1, "rd10", source="TRANSCRIPTOMIC",
                                        description_sam="10x Genomics Chromium; cones degenerate"))
        self.assertTrue(record["sc_hint"])
        self.assertNotIn("Chromium", json.dumps(record))
        self.assertFalse(cohorts.design_row(run(2, "rd10", source="TRANSCRIPTOMIC"))["sc_hint"])
        self.assertTrue(project([run(1, "rd10", source="TRANSCRIPTOMIC", library_preparation_sam="scRNA-seq")])["single_cell"])

    def test_a_run_is_kept_when_its_design_fields_name_the_retina_or_the_eye(self):
        keep = lambda tissue: cohorts.is_retina(cohorts.design_row(dict(run(1, "rd10"), jattr=json.dumps(
            {"tissue_sam": [tissue]}), library_name="lib", sample_name="GSM1")))
        self.assertTrue(keep("neural retina"))
        self.assertTrue(keep("Eye"))
        self.assertTrue(keep("eyecup"))
        self.assertFalse(keep("eyelid skin"))
        self.assertFalse(keep("liver"))

    def test_models_are_read_without_confusing_rd1_and_rd10(self):
        self.assertEqual(cohorts.models("Pde6b rd10/rd10"), {"rd10"})
        self.assertEqual(cohorts.models("Pde6brd1/rd1"), {"rd1"})
        self.assertEqual(cohorts.models("Rho P23H/+ knock-in"), {"P23H"})
        self.assertEqual(cohorts.models("C57BL/6J wild type"), {"WT"})
        self.assertEqual(cohorts.models("WT"), {"WT"})
        self.assertEqual(cohorts.models("C57BL/6J"), set())

    def test_ages_are_normalised_to_postnatal_days_where_the_text_allows(self):
        self.assertEqual(cohorts.ages("P21"), {"P21"})
        self.assertEqual(cohorts.ages("postnatal day 21"), {"P21"})
        self.assertEqual(cohorts.ages("PND 21"), {"P21"})
        self.assertEqual(cohorts.ages("21 days"), {"P21"})
        self.assertEqual(cohorts.ages("3 weeks"), {"W3"})
        self.assertEqual(cohorts.ages("2 months"), {"M2"})
        self.assertEqual(cohorts.ages("adult"), set())

    def test_two_runs_of_one_biosample_count_as_one_animal_sample(self):
        p = project([run(1, "rd10"), dict(run(1, "rd10"), acc="SRR1b"), run(2, "WT")])
        self.assertEqual(p["runs"], 3)
        self.assertEqual(p["biosamples"], 2)
        self.assertEqual(p["arms"], {"WT|P21": 1, "rd10|P21": 1})


class GateSix(unittest.TestCase):
    def cohort(self, per_arm=6, age="P21", **more):
        rows = [run(i, "Pde6b rd10/rd10", age, **more) for i in range(per_arm)]
        rows += [run(100 + i, "wild type", age, **more) for i in range(per_arm)]
        return project(rows)

    def test_public_fields_can_never_make_a_cohort_eligible(self):
        status, reasons = cohorts.screen_g6(self.cohort())
        self.assertEqual(status, "BLOCKED_BY_DATA")
        self.assertIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", reasons)
        self.assertIn("ATTESTATIONS_NOT_IN_PUBLIC_METADATA", reasons)

    def test_two_animals_per_arm_are_too_few(self):
        status, reasons = cohorts.screen_g6(self.cohort(per_arm=2))
        self.assertEqual((status, reasons), ("INELIGIBLE", ["FEWER_THAN_6_SAMPLES_PER_GENOTYPE_AT_P21"]))

    def test_another_age_is_not_the_registered_design(self):
        status, reasons = cohorts.screen_g6(self.cohort(age="P30"))
        self.assertEqual(status, "INELIGIBLE")
        self.assertIn("NO_P21_SAMPLES", reasons)

    def test_three_weeks_is_reported_as_unresolved_not_as_p21(self):
        status, reasons = cohorts.screen_g6(self.cohort(age="3 weeks"))
        self.assertEqual(status, "BLOCKED_BY_DATA")
        self.assertIn("AGE_GIVEN_IN_WEEKS", reasons)
        self.assertNotIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", reasons)

    def test_an_assay_not_declared_single_cell_cannot_be_settled_from_run_fields(self):
        rows = [run(i, "rd10", source="TRANSCRIPTOMIC") for i in range(6)]
        rows += [run(9 + i, "WT", source="TRANSCRIPTOMIC") for i in range(6)]
        status, reasons = cohorts.screen_g6(project(rows))
        self.assertEqual(status, "BLOCKED_BY_DATA")
        self.assertEqual(reasons[0], "ASSAY_NOT_DECLARED_SINGLE_CELL")
        self.assertNotIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", reasons)

    def test_an_undeclared_assay_with_another_fault_is_ineligible(self):
        rows = [run(i, "rd10", source="TRANSCRIPTOMIC") for i in range(6)]
        self.assertEqual(cohorts.screen_g6(project(rows)), ("INELIGIBLE", ["NO_WT_ARM", "ASSAY_NOT_DECLARED_SINGLE_CELL"]))

    def test_no_wild_type_arm(self):
        p = project([run(i, "rd10") for i in range(6)])
        self.assertIn("NO_WT_ARM", cohorts.screen_g6(p)[1])

    def test_sorted_cells_are_not_whole_retina(self):
        status, reasons = cohorts.screen_g6(self.cohort(cell_type_sam="FACS sorted microglia"))
        self.assertEqual(status, "INELIGIBLE")
        self.assertIn("SORTED_OR_ENRICHED", reasons)

    def test_an_intervention_is_outside_the_design(self):
        status, reasons = cohorts.screen_g6(self.cohort(treatment_sam="AAV-Txnip"))
        self.assertEqual(status, "INELIGIBLE")
        self.assertIn("INTERVENTION_PRESENT", reasons)

    def test_a_registered_project_keeps_its_recorded_status(self):
        p = self.cohort()
        register = {"PRJNA000001": {"id": "GSE000001", "status": "DEVELOPMENT_ONLY"}}
        row = cohorts.classify("PRJNA000001", p, register)
        self.assertEqual(row["c5_class"], "DEVELOPMENT_ONLY")
        self.assertEqual(row["g6_reasons"], ["REGISTERED:GSE000001"])
        self.assertEqual(row["m1_status"], "EXCLUDED_BY_M1_RULE")


class MethodOne(unittest.TestCase):
    def test_cycle_five_never_issues_an_m1_decision(self):
        rows = [run(i, "Rho P23H/+") for i in range(4)] + [run(9 + i, "wild type") for i in range(4)]
        status, reasons = cohorts.screen_m1(project(rows))
        self.assertEqual(status, "NOT_SCREENED")
        self.assertIn("APPARENTLY_COMPATIBLE_DESIGN", reasons)

    def test_a_design_without_a_wild_type_arm_is_apparently_incompatible(self):
        status, reasons = cohorts.screen_m1(project([run(i, "rd10") for i in range(8)]))
        self.assertEqual(status, "NOT_SCREENED")
        self.assertEqual(reasons, ["APPARENTLY_INCOMPATIBLE:NO_WT_ARM"])

    def test_a_cohort_fit_for_both_contracts_is_held_for_the_owner(self):
        rows = [run(i, "rd10") for i in range(6)] + [run(100 + i, "wild type") for i in range(6)]
        row = cohorts.classify("PRJNA000001", project(rows), {})
        self.assertEqual(row["c5_class"], "BLOCKED_BY_DATA")
        self.assertEqual(row["reserve"], "RESERVED_PENDING_OWNER_DECISION")
        self.assertFalse(row["outcomes_opened"])

    def test_an_unregistered_incompatible_cohort_is_ineligible_and_not_reserved(self):
        row = cohorts.classify("PRJNA000001", project([run(i, "rd1", age="P14") for i in range(3)]), {})
        self.assertEqual(row["c5_class"], "INELIGIBLE")
        self.assertEqual(row["reserve"], "")


def bulk(n, genotype, age="P21"):
    return run(n, genotype, age=age, source="TRANSCRIPTOMIC")


class Counts(unittest.TestCase):
    def test_a_total_below_six_per_genotype_is_ineligible_even_when_age_is_not_given(self):
        rows = [run(i, "rd10", age="adult") for i in range(3)] + [run(10 + i, "wild type", age="adult") for i in range(3)]
        self.assertEqual(cohorts.screen_g6(project(rows)), ("INELIGIBLE", ["FEWER_THAN_6_SAMPLES_PER_GENOTYPE"]))

    def test_enough_animals_of_unstated_age_stay_blocked_and_are_not_called_candidates(self):
        rows = [run(i, "rd10", age="adult") for i in range(6)] + [run(10 + i, "wild type", age="adult") for i in range(6)]
        status, reasons = cohorts.screen_g6(project(rows))
        self.assertEqual(status, "BLOCKED_BY_DATA")
        self.assertIn("AGE_NOT_IN_PUBLIC_FIELDS", reasons)
        self.assertNotIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", reasons)

    def test_controls_without_a_genotype_label_leave_the_question_open(self):
        rows = [run(i, "Pde6b rd10/rd10") for i in range(6)] + [run(10 + i, "control") for i in range(6)]
        status, reasons = cohorts.screen_g6(project(rows))
        self.assertEqual(status, "BLOCKED_BY_DATA")
        self.assertIn("CONTROL_ARM_NOT_LABELLED", reasons)
        self.assertIn("CANDIDATE_FOR_CUSTODIAN_REVIEW", reasons)

    def test_an_undeclared_assay_is_unknown_for_the_cone_method_not_incompatible(self):
        rows = [bulk(i, "rd10") for i in range(4)] + [bulk(10 + i, "wild type") for i in range(4)]
        status, reasons = cohorts.screen_m1(project(rows))
        self.assertEqual(status, "NOT_SCREENED")
        self.assertEqual(reasons[0], "COMPATIBILITY_UNKNOWN:ASSAY_NOT_DECLARED_SINGLE_CELL")
        self.assertIn("M1_INTAKE_NOT_RUN_BY_CYCLE_5", reasons)

    def test_fewer_than_four_animals_in_an_arm_is_apparently_incompatible_whatever_the_assay(self):
        rows = [bulk(i, "rd10") for i in range(3)] + [bulk(10 + i, "wild type") for i in range(5)]
        self.assertEqual(cohorts.screen_m1(project(rows))[1][0],
                         "APPARENTLY_INCOMPATIBLE:FEWER_THAN_4_SAMPLES_PER_ARM")

    def test_an_unlabelled_control_arm_is_unknown_for_the_cone_method(self):
        rows = [run(i, "P23H") for i in range(4)] + [run(10 + i, "control") for i in range(4)]
        self.assertEqual(cohorts.screen_m1(project(rows))[1][0], "COMPATIBILITY_UNKNOWN:CONTROL_ARM_NOT_LABELLED")

    def test_a_possible_cone_method_cohort_that_cannot_serve_g6_is_left_unopened(self):
        rows = [run(i, "P23H") for i in range(4)] + [run(10 + i, "wild type") for i in range(4)]
        row = cohorts.classify("PRJNA000001", project(rows), {})
        self.assertEqual((row["c5_class"], row["reserve"]), ("INELIGIBLE", "LEAVE_UNOPENED_FOR_M1_SELECTION"))
        self.assertFalse(row["outcomes_opened"])

    def test_a_cohort_whose_fit_to_both_contracts_is_open_is_held_for_the_owner(self):
        rows = [bulk(i, "rd10", "adult") for i in range(8)] + [bulk(20 + i, "control", "adult") for i in range(8)]
        row = cohorts.classify("PRJNA000001", project(rows), {})
        self.assertEqual((row["c5_class"], row["reserve"]), ("BLOCKED_BY_DATA", "RESERVED_PENDING_OWNER_DECISION"))

    def test_a_cohort_that_fits_neither_contract_carries_no_handling_note(self):
        rows = [bulk(i, "rd10") for i in range(2)] + [bulk(10 + i, "wild type") for i in range(2)]
        self.assertEqual(cohorts.classify("PRJNA000001", project(rows), {})["reserve"], "")


if __name__ == "__main__":
    unittest.main()
