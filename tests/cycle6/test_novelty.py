"""O10 and T26: the recorded search, the novelty matrix and the article sheets."""

import copy
import csv
import json
import unittest

from retina_cycle6 import PLANS, custody, novelty


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Search(unittest.TestCase):
    def setUp(self):
        self.plan, self.added = load(novelty.PLAN), load(novelty.ADDENDUM)
        self.log, self.records = load(novelty.LOG), load(novelty.RECORDS)["records"]
        self.notes = load(novelty.NOTES)

    def test_every_planned_query_was_sent_as_written(self):
        planned = [(k, s, q) for k, c in self.plan["claims"].items() for s in ("pubmed", "europe_pmc") for q in c[s]]
        later = [(k, s, q) for k, c in self.added["claims"].items() for s in ("pubmed", "europe_pmc") for q in c[s]]
        sent = [(e["id"], e["source"], e["query"]) for e in self.log["log"]]
        self.assertEqual(sent, planned + later)
        self.assertEqual({e["stage"] for e in self.log["log"][:len(planned)]}, {"planned"})
        self.assertTrue(all("C6-NOVELTY/1a" in e["stage"] for e in self.log["log"][len(planned):]))

    def test_every_query_has_a_date_a_count_and_filters(self):
        for e in self.log["log"]:
            self.assertEqual(e["status"], "DONE")
            self.assertIsInstance(e["hits"], int)
            self.assertTrue(e["date"] and e["filters"] and e["period"])
            self.assertLessEqual(len(e["pmids"]), 8)

    def test_the_twelve_starting_records_were_confirmed(self):
        self.assertEqual(len(novelty.START), 12)
        for pmid in novelty.START:
            self.assertTrue(self.records[pmid]["title"] and self.records[pmid]["doi"], pmid)
        self.assertEqual(self.records["35413909"]["doi"], "10.1186/s12915-022-01280-9")
        self.assertEqual(self.records["33847261"]["doi"], "10.7554/eLife.66240")

    def test_only_bibliographic_facts_are_stored(self):
        allowed = {"pmid", "title", "journal", "date", "year", "doi", "pmcid", "first_author", "types", "flagged"}
        for record in self.records.values():
            self.assertEqual(set(record), allowed)

    def test_a_reserved_accession_cannot_be_searched(self):
        with self.assertRaises(custody.Refused):
            novelty.get(novelty.EUTILS + "esearch.fcgi?db=pubmed&term=GSE281959", "never.json", offline=True)
        with self.assertRaises(custody.Refused):
            novelty.get(novelty.EPMC + "?query=PRJNA1565336", "never.json", offline=True)

    def test_no_query_names_a_reserved_accession(self):
        for e in self.log["log"]:
            custody.check(e["query"])

    def test_the_addendum_is_declared_post_hoc(self):
        self.assertIn("Post hoc", self.added["grade"])
        self.assertIn("after the hit lists", self.added["written"])


class Matrix(unittest.TestCase):
    def setUp(self):
        self.records, self.notes = load(novelty.RECORDS)["records"], load(novelty.NOTES)
        with open(novelty.MATRIX, encoding="utf-8", newline="") as handle:
            self.rows = list(csv.DictReader(handle))

    def test_one_row_for_each_query(self):
        self.assertEqual(len(self.rows), len(load(novelty.LOG)["log"]))
        for row in self.rows:
            self.assertTrue(row["query"] and row["date"] and row["source"] and row["period"] and row["reading_extent"] and row["comparison"])
            self.assertIn(row["label"], novelty.LABELS)

    def test_no_label_claims_originality(self):
        self.assertFalse(any("NOVEL" in label or "FIRST" in label or "ORIGINAL" in label for label in novelty.LABELS))
        self.assertEqual(novelty.validate(self.rows, self.notes, self.records), [])

    def test_the_sorted_cone_row_stays_unknown(self):
        self.assertEqual(self.notes["claims"]["N03"]["label"], "UNKNOWN")
        self.assertIn("uncertain", self.notes["claims"]["N03"]["comparison"])

    def test_the_fall_of_gnat2_is_credited_to_the_publication_of_the_data(self):
        note = self.notes["claims"]["N01"]
        self.assertEqual((note["label"], note["nearest_pmid"], note["reading_extent"]), ("CLOSE_PRIOR_WORK", 35413909, "FULL_TEXT_TERMS"))

    def test_validator_detects_an_unconfirmed_citation(self):
        notes = copy.deepcopy(self.notes)
        notes["claims"]["N02"]["studies"].append(dict(pmid=99999999, reading_extent="ABSTRACT", note="x"))
        self.assertTrue(any("not a confirmed record" in f for f in novelty.validate(self.rows, notes, self.records)))

    def test_validator_detects_a_claim_of_novelty(self):
        notes = copy.deepcopy(self.notes)
        notes["claims"]["N03"]["comparison"] = "This is a novel finding."
        self.assertTrue(any("claims originality" in f for f in novelty.validate(self.rows, notes, self.records)))
        notes = copy.deepcopy(self.notes)
        notes["claims"]["N03"]["label"] = "NOVEL"
        self.assertTrue(any("unknown label" in f for f in novelty.validate(self.rows, notes, self.records)))

    def test_prior_work_needs_reading_beyond_the_title(self):
        notes = copy.deepcopy(self.notes)
        for study in notes["claims"]["N05"]["studies"]:
            study["reading_extent"] = "TITLE"
        self.assertTrue(any("beyond its title" in f for f in novelty.validate(self.rows, notes, self.records)))

    def test_reading_extent_must_be_recorded(self):
        notes = copy.deepcopy(self.notes)
        notes["claims"]["N07"]["studies"][0]["reading_extent"] = ""
        self.assertTrue(any("reading extent" in f for f in novelty.validate(self.rows, notes, self.records)))


class Sheets(unittest.TestCase):
    def setUp(self):
        self.sheets = load(novelty.SHEETS)

    def broken(self, change):
        sheets = copy.deepcopy(self.sheets)
        change(sheets)
        return novelty.validate_sheets(sheets)

    def test_the_five_sheets_pass(self):
        self.assertEqual([s["id"] for s in self.sheets["sheets"]], list("ABCDE"))
        self.assertEqual(novelty.validate_sheets(), [])
        for sheet in self.sheets["sheets"]:
            for name in novelty.TEXT_FIELDS:
                self.assertTrue(sheet[name].strip(), (sheet["id"], name))

    def test_one_selected_and_the_overlap_is_stated(self):
        selected = [s["id"] for s in self.sheets["sheets"] if s["decision"].startswith("SELECTED")]
        self.assertEqual(selected, [self.sheets["grouping"]["selected"]])
        self.assertEqual(self.sheets["grouping"]["not_as_papers_of_their_own"], ["A", "C"])
        self.assertIn("does not establish it", self.sheets["grouping"]["why"])

    def test_a_number_without_a_source_is_detected(self):
        faults = self.broken(lambda s: s["sheets"][1].update(favourable_finding="The effect holds in 6 of 7 contrasts."))
        self.assertTrue(any("number without a source" in f for f in faults))

    def test_a_missing_citation_is_detected(self):
        self.assertTrue(any("no study is cited" in f for f in self.broken(lambda s: s["sheets"][0].update(nearest_studies=[]))))
        self.assertTrue(any("not a confirmed record" in f for f in self.broken(lambda s: s["sheets"][0].update(nearest_studies=[1]))))

    def test_a_source_that_does_not_exist_is_detected(self):
        faults = self.broken(lambda s: s["sheets"][1]["numbers"].append(dict(statement="x", source="manifests/cycle6/none.json")))
        self.assertTrue(any("does not exist" in f for f in faults))

    def test_mixing_f1_and_f2_is_detected(self):
        faults = self.broken(lambda s: s["sheets"][4]["numbers"].append(dict(statement="x", source="manifests/cycle6/results/C6-PANEL-1.json")))
        self.assertTrue(any("F1 sheet cites an F2 result" in f for f in faults))
        self.assertTrue(any("not a mixture" in f for f in self.broken(lambda s: s["sheets"][4].update(grade="F1 and F2"))))

    def test_a_claim_of_originality_is_detected(self):
        faults = self.broken(lambda s: s["sheets"][1].update(difference_of_cycle6="The first to split the readings; unprecedented."))
        self.assertTrue(any("claims originality" in f for f in faults))

    def test_a_draft_cannot_be_recorded_as_a_publication(self):
        self.assertTrue(any("published in" in f for f in self.broken(lambda s: s["sheets"][1].update(feasibility="Published in a journal."))))
        self.assertTrue(any("not marked internal" in f for f in self.broken(lambda s: s.update(status="Ready."))))


class Plans(unittest.TestCase):
    def test_plan_fixes_the_rule_before_the_search(self):
        plan = load(PLANS / "C6-NOVELTY-1.json")
        self.assertIn("before any query", plan["written"])
        self.assertIn("leaves novelty unknown", plan["rule"])
        self.assertEqual(plan["clinical_n"], 0)


if __name__ == "__main__":
    unittest.main()
