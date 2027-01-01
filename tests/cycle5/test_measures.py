"""Published cone measures: every row must be citable and checkable against its source text."""

import copy
import csv
import io
import os
import unittest
from pathlib import Path

from retina_cycle5 import measures

TEXTS = os.environ.get("RETINA_C5_TEXTS")
TEXT = "alpha\nThe cone was\u00a0shorter at week\u20094.\nA cited paper: an ERG study.\nomega"


def toy():
    return {
        "id": "T/1",
        "sources": {"PMC1": {"pmid": "1", "pmcid": "PMC1", "doi": "10.1/x", "citation": "J. 2000;1:1.",
                             "license": "CC BY", "text_url": "s3://x/PMC1.txt",
                             "text_sha256": measures.digest(TEXT)}},
        "rows": [
            {"id": "R1", "source": "PMC1", "axis": "STRUCTURE", "target": "cone", "model": "m", "stage": "w4",
             "measure": "segment length", "method": "staining", "direction": "lower", "n": "not stated",
             "unit": "not stated", "linkage": "not stated", "figure": "Fig. 1", "line": 2,
             "quote": "The cone was shorter at week 4.", "gap": "No count."},
            {"id": "R2", "source": "PMC1", "axis": "FUNCTION", "target": "cone", "model": "m", "stage": "all",
             "measure": "none reported", "method": "term search", "direction": "not reported",
             "n": "not applicable", "unit": "not applicable", "linkage": "not applicable",
             "figure": "whole text", "line": None,
             "absent": {"patterns": ["\\bERG\\b"], "except_lines": [3]}, "gap": "No function measure."},
        ],
        "gaps": [{"id": "G1", "status": "MISSING_BRIDGE", "statement": "No link.", "rests_on": ["R1", "R2"]}],
        "blocked": [{"pmid": "2", "pmcid": "PMC2", "status": "BLOCKED", "why": "Not retrieved.",
                     "evidence": "HTTP 404"}],
        "not_extracted": ["Something left for later."],
    }


def broken(change):
    record = copy.deepcopy(toy())
    change(record)
    return " ".join(measures.problems(record))


class Schema(unittest.TestCase):
    def test_a_complete_record_has_no_problems(self):
        self.assertEqual(measures.problems(toy()), [])

    def test_a_source_without_a_pmid_is_a_problem(self):
        self.assertIn("pmid", broken(lambda r: r["sources"]["PMC1"].pop("pmid")))

    def test_a_source_without_a_pmcid_is_a_problem(self):
        self.assertIn("pmcid", broken(lambda r: r["sources"]["PMC1"].update(pmcid="")))

    def test_a_row_of_an_unknown_source_is_a_problem(self):
        self.assertIn("source", broken(lambda r: r["rows"][0].update(source="PMC9")))

    def test_a_row_without_a_figure_or_section_is_a_problem(self):
        self.assertIn("locator", broken(lambda r: r["rows"][0].update(figure="")))

    def test_a_quoted_row_without_a_line_is_a_problem(self):
        self.assertIn("locator", broken(lambda r: r["rows"][0].update(line=None)))

    def test_a_row_with_neither_quote_nor_absence_is_a_problem(self):
        self.assertIn("evidence", broken(lambda r: r["rows"][0].pop("quote")))

    def test_an_absence_without_patterns_is_a_problem(self):
        self.assertIn("evidence", broken(lambda r: r["rows"][1]["absent"].update(patterns=[])))

    def test_an_unknown_axis_is_a_problem(self):
        self.assertIn("axis", broken(lambda r: r["rows"][0].update(axis="VIBES")))

    def test_a_row_without_an_explicit_gap_is_a_problem(self):
        self.assertIn("gap", broken(lambda r: r["rows"][0].update(gap=" ")))

    def test_a_quote_over_the_word_limit_is_a_problem(self):
        long = " ".join(["word"] * (measures.WORDS_MAX + 1))
        self.assertIn("words", broken(lambda r: r["rows"][0].update(quote=long)))

    def test_a_repeated_row_id_is_a_problem(self):
        self.assertIn("repeated", broken(lambda r: r["rows"][1].update(id="R1")))

    def test_a_gap_resting_on_an_unknown_row_is_a_problem(self):
        self.assertIn("rests", broken(lambda r: r["gaps"][0].update(rests_on=["R7"])))

    def test_a_gap_with_an_unknown_status_is_a_problem(self):
        self.assertIn("status", broken(lambda r: r["gaps"][0].update(status="FINE")))

    def test_a_blocked_entry_without_a_pmid_is_a_problem(self):
        self.assertIn("blocked", broken(lambda r: r["blocked"][0].pop("pmid")))

    def test_a_superseded_record_named_without_its_commit_is_a_problem(self):
        self.assertIn("supersedes", broken(lambda r: r.update(supersedes={"id": "T/0", "change": "More."})))
        whole = {"id": "T/0", "commit": "abc1234", "change": "More."}
        self.assertEqual(broken(lambda r: r.update(supersedes=whole)), "")


class Verify(unittest.TestCase):
    def check(self, change=lambda r: None, text=TEXT):
        record = copy.deepcopy(toy())
        change(record)
        return " ".join(measures.verify(record, {"PMC1": text}))

    def test_quotes_and_absences_hold_on_the_source_text(self):
        self.assertEqual(self.check(), "")

    def test_unusual_spaces_in_the_source_do_not_break_a_quote(self):
        self.assertIn("\u00a0", TEXT)
        self.assertEqual(self.check(), "")

    def test_a_quote_on_the_wrong_line_fails(self):
        self.assertIn("R1", self.check(lambda r: r["rows"][0].update(line=1)))

    def test_an_altered_quote_fails(self):
        self.assertIn("R1", self.check(lambda r: r["rows"][0].update(quote="The cone was longer at week 4.")))

    def test_a_changed_source_text_fails_on_its_hash(self):
        self.assertIn("sha256", self.check(text=TEXT + "\nextra"))

    def test_a_term_found_outside_the_excepted_lines_fails(self):
        self.assertIn("R2", self.check(lambda r: r["rows"][1]["absent"].update(except_lines=[])))

    def test_a_missing_text_is_reported(self):
        record = toy()
        self.assertIn("PMC1", " ".join(measures.verify(record, {})))


class Outputs(unittest.TestCase):
    def test_the_csv_has_one_citable_line_per_row(self):
        rows = list(csv.DictReader(io.StringIO(measures.csv_text(toy()))))
        self.assertEqual([r["id"] for r in rows], ["R1", "R2"])
        self.assertEqual((rows[0]["pmid"], rows[0]["pmcid"], rows[0]["figure"], rows[0]["line"]),
                         ("1", "PMC1", "Fig. 1", "2"))
        self.assertEqual(rows[1]["absent_patterns"], "\\bERG\\b")

    def test_the_page_names_every_row_gap_and_block(self):
        page = measures.markdown(toy())
        for token in ("R1", "R2", "G1", "PMID 2", "PMC1", "10.1/x"):
            self.assertIn(token, page)

    def test_a_gap_that_rests_on_no_row_prints_no_empty_brackets(self):
        record = toy()
        record["gaps"].append({"id": "G2", "status": "BLOCKED", "statement": "Not read.", "rests_on": []})
        page = measures.markdown(record)
        self.assertIn("G2", page)
        self.assertNotIn("()", page)

    def test_the_community_section_is_at_most_fifteen_lines(self):
        record = toy()
        record["gaps"] = [dict(record["gaps"][0], id=f"G{i}") for i in range(1, 40)]
        with self.assertRaises(ValueError):
            measures.markdown(record)
        lines = measures.section(measures.markdown(toy()), measures.SECTION)
        self.assertTrue(0 < len(lines) <= measures.LINES_MAX)

    def test_the_page_names_the_record_it_supersedes_and_what_changed(self):
        record = toy()
        record["supersedes"] = {"id": "T/0", "commit": "abc1234", "change": "Adds one source."}
        page = measures.markdown(record)
        self.assertIn("Supersedes `T/0` of commit `abc1234`. Adds one source.", page)
        self.assertNotIn("Supersedes", measures.markdown(toy()))


class Committed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = measures.load()

    def test_the_record_has_no_problems(self):
        self.assertEqual(measures.problems(self.record), [])

    def test_the_record_carries_the_identifier_of_the_module(self):
        self.assertEqual(self.record["id"], measures.ID)

    def test_every_line_of_the_table_carries_pmid_pmcid_and_locator(self):
        rows = list(csv.DictReader(io.StringIO(Path(measures.TABLE).read_text(encoding="utf-8"))))
        self.assertGreaterEqual(len(rows), 30)
        for row in rows:
            with self.subTest(row=row["id"]):
                self.assertRegex(row["pmid"], r"^\d+$")
                self.assertRegex(row["pmcid"], r"^PMC\d+$")
                self.assertTrue(row["figure"].strip())
                self.assertTrue(row["line"].strip() or row["absent_patterns"].strip())
                self.assertTrue(row["gap"].strip())

    def test_the_four_axes_are_all_present(self):
        axes = {row["axis"] for row in self.record["rows"]}
        self.assertLessEqual({"RNA", "STRUCTURE", "SOMA_COUNT", "FUNCTION"}, axes)

    def test_the_table_and_the_page_are_those_the_record_gives(self):
        self.assertEqual(Path(measures.TABLE).read_text(encoding="utf-8"), measures.csv_text(self.record))
        self.assertEqual(Path(measures.PAGE).read_text(encoding="utf-8"), measures.markdown(self.record))

    def test_no_row_comes_from_a_private_source(self):
        for source in self.record["sources"].values():
            self.assertTrue(source["license"].startswith("CC BY"), source)

    @unittest.skipUnless(TEXTS, "set RETINA_C5_TEXTS to a directory of the PMC texts to check the quotes")
    def test_every_quote_and_absence_holds_on_the_pmc_texts(self):
        self.assertEqual(measures.verify(self.record, measures.read_texts(TEXTS, self.record)), [])


if __name__ == "__main__":
    unittest.main()
