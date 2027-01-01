"""The searches of the addendum C5-SORTED/1-A1: what they may ask, what they keep and what is stored."""
import csv
import json
import re
import unittest
from hashlib import sha256
from pathlib import Path

from retina_cycle5 import addendum_search as ad
from retina_cycle5 import sorted_cones as sc

ROOT = Path(__file__).resolve().parents[2]
COHORTS = ROOT / "manifests/cycle5/COHORT_ELIGIBILITY.csv"
ADDRESS = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def answer(value):
    return json.dumps(value).encode()


class Service:
    """Stands in for the services. It keeps every request and answers from the records it was given."""

    def __init__(self, found=None, summaries=None, european=None, texts=None, by_query=None):
        self.found, self.summaries = found or {}, summaries or {}
        self.european, self.texts, self.by_query = european or [], texts or {}, by_query or {}
        self.asked = []

    def __call__(self, url, data=None):
        self.asked.append((url, dict(data or {})))
        if "esearch" in url:
            ids = self.by_query.get((data["db"], data["term"]), self.found.get(data["db"], []))
            return answer({"esearchresult": {"count": str(len(ids)), "idlist": ids, "querytranslation": data["term"]}})
        if "esummary" in url:
            ids = data["id"].split(",")
            return answer({"result": dict({"uids": ids}, **{uid: self.summaries[uid] for uid in ids})})
        if "europepmc" in url:
            return answer({"hitCount": len(self.european), "resultList": {"result": self.european}})
        return self.texts.get(url)

    def summarised(self):
        return [uid for url, data in self.asked if "esummary" in url for uid in data["id"].split(",")]


def notes(searches=None):
    """The smallest notes that the rules of the run accept."""
    return {"id": ad.ID, "written": "2027-01-01", "deviations": [], "after_the_run": [{"about": "A", "text": "B."}],
            "novelty": {"labels": [{"label": "unknown", "claim": "A claim."}], "why": "Because.",
                        "searches": searches or [{"source": "S", "query": "q", "date": "2027-01-01", "status": "run",
                                                  "matched": 1, "returned": 1}],
                        "records_read": "none.", "closest": []},
            "not_checked": ["Everything else."]}


class Closed(unittest.TestCase):
    def test_the_series_held_for_the_owner_are_closed(self):
        for accession in ("GSE281959", "PRJNA1186154", "PRJNA1565336", "GSE355465"):
            self.assertIn(accession, ad.closed())

    def test_every_row_with_a_reserve_mark_is_closed(self):
        with COHORTS.open(encoding="utf-8") as handle:
            marked = [row["id"] for row in csv.DictReader(handle) if row["reserve"].strip()]
        self.assertEqual(len(marked), 10)
        for identifier in marked:
            self.assertIn(identifier, ad.closed())

    def test_a_series_has_the_number_geo_datasets_gives_it(self):
        self.assertEqual(ad.uid("GSE281959"), "200281959")
        self.assertEqual(ad.uid("GSE14"), "200000014")


class Kept(unittest.TestCase):
    def test_a_closed_series_is_listed_by_accession_only(self):
        one = {"accession": "GSE281959", "title": "A title", "summary": "A summary", "bioproject": "PRJNA1186154"}
        self.assertEqual(ad.series(one, ad.closed()), {"accession": "GSE281959", "closed": True})

    def test_a_series_of_a_closed_project_is_listed_by_accession_only(self):
        one = {"accession": "GSE999999", "title": "A title", "summary": "A summary", "bioproject": "PRJNA605144"}
        self.assertEqual(ad.series(one, ad.closed()), {"accession": "GSE999999", "closed": True})

    def test_an_open_series_keeps_design_fields_only(self):
        one = {"accession": "GSE161622", "title": "Cones", "summary": "Sorted cones.", "gdstype": "Expression profiling",
               "n_samples": 17, "pubmedids": [33847261], "pdat": "2021/01/20", "bioproject": "PRJNA1",
               "samples": [{"accession": "GSM1", "title": "P21 rd1 control cones 1"}], "ftplink": "ftp://x", "contact": "someone"}
        kept = ad.series(one, ad.closed())
        self.assertEqual(set(kept), {"accession", "title", "summary", "type", "n_samples", "pubmed", "date", "samples"})
        self.assertEqual(kept["samples"], ["P21 rd1 control cones 1"])
        self.assertEqual(kept["pubmed"], ["33847261"])

    def test_no_address_is_kept(self):
        one = {"accession": "GSE1", "title": "Cones", "summary": "Ask someone@example.org for the data.",
               "samples": [{"title": "owner: other@example.org"}]}
        self.assertIsNone(ADDRESS.search(json.dumps(ad.series(one, ad.closed()))))

    def test_an_article_keeps_its_identifiers(self):
        one = {"title": "A title.", "source": "Elife", "pubdate": "2021 Apr 13", "authors": [{"name": "Xue Y"}, {"name": "Wang SK"}],
               "articleids": [{"idtype": "pmid", "value": "33847261"}, {"idtype": "doi", "value": "10.7554/eLife.66240"},
                              {"idtype": "pmcid", "value": "PMC8081528"}]}
        kept = ad.article("8081528", one)
        self.assertEqual((kept["pmcid"], kept["pmid"], kept["doi"], kept["year"]), ("PMC8081528", "33847261", "10.7554/eLife.66240", "2021"))


class Asked(unittest.TestCase):
    def setUp(self):
        self.summaries = {"200161622": {"accession": "GSE161622", "title": "Cones", "bioproject": "PRJNA1"},
                          "8081528": {"title": "A title.", "pubdate": "2021", "articleids": [{"idtype": "pmid", "value": "33847261"}]}}
        self.european = [{"source": "MED", "id": "33847261", "pmid": "33847261", "pmcid": "PMC8081528", "title": "A title.", "pubYear": "2021"},
                         {"source": "MED", "id": "41324324", "pmid": "41324324", "pmcid": "PMC999", "title": "Reserved.", "pubYear": "2026"},
                         {"source": "PPR", "id": "PPR1", "title": "A preprint.", "pubYear": "2026"}]
        self.service = Service({"gds": ["200281959", "200161622"], "pmc": ["8081528"]}, self.summaries, self.european,
                               {ad.STORE.format(pmcid="PMC8081528"): b"Cones were FACS-sorted from rd1 retinas.\nReferences\nSorted cones."})
        self.record = ad.search(self.service, ad.closed())

    def test_a_closed_series_is_never_summarised(self):
        self.assertNotIn("200281959", self.service.summarised())
        self.assertIn("200161622", self.service.summarised())
        geo = [one for one in self.record["searches"] if one["service"] == "gds"]
        self.assertTrue(geo)
        for one in geo:
            self.assertEqual(one["closed_in_hits"], ["GSE281959"])
        self.assertEqual(self.record["series"]["GSE281959"], {"accession": "GSE281959", "closed": True})

    def test_every_search_keeps_its_query_its_date_and_its_counts(self):
        self.assertEqual([(one["label"], one["query"]) for one in self.record["searches"]],
                         [(one["label"], one["query"]) for one in ad.QUERIES])
        for one in self.record["searches"]:
            self.assertRegex(one["date"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertIsInstance(one["matched"], int)
            self.assertIsInstance(one["returned"], int)

    def test_no_request_carries_an_address_or_a_name_of_the_repository(self):
        sent = json.dumps(self.service.asked)
        self.assertIsNone(ADDRESS.search(sent))
        self.assertNotIn("email", sent.lower())
        self.assertNotIn("retinitis-pigmentosa", sent)

    def test_a_paper_with_a_reserve_mark_is_not_read(self):
        ad.read(self.service, self.record, ad.closed())
        self.assertFalse([url for url, _ in self.service.asked if "PMC999" in url])
        self.assertIn("PMC999", self.record["texts"]["closed"])
        self.assertNotIn("PMC999", self.record["articles"])

    def test_an_open_text_is_read_up_to_its_references(self):
        ad.read(self.service, self.record, ad.closed())
        found = self.record["articles"]["PMC8081528"]
        self.assertEqual((found["cone"], found["model"], found["wild"]), (1, 1, 0))
        self.assertEqual(self.record["texts"]["open"], 1)

    def test_an_article_outside_the_store_keeps_its_title_to_be_judged_by(self):
        words = next(one["query"] for one in ad.QUERIES if one["label"] == "P1")
        service = Service(summaries={"111": {"title": "A title behind a paywall.", "pubdate": "2019"}},
                          by_query={("pmc", words): ["111"]})
        record = ad.read(service, ad.search(service, ad.closed()), ad.closed())
        self.assertEqual(record["texts"]["not_open"], ["PMC111"])
        self.assertEqual(record["articles"]["PMC111"]["title"], "A title behind a paywall.")
        self.assertEqual(record["articles"]["PMC111"]["text"], "not open")

    def test_an_open_text_without_a_model_beside_sorted_cones_is_only_listed(self):
        words = next(one["query"] for one in ad.QUERIES if one["label"] == "P1")
        service = Service(summaries={"112": {"title": "Another title.", "pubdate": "2019"}}, by_query={("pmc", words): ["112"]},
                          texts={ad.STORE.format(pmcid="PMC112"): b"Cones were sorted from wild-type retinas."})
        record = ad.read(service, ad.search(service, ad.closed()), ad.closed())
        self.assertEqual(record["texts"]["open_without_a_model_sentence"], ["PMC112"])
        self.assertNotIn("PMC112", record["articles"])

    def test_a_hit_without_a_text_in_the_store_is_listed_by_title(self):
        self.assertEqual([one["id"] for one in self.record["without_pmcid"]], ["PPR:PPR1"])


class Evidence(unittest.TestCase):
    def test_sorted_cones_of_a_model_beside_wild_type_are_counted(self):
        found = ad.evidence("The retina is thin. GFP-labeled cones were FACS-sorted from rd1 and wild-type retinas for RNA-seq. Rods were sorted too.")
        self.assertEqual((found["cone"], found["model"], found["wild"]), (1, 1, 1))
        self.assertTrue(found["quotes"][0].startswith("GFP-labeled cones"))

    def test_the_sentence_before_or_after_may_name_the_model(self):
        found = ad.evidence("Retinas of rd10 mice were dissociated. Cones were then sorted by flow cytometry. Libraries were made.")
        self.assertEqual((found["cone"], found["model"], found["wild"]), (1, 1, 0))

    def test_a_model_three_sentences_away_does_not_count(self):
        found = ad.evidence("Retinas of rd10 mice were fixed. They were cut. They were stained. Cones were then sorted by flow cytometry.")
        self.assertEqual((found["cone"], found["model"]), (1, 0))

    def test_sorted_rods_are_not_sorted_cones(self):
        self.assertEqual(ad.evidence("Rods were sorted from rd1 retinas. Cones die later.")["cone"], 0)

    def test_the_reference_list_is_not_read(self):
        text = "Cones were counted.\nReferences\nSmith J. Sorted cones of rd1 mice. 2020."
        self.assertEqual(ad.evidence(ad.body(text))["cone"], 0)
        self.assertEqual(ad.body("No list here."), "No list here.")

    def test_a_heading_in_capitals_or_with_the_first_entry_ends_the_text(self):
        for heading in ("REFERENCES", "REFERENCES 1 Smith J Sorted cones of rd1 mice.",
                        "Reference information: J Clin Invest. 2025. 1 Smith J Sorted cones of rd1 mice."):
            text = "Cones were counted.\n" + heading + "\nSmith J. Sorted cones of rd1 mice."
            self.assertEqual(ad.evidence(ad.body(text))["cone"], 0, heading)

    def test_a_list_of_references_without_a_heading_is_not_read(self):
        text = ("Cones were counted in rd1 retinas.\n"
                "Smith J Jones K 2020 Sorted cones of rd1 and wild-type mice Exp Eye Res 82 3 10 16505381\n"
                "Brown A 2019 Purified cones of rd10 mice J Neurosci 5 1023 10.1523/JNEUROSCI.05-04-01023.1985 PMC6564988\n"
                "Green B 1995 Isolated cones of rd1 mice J Biol Chem 270 10.1074/jbc.270.1.1\n")
        self.assertEqual(ad.evidence(ad.body(text))["cone"], 0)

    def test_a_paragraph_that_ends_with_a_link_and_a_full_stop_is_read(self):
        text = "Cones were sorted from rd1 retinas at P21 (see the supplement; https://doi.org/10.1172/jci.insight.186338DS1)."
        self.assertEqual(ad.evidence(ad.body(text))["cone"], 1)
        self.assertEqual(ad.evidence(ad.body("Cones were sorted from rd1 retinas at P21"))["cone"], 1)

    def test_a_quote_is_short_and_at_most_three_are_kept(self):
        long = "Cones were sorted from rd1 retinas " + "and washed " * 60 + "twice."
        found = ad.evidence(" ".join([long] * 5))
        self.assertEqual(len(found["quotes"]), 3)
        self.assertTrue(all(len(quote) <= 300 for quote in found["quotes"]))


class Page(unittest.TestCase):
    def test_the_page_names_every_query_and_claims_nothing(self):
        record = ad.search(Service(), ad.closed())
        ad.read(Service(), record, ad.closed())
        searches = [{"source": one["source"], "query": one["query"], "date": one["date"], "status": "run",
                     "matched": one["matched"], "returned": one["returned"]} for one in record["searches"]]
        page = ad.markdown(notes(searches), record)
        for one in ad.QUERIES:
            self.assertIn(one["query"], page)
        self.assertIn("No claim of novelty is made.", page)
        self.assertIsNone(re.search(r"\bnovel\b", page, re.IGNORECASE))
        self.assertIn(ad.ID, page)

    def test_notes_that_say_more_than_a_search_can_show_are_refused(self):
        claimed = notes()
        claimed["novelty"]["labels"][0]["label"] = "new"
        with self.assertRaises(ValueError):
            ad.markdown(claimed, ad.search(Service(), ad.closed()))

    def test_notes_whose_counts_differ_from_the_record_are_refused(self):
        record = ad.search(Service(), ad.closed())
        ad.read(Service(), record, ad.closed())
        searches = [{"source": one["source"], "query": one["query"], "date": one["date"], "status": "run",
                     "matched": one["matched"] + 1, "returned": one["returned"]} for one in record["searches"]]
        with self.assertRaises(ValueError):
            ad.markdown(notes(searches), record)


class Custody(unittest.TestCase):
    """What is stored in the repository."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(ad.SEARCHES.read_text(encoding="utf-8"))
        cls.notes = json.loads(ad.NOTES.read_text(encoding="utf-8"))

    def test_the_stored_record_was_made_with_the_queries_of_the_module(self):
        self.assertEqual(self.record["id"], ad.ID)
        self.assertEqual([(one["label"], one["query"]) for one in self.record["searches"]],
                         [(one["label"], one["query"]) for one in ad.QUERIES])

    def test_no_closed_series_or_paper_is_in_the_stored_record(self):
        shut = ad.closed()
        self.assertEqual(sorted(shut), self.record["closed"])
        for accession, one in self.record["series"].items():
            if accession in shut or one.get("closed"):
                self.assertEqual(one, {"accession": accession, "closed": True})
        for one in self.record["articles"].values():
            self.assertNotIn("PMID:" + str(one.get("pmid")), shut)

    def test_the_stored_files_hold_no_address(self):
        for path in (ad.SEARCHES, ad.NOTES, ad.PAGE):
            self.assertIsNone(ADDRESS.search(path.read_text(encoding="utf-8")), path.name)

    def test_the_stored_notes_keep_the_rules_of_the_run(self):
        self.assertEqual(self.notes["id"], ad.ID)
        sc.checked(self.notes)
        self.assertEqual(self.notes["deviations"], [])
        for one in self.notes["novelty"]["labels"]:
            self.assertIn(one["label"], sc.LABELS)

    def test_the_stored_page_is_printed_from_the_stored_record_and_notes(self):
        self.assertEqual(ad.PAGE.read_text(encoding="utf-8"), ad.markdown(self.notes, self.record))

    def test_the_word_novel_stands_on_the_stored_page_only_in_the_title_of_an_article(self):
        titles = [one["title"].replace("|", "/") for one in self.record["articles"].values()]
        for line in ad.PAGE.read_text(encoding="utf-8").split("\n"):
            if re.search(r"\bnovel\b", line, re.IGNORECASE):
                mine = line
                for title in titles:
                    mine = mine.replace(title, "")
                self.assertTrue(line.startswith("| PMC"), line)
                self.assertIsNone(re.search(r"\bnovel\b", mine, re.IGNORECASE), line)

    def test_the_inventory_of_the_addendum_matches_its_files(self):
        lines = [line.split("  ", 1) for line in ad.INVENTORY.read_text(encoding="utf-8").splitlines() if line.strip()]
        listed = {name: digest for digest, name in lines}
        for path in (ad.SEARCHES, ad.NOTES, ad.PAGE, Path(ad.__file__), Path(__file__)):
            name = str(path.resolve().relative_to(ROOT))
            self.assertEqual(listed.get(name), sha256(path.read_bytes()).hexdigest(), name)

    def test_the_files_of_the_run_are_as_their_inventory_lists_them(self):
        inventory = ROOT / "manifests/cycle5/sorted/sorted.sha256"
        lines = [line.split("  ", 1) for line in inventory.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(lines), 6)
        for digest, name in lines:
            self.assertEqual(sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
