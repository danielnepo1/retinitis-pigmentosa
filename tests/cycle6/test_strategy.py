"""C6-STRATEGY/1: audit of the screen, contracts, O08 and O09. Synthetic inputs are F1; stored results are checked as written."""

from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import csv
import gzip
import json
import tempfile
import unittest

from retina_cycle6 import DATA, DOCS, RESULTS, ROOT, custody, models, novelty, strategy

PRODUCTS = DATA / "products"


def rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class Plan(unittest.TestCase):
    def test_plan_states_its_rules_before_the_tables(self):
        plan = strategy.plan()
        self.assertTrue(plan["id"].startswith("C6-") and plan["grade"] and "before" in plan["written"])
        self.assertEqual(len(plan["hypothesis_ranking"]["criteria"]), 8)
        self.assertEqual(tuple(plan["hypothesis_ranking"]["criteria"]), strategy.CRITERIA)
        self.assertEqual(plan["clinical_n"], 0)

    def test_the_planned_queries_name_no_reserved_material(self):
        for query in strategy.plan()["geo_search"]["queries"]:
            custody.check(query)

    def test_the_plan_said_in_advance_that_six_retinas_give_no_edge(self):
        self.assertEqual(F(2, 720) * 28, F(7, 90))
        self.assertGreater(F(7, 90), F(1, 20))
        self.assertIn("7/90", strategy.plan()["coexpression"]["stated_before"])


class Screen(unittest.TestCase):
    audit = json.loads((RESULTS / "C6-SCREEN-AUDIT-1.json").read_text(encoding="utf-8"))

    def test_counts_follow_from_the_frozen_table(self):
        table = rows(ROOT / "manifests" / "cycle5" / "COHORT_ELIGIBILITY.csv")
        self.assertEqual(self.audit["rows"], len(table))
        self.assertTrue(self.audit["counts_follow_from_the_table"])
        self.assertEqual(self.audit["eligible"], 0)
        self.assertEqual(self.audit["outcomes_opened"], 0)
        self.assertEqual(len(self.audit["blocked_by_data"]), sum(r["c5_class"] == "BLOCKED_BY_DATA" for r in table))

    def test_recall_and_the_lost_cohorts_add_up(self):
        rec = self.audit["recall"]
        self.assertTrue(all(rec["agrees_with_the_summary"].values()))
        self.assertEqual(len(self.audit["lost_known_cohorts"]), rec["held"] - rec["kept_and_labelled"])
        self.assertEqual(sum(self.audit["lost_by_step"].values()), len(self.audit["lost_known_cohorts"]))
        low, high = rec["wilson_95"]
        self.assertTrue(low < rec["kept_and_labelled"] / rec["held"] < high)

    def test_zero_eligible_is_not_read_as_absence(self):
        self.assertTrue(any("does not show that no eligible data exist" in line for line in self.audit["reading"]))

    def test_the_pattern_for_keys_that_were_not_read(self):
        self.assertTrue(strategy.UNREAD.search("genetic_modification") and strategy.UNREAD.search("genotype_variation") and strategy.UNREAD.search("isolate"))
        self.assertFalse(strategy.UNREAD.search("age") or strategy.UNREAD.search("bases") or strategy.UNREAD.search("collection_date"))


def matrix(folder, per_library, series_files):
    lines = ['!Series_supplementary_file\t"' + f + '"' for f in series_files]
    lines += ['!Series_relation\t"SRA: https://www.ncbi.nlm.nih.gov/sra?term=SRP000000"', '!Sample_title\t"a"\t"b"',
              '!Sample_data_processing\t"cellranger count (v3.0.1) was used"\t"cellranger count (v3.0.1) was used"',
              '!Sample_data_processing\t"Genome_build: GRCm38"\t"Genome_build: GRCm38"',
              "!Sample_supplementary_file_1\t" + "\t".join('"' + f + '"' for f in per_library)]
    target = Path(folder) / "GSE183206"
    target.mkdir()
    (target / "GSE183206_series_matrix.txt.gz").write_bytes(gzip.compress("\n".join(lines).encode()))


class G4(unittest.TestCase):
    """F1: two invented series records."""

    def state(self, per_library, series_files):
        with tempfile.TemporaryDirectory() as folder:
            matrix(folder, per_library, series_files)
            raw = (Path(folder) / "GSE183206" / "GSE183206_series_matrix.txt.gz").read_bytes()
            check = strategy.parse_g4_series_matrix(raw)
        return {i["item"].split(",")[0].split(" of ")[0]: i["state"] for i in check["items"]}, check

    def test_a_deposit_without_library_files_is_reported_as_missing(self):
        state, check = self.state(["NONE", "NONE"], ["ftp://x/aggr_filtered.h5"])
        self.assertEqual(state["raw feature-barcode matrix"], "NOT_DEPOSITED")
        self.assertEqual(state["mapping"], "NOT_DEPOSITED")
        self.assertEqual(len(check["smallest_missing_set"]), 2)
        self.assertEqual(state["raw reads"], "IN_THE_READ_ARCHIVE")

    def test_a_deposit_with_library_files_is_not_reported_as_missing(self):
        state, check = self.state(["ftp://x/a_raw.h5", "ftp://x/b_raw.h5"], ["ftp://x/aggr_filtered.h5", "ftp://x/aggregation.csv"])
        self.assertEqual(state["raw feature-barcode matrix"], "PER_LIBRARY_FILES_LISTED")
        self.assertEqual(state["mapping"], "CANDIDATE_FILE_LISTED")
        self.assertEqual(check["smallest_missing_set"], [])

    def test_the_stored_check_keeps_the_contract_blocked(self):
        stored = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))["contracts"]
        self.assertEqual(set(stored), {"D02", "G4", "G6"})
        self.assertTrue(all("unchanged" in c["state"] for c in stored.values()))
        self.assertEqual(stored["G4"]["check"]["per_library_supplementary_files"], [])
        self.assertIn("nothing was downloaded", stored["G4"]["check"]["source"]["note"])


class GeoCustody(unittest.TestCase):
    """F1: invented answers of the archive. A reserved series is listed and never asked for."""

    def test_a_reserved_series_is_listed_and_its_summary_is_not_requested(self):
        asked, original = [], novelty.get
        reserved, free = 200000000 + 281959, 200000000 + 999001

        def fake(url, name, offline=False):
            asked.append(url)
            if "esearch" in url:
                return json.dumps({"esearchresult": {"count": "2", "idlist": [str(reserved), str(free)]}}).encode()
            return json.dumps({"result": {"uids": [str(free)], str(free): {"accession": "GSE999001", "title": "invented", "n_samples": 3,
                                                                          "pdat": "2026/01/01", "gdstype": "x"}}}).encode()
        novelty.get = fake
        try:
            out = strategy.geo_search("2027-01-01")
        finally:
            novelty.get = original
        self.assertTrue(all(g["reserved_not_opened"] == ["GSE281959"] for g in out))
        self.assertTrue(all([r["accession"] for r in g["records"]] == ["GSE999001"] for g in out))
        self.assertFalse(any(str(reserved) in url for url in asked if "esummary" in url))

    def test_the_stored_search_kept_titles_and_counts_only(self):
        stored = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))["geo_search"]
        self.assertEqual(len(stored), 2)
        for g in stored:
            self.assertEqual(g["reserved_not_opened"], [])
            for record in g["records"]:
                self.assertEqual(set(record), {"accession", "title", "samples", "date", "kind", "in_the_screen_of_cycle5", "exposed_in_this_repository"})
                custody.check(record["accession"])


class Correlations(unittest.TestCase):
    def test_exact_p_of_a_perfect_order_of_four(self):
        rho, p = strategy._exact_p([1, 2, 3, 4], [10, 20, 30, 40])
        self.assertAlmostEqual(rho, 1.0)
        self.assertEqual(p, F(2, 24))

    def test_a_constant_side_gives_no_value(self):
        self.assertEqual(strategy._exact_p([1, 1, 1, 1], [1, 2, 3, 4]), (None, None))

    def test_the_stored_table_has_no_edge_and_says_why(self):
        table = rows(PRODUCTS / "O08" / "coexpression_edges.csv")
        stored = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))["coexpression"]
        self.assertEqual(len(table), stored["pairs_computed"])
        self.assertTrue(all(r["edge"] == "False" and int(r["n"]) >= 4 and "post hoc" in r["grade"] for r in table))
        self.assertTrue(stored["network"].startswith("UNAVAILABLE"))
        self.assertFalse(any(g["an_edge_is_possible"] for g in stored["groups"].values()))
        for r in table:
            self.assertGreaterEqual(F(r["holm_p"]), F(r["p"]))
            self.assertGreater(F(r["holm_p"]), F(1, 20))

    def test_the_atlas_is_not_counted_as_examined(self):
        stored = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))["human_atlas"]
        self.assertTrue(all(v == 0 for v in stored["examined_by_cycle6"].values()))
        self.assertEqual(stored["marker_specificity"], "NOT_COMPUTED")
        first = rows(PRODUCTS / "O08" / "public_reference_coverage.csv")[0]
        self.assertEqual((first["units_examined_by_cycle6"], first["used_for"]), ("0", "metadata only"))

    def test_reused_datasets_are_not_called_independent(self):
        table = rows(PRODUCTS / "O08" / "studies_used_more_than_once.csv")
        self.assertTrue(table and all(int(r["uses"]) > 1 and r["independent_evidence"].startswith("no") for r in table))


class HypothesisTable(unittest.TestCase):
    table = strategy.hypothesis_evidence()

    def test_every_hypothesis_appears_once_in_every_context(self):
        seen = [(r["context"], r["hypothesis"]) for r in self.table]
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(set(seen), {(c, h) for c in strategy.CONTEXTS for h in models.HYPOTHESES})

    def test_no_data_is_kept_apart_from_evidence_against(self):
        for r in self.table:
            levels = [r[c] for c in strategy.CRITERIA]
            if r["state"] == "INSUFFICIENT_DATA":
                self.assertEqual((r["biological_origins"], set(levels), r["ranks_above"]), (0, {""}, "not ranked: no data"))
            else:
                self.assertGreaterEqual(r["biological_origins"], 1)
                self.assertTrue(all(isinstance(v, int) and 0 <= v <= 3 for v in levels))
                self.assertTrue(r["main_doubt"] and r["observation_that_would_invert"])

    def test_ranking_is_dominance_within_a_context_only(self):
        by = {(r["context"], r["hypothesis"]): r for r in self.table}
        for (context, name), r in by.items():
            if r["state"] != "EVALUATED":
                continue
            for other in r["ranks_above"].split():
                if other == "none":
                    continue
                low = by[(context, other)]
                self.assertTrue(all(r[c] >= low[c] for c in strategy.CRITERIA))
                self.assertIn(name, low["ranks_below"].split())
                self.assertNotIn(name, low["ranks_above"].split())

    def test_synthetic_results_enter_no_level(self):
        self.assertTrue(all("F1 enters no level" in r["grade"] for r in self.table))
        self.assertFalse(any("C6-MODELS" in r["origins"] for r in self.table))

    def test_cited_claims_exist_in_the_extraction_of_cycle5(self):
        import re
        known = {r["id"] for r in rows(ROOT / "manifests" / "cycle5" / "measures" / "CONE_MEASURES.csv")}
        cited = set()
        for _, _, origins, _, favour, contrary, _, _ in strategy.EVIDENCE:
            cited |= set(re.findall(r"\b(?:TOM|KAR|BEL|CEL|ELI|ROS|MUR)-\d+\b", " ".join(origins) + favour + contrary))
        self.assertTrue(cited and cited <= known, cited - known)

    def test_the_stored_table_is_the_computed_one(self):
        stored = rows(PRODUCTS / "O09" / "hypothesis_evidence.csv")
        self.assertEqual([(r["context"], r["hypothesis"], r["state"], r["ranks_above"]) for r in stored],
                         [(r["context"], r["hypothesis"], r["state"], r["ranks_above"]) for r in self.table])


class MeasurementTable(unittest.TestCase):
    table, order = strategy.measurement_priority()

    def test_the_count_of_pairs_is_recomputed_from_the_model(self):
        for r in self.table:
            self.assertEqual(r["pairs_separated"], len(strategy._separated(r["axes"].split(" + "))))
            self.assertTrue(r["count_note"] if r["pairs_separated"] == 0 else not r["count_note"])

    def test_separation_never_uses_optional_effects(self):
        for a, b in combinations(models.HYPOTHESES, 2):
            strict = {tuple(p) for p in models.patterns(a, False)} & {tuple(p) for p in models.patterns(b, False)}
            self.assertEqual(f"{a} | {b}" in strategy._separated(models.AXES), not strict)

    def test_the_frontier_holds_exactly_the_rows_nothing_dominates(self):
        vector = lambda r: (r["pairs_separated"], r["access"], r["independence"], r["relative_cost"])
        for r in self.table:
            beaten = any(all(a >= b for a, b in zip(vector(o), vector(r))) and vector(o) != vector(r) for o in self.table)
            self.assertEqual(r["id"] in self.order["frontier"], not beaten)

    def test_orders_are_complete_and_both_queues_are_used(self):
        ids = sorted(r["id"] for r in self.table)
        self.assertTrue(all(sorted(o) == ids for o in self.order["orders"].values()))
        self.assertEqual({r["queue"] for r in self.table}, {"IMMEDIATE_COMPUTATION", "FUTURE_COLLABORATION"})
        self.assertIn("not a probability", self.order["note"])

    def test_every_row_says_what_would_change_the_choice(self):
        self.assertTrue(all(r["rival_predictions"] and r["result_that_would_change_the_choice"] and r["access_dependency"] for r in self.table))


class Paths(unittest.TestCase):
    sheets = json.loads((DATA / "strategy" / "paths.json").read_text(encoding="utf-8"))

    def test_ten_sheets_with_every_field(self):
        fields = {"id", "name", "question", "prior_result", "existing_resource", "missing_data", "discriminates", "feasibility",
                  "external_dependencies", "decision_that_would_change", "stop_reason", "status", "queue", "levels"}
        self.assertEqual([p["id"] for p in self.sheets["paths"]], [f"{i:02d}" for i in range(1, 11)])
        for p in self.sheets["paths"]:
            self.assertEqual(set(p), fields)
            self.assertTrue(all(0 <= v <= 3 for v in p["levels"].values()) and len(p["levels"]) == 7)

    def test_both_queues_and_the_executed_path_are_marked(self):
        order = strategy.paths_order()
        self.assertTrue(order["queues"]["IMMEDIATE_COMPUTATION"] and order["queues"]["FUTURE_COLLABORATION"])
        self.assertEqual(order["status"]["07"], "EXECUTED")
        self.assertTrue(all(sorted(o) == sorted(order["status"]) for o in order["orders"].values()))

    def test_nothing_was_sent_and_no_name_was_invented(self):
        text = json.dumps(self.sheets)
        self.assertIn("not sent", self.sheets["draft_request"])
        self.assertIn("none is invented", self.sheets["draft_request"])
        self.assertFalse(any(word in text for word in ("Dear Dr", "Sincerely", "@")))

    def test_blocked_items_are_not_negative_results(self):
        blocked = [a for a in self.sheets["access_inventory"] if a["state"].startswith("BLOCKED")]
        self.assertGreaterEqual(len(blocked), 4)
        self.assertTrue(all(a["minimum"] for a in self.sheets["access_inventory"]))

    def test_every_hypothesis_has_a_conditional_decision(self):
        hyp = json.loads((DATA / "models" / "hypotheses.json").read_text(encoding="utf-8"))["hypotheses"]
        hyp = hyp if isinstance(hyp, dict) else {h["id"]: h for h in hyp}
        self.assertEqual(set(hyp), set(models.HYPOTHESES))
        self.assertTrue(all(h["conditional_decision"] for h in hyp.values()))


class Pages(unittest.TestCase):
    def test_the_three_pages_exist_and_claim_nothing_new(self):
        for name in ("COHORT_ELIGIBILITY.md", "ACCESS_GAPS.md", "PRIORITIES.md"):
            text = (DOCS / name).read_text(encoding="utf-8")
            self.assertGreater(len(text), 1000)
            plain = text.lower().replace("novelty", "")  # the identifier C6-NOVELTY/1 is a name, not a claim
            self.assertFalse(any(word in plain for word in novelty.FORBIDDEN), name)

    def test_the_four_questions_are_answered_with_their_search(self):
        stored = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))["questions"]
        self.assertEqual(len(stored), 4)
        self.assertTrue(all(q["searched"] and q["answer"].startswith(("UNKNOWN", "NOT_FOUND", "Label of the recorded search")) for q in stored))

    def test_positions_are_not_probabilities(self):
        text = (DOCS / "PRIORITIES.md").read_text(encoding="utf-8")
        self.assertIn("not a probability", text)
        self.assertIn("INSUFFICIENT_DATA", text)


if __name__ == "__main__":
    unittest.main()
