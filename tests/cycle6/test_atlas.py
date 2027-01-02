"""C6-ATLAS/1: the atlas, the order of events (O03) and the recovery windows (O05). Invented rows are F1; stored tables are read as written."""

import csv
import json
import unittest

from retina_cycle6 import DATA, DOCS, RESULTS, atlas

PRODUCTS = DATA / "products"


def rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def line(**changes):
    base = dict(id="X-01", pmid="1", accession="none", litter_link="not stated", n_biological="6 per group (XYZ-02)", stage="P21", age_days="21",
                technology="", outcome="", extraction_axis="RNA", scale="tissue", state_axis="relative expression", value_kind="MEASURED", followed_unit="UNKNOWN")
    base.update(changes)
    return base


class Plan(unittest.TestCase):
    plan = atlas.plan()

    def test_the_plan_fixes_its_vocabularies(self):
        self.assertTrue(self.plan["id"].startswith("C6-") and self.plan["grade"] and "before any event" in self.plan["written"])
        self.assertEqual(len(self.plan["events"]["vocabulary"]), 9)
        self.assertEqual(len(self.plan["relations"]["types"]), 8)
        self.assertEqual(set(self.plan["reversibility_scale"]) - {"note"}, {"R0", "R1", "R2", "R3", "R_UNKNOWN"})
        self.assertEqual(len(self.plan["state_axes"]), 13)

    def test_zero_not_measured_unknown_and_not_applicable_are_four_things(self):
        kinds = [atlas.value_kind("RNA", d) for d in ("0", "not reported", "not extracted", "not applicable")]
        self.assertEqual(kinds, ["ZERO", "NOT_MEASURED", "UNKNOWN", "NOT_APPLICABLE"])
        self.assertEqual(atlas.value_kind("RNA", "not reported as a number"), "QUALITATIVE")
        self.assertEqual(atlas.value_kind("RNA", "lower"), "MEASURED")
        self.assertEqual(atlas.value_kind("DESIGN", "lower"), "NOT_APPLICABLE")


class Ages(unittest.TestCase):
    def test_stage_texts_are_read_on_their_own_clock(self):
        self.assertEqual(atlas.ages("P21"), [21])
        self.assertEqual(atlas.ages("PW4 and PW7"), [28, 49])
        self.assertEqual(atlas.ages("3 and 9 weeks"), [21, 63])
        self.assertEqual(atlas.ages("2, 3, 5, 7, 9, 12, 24 and 48 weeks"), [14, 21, 35, 49, 63, 84, 168, 336])
        self.assertEqual(atlas.ages("D85"), [85])
        self.assertEqual(atlas.ages("day 180"), [180])
        self.assertEqual(atlas.ages("all"), [])

    def test_months_are_not_converted(self):
        self.assertEqual(atlas.ages("2 weeks to 6 months"), [14])


class Observations(unittest.TestCase):
    table = atlas.observations()

    def test_the_87_author_lines_are_kept_as_written(self):
        claims = atlas.claims()
        author = [r for r in self.table if r["origin"] == "AUTHOR_STATEMENT"]
        self.assertEqual(len(claims), 87)
        self.assertEqual([r["id"] for r in author], [c["id"] for c in claims])
        self.assertEqual([r["estimate"] for r in author], [c["direction"] for c in claims])
        self.assertTrue(all(r["evidence_class"].startswith("author statement") for r in author))

    def test_project_numbers_sit_in_their_own_rows(self):
        mine = [r for r in self.table if r["origin"] == "PROJECT_RECALCULATION"]
        self.assertTrue(mine and all(r["id"].startswith("C6-P") and r["evidence_class"].startswith("F2") for r in mine))
        self.assertFalse({r["id"] for r in mine} & {c["id"] for c in atlas.claims()})

    def test_fields_not_extracted_are_marked_unknown_and_listed(self):
        for r in self.table:
            self.assertTrue(r["sex"].startswith(("UNKNOWN", "not stated")))
            self.assertIn("uncertainty", r["missing_fields"])
            self.assertNotIn("", (r["species"], r["model_key"], r["clock"], r["state_axis"], r["value_kind"], r["R"]))

    def test_no_individual_human_record(self):
        self.assertTrue(all("no individual record" in r["species"] for r in self.table if r["species"].startswith("human")))

    def test_a_layer_measure_fills_no_cone_axis(self):
        self.assertEqual(atlas.state_axis("STRUCTURE", "photoreceptor layers, rods and cones together", "ONL thickness"), "tissue, not cone-specific")
        self.assertEqual(atlas.state_axis("FUNCTION", "whole retina", "flash ERG"), "tissue, not cone-specific")
        self.assertEqual(atlas.state_axis("FUNCTION", "cone", "response"), "native cone current")
        self.assertEqual(atlas.state_axis("RNA", "cone class", "share of captured cells classed as cones"), "identity")


class Relations(unittest.TestCase):
    """F1: invented pairs of lines."""

    def test_the_rule_of_the_plan(self):
        kind = lambda a, b, **k: atlas.relation(a, b, **k)[0]
        self.assertEqual(kind(line(accession="GSE1"), line(pmid="2", accession="GSE1; GSE2")), "SAME_UNIT")
        self.assertEqual(kind(line(), line(id="X-03", litter_link="different animals: littermates")), "SAME_COHORT")
        self.assertEqual(kind(line(), line(id="X-03")), "SAME_COHORT")
        self.assertEqual(kind(line(), line(id="X-03", stage="P42", age_days="42", n_biological="not stated")), "UNKNOWN")
        self.assertEqual(kind(line(), line(id="Y-01", pmid="2")), "CROSS_STUDY")
        self.assertEqual(kind(line(), line(id="Y-01", pmid="2"), proof="separate colonies, recorded in file z"), "INDEPENDENT_VERIFIED")

    def test_the_same_genotype_and_age_do_not_join_two_studies(self):
        self.assertEqual(atlas.relation(line(), line(id="Y-01", pmid="2", stage="P21", age_days="21"))[0], "CROSS_STUDY")

    def test_stored_relations(self):
        stored = rows(PRODUCTS / "atlas" / "relations.csv")
        kinds = {frozenset((r["a"], r["b"])): r["relation"] for r in stored}
        self.assertEqual(kinds[frozenset(("KAR-06", "MUR-05"))], "CROSS_STUDY")
        self.assertEqual(kinds[frozenset(("KAR-06", "C6-P02"))], "SAME_UNIT")
        self.assertEqual(kinds[frozenset(("C6-P02", "C6-P03"))], "SAME_UNIT")
        self.assertEqual(kinds[frozenset(("KAR-04", "KAR-06"))], "SAME_COHORT")
        self.assertFalse(any(r["relation"] == "INDEPENDENT_VERIFIED" or r["independent"] == "yes" for r in stored))
        self.assertTrue(set(r["relation"] for r in stored) <= set(atlas.plan()["relations"]["types"]))


class Scale(unittest.TestCase):
    """F1: the scale can be reached by invented lines, so its emptiness in the atlas is a finding."""

    def test_each_level_is_reachable(self):
        cone = dict(state_axis="native cone current")
        self.assertEqual(atlas.r_scale(line(followed_unit="same cell", **cone), []), "R3")
        self.assertEqual(atlas.r_scale(line(followed_unit="same animal", **cone), []), "R2")
        structure, function = line(id="S", state_axis="outer segment"), line(id="F", **cone)
        self.assertEqual(atlas.r_scale(function, [structure, function]), "R1")
        self.assertEqual(atlas.r_scale(line(), [line()]), "R0")
        self.assertEqual(atlas.r_scale(line(age_days="UNKNOWN"), []), "R_UNKNOWN")
        self.assertEqual(atlas.r_scale(line(value_kind="NOT_APPLICABLE"), []), "NOT_APPLICABLE")

    def test_structure_and_function_from_two_sources_do_not_make_r1(self):
        structure, function = line(id="S", pmid="2", state_axis="outer segment"), line(id="F", state_axis="native cone current")
        self.assertEqual(atlas.r_scale(function, [structure, function]), "R0")

    def test_no_stored_line_is_above_r0(self):
        stored = rows(PRODUCTS / "atlas" / "observations.csv")
        self.assertTrue(set(r["R"] for r in stored) <= {"R0", "R_UNKNOWN", "NOT_APPLICABLE"})


def event(**changes):
    base = dict(id="E", model="m", event="A", clock="POSTNATAL_DAYS", last_age_without_change=None, first_age_with_change=10, censoring="LEFT_CENSORED", pmid="1", sources="X-01")
    base.update(changes)
    return base


class Events(unittest.TestCase):
    def test_every_age_comes_from_the_cited_source(self):
        claims = {c["id"]: c for c in atlas.claims()}
        for e in atlas.EVENTS:
            self.assertTrue(all(s in claims for s in e["sources"]), e)
            pmid = claims[e["sources"][0]]["pmid"]
            named = {a for c in claims.values() if c["pmid"] == pmid for a in atlas.ages(c["stage"])}
            cited = {a for s in e["sources"] for a in atlas.ages(claims[s]["stage"])}
            self.assertIn(e["first_with"], cited | named, e)
            if e["last_without"] is not None:
                self.assertIn(e["last_without"], cited, e)

    def test_events_named_as_not_measured_have_no_reading(self):
        read = {(e["model"], e["event"]) for e in atlas.EVENTS}
        for model, missing in atlas.NOT_MEASURED.items():
            self.assertFalse({(model, e) for e in missing} & read)

    def test_censoring(self):
        table = atlas.events()
        for e in table:
            if e["censoring"] == "LEFT_CENSORED":
                self.assertIsNone(e["last_age_without_change"])
            if e["censoring"] == "INTERVAL":
                self.assertLess(e["last_age_without_change"], e["first_age_with_change"])
            if e["censoring"] != "NOT_MEASURED":
                self.assertEqual((e["design"], e["note"]), ("CROSS_SECTIONAL", "first detection, not biological onset"))

    def test_the_edge_rule_on_invented_events(self):
        b = event(id="F", event="B", last_age_without_change=10, first_age_with_change=20, censoring="INTERVAL", pmid="2")
        one = atlas.edges([event(), b])
        self.assertEqual((one[0]["order"], one[0]["first"], one[0]["second"], one[0]["level"]), ("BEFORE", "A", "B", "BETWEEN_STUDIES"))
        self.assertEqual(atlas.edges([event(first_age_with_change=11), b])[0]["order"], "ORDER_INDETERMINATE")
        self.assertEqual(atlas.edges([event(), event(id="F", event="B")])[0]["order"], "ORDER_INDETERMINATE")
        self.assertEqual(atlas.edges([event(), dict(b, model="other")]), [])
        self.assertEqual(atlas.edges([event(), dict(b, clock="DIFFERENTIATION_DAYS")]), [])
        self.assertEqual(atlas.edges([event(), dict(b, event="A")]), [])

    def test_stored_edges_claim_no_order_inside_one_unit_and_no_cause(self):
        stored = rows(PRODUCTS / "O03" / "temporal_edges.csv")
        result = json.loads((RESULTS / "C6-ATLAS-1.json").read_text(encoding="utf-8"))
        self.assertTrue(all(r["same_unit"] == "no" and r["causal"].startswith("no") for r in stored))
        self.assertTrue(all(r["level"] in ("BETWEEN_AGE_GROUPS", "BETWEEN_STUDIES") for r in stored))
        levels = result["edges"]["before_by_level"]
        self.assertEqual((levels["SAME_CONE"], levels["SAME_RETINA"], levels["SAME_ANIMAL"]), (0, 0, 0))
        self.assertEqual(sum(r["order"] == "BEFORE" for r in stored), sum(levels.values()))

    def test_the_graph_holds_contradictions_and_missing_events(self):
        graphs = json.loads((PRODUCTS / "O03" / "precedence_graph.json").read_text(encoding="utf-8"))["graphs"]
        self.assertTrue(all(g["all_links_indirect"] for g in graphs.values()))
        self.assertIn("CONE_CURRENT_REDUCTION", graphs["rd10"]["not_measured"])
        self.assertEqual(graphs["P23H"]["edges"], [])
        both = next(e for e in atlas.EVENTS if e["sources"] == ["BEL-04", "BEL-05"])
        self.assertIn("opposite signs", both["basis"])


class Windows(unittest.TestCase):
    stored = rows(PRODUCTS / "O05" / "recovery_windows.csv")

    def test_no_window_is_estimated_and_each_names_its_missing_link(self):
        self.assertTrue(self.stored)
        for w in self.stored:
            self.assertEqual((w["window"], w["recovery_observed"], w["first_stage_with_documented_recovery"]), ("WINDOW_NOT_ESTIMABLE", "NO_LINE_OF_RECOVERY", "none"))
            self.assertTrue(w["missing_link"] and w["intervals_without_data"])
            self.assertIn("not a confirmed loss", w["absence_is"])

    def test_every_cited_line_exists_in_the_atlas(self):
        known = {r["id"] for r in rows(PRODUCTS / "atlas" / "observations.csv")}
        for w in self.stored:
            cited = (w["viability_lines"] + " " + w["function_lines"]).replace("none", "").split()
            self.assertTrue(set(cited) <= known, w["model"])

    def test_assisted_vision_is_kept_apart_from_native_recovery(self):
        kinds = json.loads((RESULTS / "C6-ATLAS-1.json").read_text(encoding="utf-8"))["recovery_kinds"]
        assisted = next(k for k in kinds["kinds"] if k["kind"] == "assisted vision")
        self.assertIn("does not establish restoration of the native cone current", assisted["needs"])
        self.assertTrue(all(k["lines_in_the_atlas"] == 0 for k in kinds["kinds"]))
        self.assertTrue(all("not extracted" in r["extent"] for r in kinds["records_named_not_extracted"]))


class Profiles(unittest.TestCase):
    sheets = json.loads((PRODUCTS / "atlas" / "cone_profiles.json").read_text(encoding="utf-8"))["profiles"]

    def test_a_sheet_from_several_experiments_says_so(self):
        for name, sheet in self.sheets.items():
            self.assertEqual(sheet["lines_from_different_experiments"], sheet["experiments"] > 1, name)
            if sheet["experiments"] > 1:
                self.assertIn("not the observed trajectory of one cell", sheet["warning"])
        self.assertTrue(self.sheets["rd10, day 21"]["lines_from_different_experiments"])

    def test_every_line_names_its_source_or_says_not_measured(self):
        known = {r["id"] for r in rows(PRODUCTS / "atlas" / "observations.csv")}
        fields = {"cell body integrity", "outer segment", "GNAT2", "metabolism", "function", "recovery"}
        for sheet in self.sheets.values():
            self.assertEqual({l["field"] for l in sheet["lines"]}, fields)
            for l in sheet["lines"]:
                self.assertTrue(l["line"] in known or (l["line"] == "none" and l["value"].startswith("NOT_MEASURED")))


class Result(unittest.TestCase):
    result = json.loads((RESULTS / "C6-ATLAS-1.json").read_text(encoding="utf-8"))

    def test_nothing_was_measured_in_the_same_animal_or_cell(self):
        self.assertEqual(self.result["matrix"]["pairs_in_the_same_animal_or_cell"], 0)
        pairs = rows(PRODUCTS / "atlas" / "never_measured_together.csv")
        self.assertTrue(all(p["same_animal_or_cell"] == "no" for p in pairs))
        self.assertEqual(len(pairs), self.result["matrix"]["pairs"])

    def test_the_expectation_of_the_plan_is_reported_with_its_outcome(self):
        self.assertEqual(self.result["expectation_of_the_plan"]["stated"], atlas.plan()["stated_before"])
        self.assertTrue(self.result["expectation_of_the_plan"]["held"])

    def test_a_fall_of_labelled_cells_is_not_classed_as_death(self):
        found = {s["situation"]: s["found"] for s in self.result["situations"]}
        self.assertEqual(found["loss confirmed by a count of cell bodies"], "NOT_OBSERVED_IN_THE_ATLAS")
        self.assertEqual(found["recovery observed"], "NOT_OBSERVED_IN_THE_ATLAS")
        self.assertEqual(found["fewer labelled cells (the loss of a label is not classed as death)"], "OBSERVED")

    def test_sources_count_once(self):
        self.assertEqual(len(self.result["overlap"]["sources_of_the_claims"]), 7)
        self.assertTrue(self.result["overlap"]["reuse_note"].startswith("docs/discovery/observatory/REVIEW.md:"))
        self.assertEqual(self.result["clinical_n"], 0)

    def test_the_page_exists_and_reports_the_empty_levels(self):
        text = (DOCS / "EVIDENCE_ATLAS.md").read_text(encoding="utf-8")
        for needle in ("WINDOW_NOT_ESTIMABLE", "same cone 0", "not a cause", "not the observed trajectory of one cell", "```mermaid"):
            self.assertIn(needle, text)
        self.assertNotIn("http", text)


if __name__ == "__main__":
    unittest.main()
