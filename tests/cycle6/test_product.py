"""The product layer of Cycle 6: command line, products inventory, Explorer, internal draft, closing pages (T12, T14 to T16, T20, T21, T26, T27)."""

import argparse
import contextlib
import csv
import io
import json
import re
import socket
import unittest
from unittest import mock

from retina_cycle6 import DATA, DOCS, RESULTS, ROOT, __main__ as cli, atlas, explorer, final, gates, manuscript, products

IDS = [f"O{n:02d}" for n in range(1, 11)]


def rows(path):
    with open(ROOT / path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(list(argv))
    return code, json.loads(out.getvalue())


class CommandLine(unittest.TestCase):
    def test_help_lists_every_command(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            cli.main(["--help"])
        for name in ("inventory", "audit", "panels", "atlas", "simulate", "prioritize", "report", "verify", "run", "explorer", "products", "search", "fetch"):
            self.assertTrue(name in out.getvalue(), name)

    def test_a_missing_input_is_blocked_with_the_argument_that_unblocks_it(self):
        code, out = run("panels")
        self.assertEqual((code, out["status"], out["module"]), (1, "BLOCKED", "panels"))
        self.assertIn("--inputs", out["detail"])

    def test_inputs_inside_the_repository_are_refused(self):
        code, out = run("panels", "--inputs", str(ROOT / "manifests"))
        self.assertEqual((code, out["status"]), (1, "BLOCKED"))
        self.assertIn("outside the repository", out["detail"])

    def test_an_unknown_product_fails_clearly(self):
        code, out = run("run", "--products", "O99")
        self.assertEqual((code, out["status"]), (1, "FAIL"))
        self.assertIn("O99", out["error"])

    def test_every_product_has_a_step_and_profiles_default_to_no_network(self):
        self.assertEqual(sorted(cli.STEPS), IDS)
        self.assertNotIn("search", cli.PROFILES["offline-minimal"] + cli.PROFILES["audit"])
        self.assertNotIn("prioritize", cli.PROFILES["offline-minimal"] + cli.PROFILES["audit"])


class OfflineAndDeterministic(unittest.TestCase):
    """T15 and T16: with every socket refused, the offline profile passes and leaves each stored file as it was."""

    def test_offline_profile_with_the_network_refused_changes_no_file(self):
        def refuse(*a, **k):
            raise AssertionError("the offline profile tried to open the network")
        args = argparse.Namespace(profile="offline-minimal", products=None, offline=True, inputs=None, matrix=None, date="2027-01-01", limit=None)
        with mock.patch.object(socket.socket, "connect", refuse), mock.patch.object(socket, "create_connection", refuse):
            out = cli.coordinate(args)
        self.assertEqual({k: v["status"] for k, v in out["modules"].items() if k != "verify"}, {k: "PASS" for k in out["modules"] if k != "verify"})
        self.assertEqual(out["files_changed_by_this_run"], [])
        self.assertEqual(out["modules"]["simulate-check"]["detail"]["mixture"], ["84", "36", "-48", 57.14])


class Products(unittest.TestCase):
    stored = json.loads((DATA / "cycle6_products.json").read_text(encoding="utf-8"))["products"]

    def test_the_ten_ids_appear_once_and_point_to_existing_files(self):
        self.assertEqual([p["id"] for p in self.stored], IDS)
        for p in self.stored:
            self.assertEqual(p["missing_files"], [], p["id"])
            self.assertTrue(all((ROOT / f).is_file() for f in p["output_files"]), p["id"])
            self.assertTrue((ROOT / "tests" / "cycle6" / p["test"].split("/")[-1]).is_file(), p["id"])
            for field in ("question", "code", "command", "allowed_inputs", "reproduction_level", "technical_state", "provenance", "evidence_class", "verdict", "limitation", "next_action", "source"):
                self.assertTrue(p[field], (p["id"], field))

    def test_a_partial_product_names_the_part_that_is_not_done(self):
        for p in self.stored:
            self.assertIn(p["technical_state"], products.STATES)
            open_parts = [v for v in p["components"].values() if not v.startswith("VERIFIED")]
            self.assertEqual(bool(open_parts), p["technical_state"] == "PARTIAL", p["id"])

    def test_observed_and_simulated_rows_are_counted_apart(self):
        by = {p["id"]: p for p in self.stored}
        self.assertEqual((by["O04"]["rows_observed"], by["O04"]["rows_simulated"] > 0), (0, True))
        for spec in products.SPEC:
            self.assertFalse(set(spec["observed"]) & set(spec["simulated"]))
            for path in spec["observed"]:
                self.assertFalse([r for r in rows(path) if str(r.get("grade", "")).startswith("F1")], path)
            self.assertEqual(by[spec["id"]]["rows_observed"], sum(len(rows(p)) for p in spec["observed"] if p.endswith(".csv")))

    def test_the_stored_file_is_what_the_code_writes(self):
        self.assertEqual(self.stored, json.loads(json.dumps(products.entries())))
        self.assertEqual(rows("manifests/cycle6/coverage.csv"), [{k: str(v) for k, v in r.items()} for r in products.coverage(products.entries())])
        self.assertEqual([r["product"] for r in rows("manifests/cycle6/coverage.csv")], IDS)


class Explorer(unittest.TestCase):
    page = (DOCS / "explorer" / "index.html").read_text(encoding="utf-8")
    template = (ROOT / "retina_cycle6" / "explorer_template.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)[1])

    def test_one_file_with_no_outside_resource(self):
        self.assertFalse("http" in self.template, "an outside address in the page")
        for word in ("fetch(", "XMLHttpRequest", "sendBeacon", "@import", "<link", "<img", "<iframe", "localStorage", "document.cookie"):
            self.assertFalse(word in self.template, word)
        self.assertTrue(self.page == self.template.replace("/*DATA*/", json.dumps(explorer.data(), sort_keys=True, ensure_ascii=False).replace("</", "<\\/")), "the built page is not the template with the current data")

    def test_structure_for_keyboard_and_small_screens(self):
        for needle in ('<html lang="en">', 'name="viewport"', 'role="tablist"', "ArrowRight", "focus-visible", "max-width: 480px", "aria-live", '$("caption"'):
            self.assertTrue(needle in self.template, needle)

    def test_the_synthetic_bench_is_marked_and_kept_apart(self):
        for needle in ("F1 SYNTHETIC BENCH", "Arbitrary units", "Restore example", "Cell quantity", "Recovered proportion", "Intensity per cell", "step by step"):
            self.assertTrue(needle in self.template, needle)
        self.assertEqual(self.data["mixture"], json.loads((DATA / "products" / "O04" / "mixture_demo.json").read_text(encoding="utf-8")))

    def test_the_mixture_example_keeps_levels_in_one_case_and_shares_in_the_other(self):
        mix = self.data["mixture"]
        self.assertEqual((mix["means"]["sample_1"], mix["means"]["sample_2"], mix["means"]["difference"], mix["means"]["relative_fall_per_cent"]), ("84", "36", "-48", 57.14))
        by = {x["name"]: x for x in mix["explanations_of_a_mean_of_36"]}
        self.assertEqual(by["composition only"]["levels"], [100, 20])
        self.assertEqual(by["levels only"]["counts"], [80, 20])

    def test_figures_agree_with_the_stored_tables(self):
        influence = json.loads((RESULTS / "C6-INFLUENCE-1.json").read_text(encoding="utf-8"))
        self.assertEqual([(g["gene"], g["difference"]) for g in self.data["genes"]], [(g["gene"], g["difference"]) for g in influence["I5_per_gene"]])
        self.assertTrue(all("retinas" in g["n"] for g in self.data["genes"]))
        self.assertEqual(self.data["windows"], rows("manifests/cycle6/products/O05/recovery_windows.csv"))
        self.assertEqual(self.data["edges"], rows("manifests/cycle6/products/O03/temporal_edges.csv"))

    def test_no_invented_map_cure_or_prognosis(self):
        text = self.template.lower()
        for word in ("probability of cure", "prognosis for", "your retina", "patient map"):
            self.assertFalse(word in text, word)
        self.assertTrue("nothing is interpolated" in text)


class Integration(unittest.TestCase):
    """T27: the products file, the Explorer and the final report say the same thing."""

    report = (DOCS / "FINAL_REPORT.md").read_text(encoding="utf-8")

    def test_states_agree_in_the_three_places(self):
        stored = {p["id"]: p["technical_state"] for p in Products.stored}
        self.assertEqual({p["id"]: p["state"] for p in Explorer.data["products"]}, stored)
        for key, state in stored.items():
            self.assertTrue(re.search(rf"\| {key} \| {state} \|", self.report), key)

    def test_the_plain_answers_are_the_same_text(self):
        for item in Explorer.data["home"]:
            self.assertTrue(item["a"] in self.report, item["q"])

    def test_gates_agree_and_the_independent_audit_is_not_claimed(self):
        self.assertEqual([g[0] for g in gates.GATES], [f"C6-{n}" for n in range(12)])
        self.assertTrue(all(g[2] in gates.STATUSES for g in gates.GATES))
        self.assertEqual({g[0]: g[2] for g in gates.GATES}["C6-9"], "BLOCKED")
        self.assertEqual([(g["gate"], g["status"]) for g in Explorer.data["gates"]], [(g[0], g[2]) for g in gates.GATES])
        for g in gates.GATES:
            self.assertTrue(re.search(rf"\| {g[0]} \| [^|]+ \| {g[2]} \|", self.report), g[0])
            self.assertTrue((DOCS / g[4]).is_file(), g[4])

    def test_the_report_does_not_call_the_cycle_complete(self):
        self.assertTrue("not complete in full" in self.report)
        self.assertFalse("fully complete" in self.report.lower())
        for n in range(1, 13):
            self.assertTrue(f"### {n:02d}. " in self.report, n)

    def test_closing_pages_are_what_the_code_writes(self):
        self.assertTrue(self.report == final.final_report(), "the stored final report is not what the code writes")
        self.assertTrue((DOCS / "INTERNAL_DRAFT.md").read_text(encoding="utf-8") == manuscript.text(), "the stored draft is not what the code writes")
        for name in ("PLAIN_LANGUAGE.md", "NEGATIVE_RESULTS.md", "VERIFICATION.md"):
            self.assertTrue((DOCS / name).is_file())

    def test_the_test_map_names_existing_files(self):
        self.assertEqual([t[0] for t in final.TESTS], [f"T{n:02d}" for n in range(1, 28)])
        for _, _, files in final.TESTS:
            self.assertTrue(all((ROOT / "tests" / "cycle6" / f.strip()).is_file() for f in files.split(";")))


class Draft(unittest.TestCase):
    """T26 on the internal draft."""

    page = manuscript.text()

    def test_the_draft_passes(self):
        self.assertEqual(manuscript.validate(self.page), [])

    def test_a_number_without_origin_is_found(self):
        broken = self.page.replace("in 7 of 9 contexts [S3].", "in 7 of 9 contexts.")
        self.assertNotEqual(broken, self.page)
        self.assertTrue(any("number without origin" in f for f in manuscript.validate(broken)))

    def test_a_number_only_in_the_abstract_is_found(self):
        broken = self.page.replace("## Introduction", "In total 123456 cells were read.\n\n## Introduction")
        self.assertTrue(any("abstract" in f for f in manuscript.validate(broken)))

    def test_a_missing_or_unconfirmed_citation_is_found(self):
        self.assertTrue(any("R9 has no reference" in f for f in manuscript.validate(self.page.replace("[R1]", "[R1] [R9]", 1))))
        self.assertTrue(any("not a confirmed record" in f for f in manuscript.validate(self.page, records={})))

    def test_f1_and_f2_in_one_statement_are_found(self):
        broken = self.page.replace("in 7 of 9 contexts [S3].", "in 7 of 9 contexts [S3] [S6].")
        self.assertTrue(any("F1 and F2" in f for f in manuscript.validate(broken)))

    def test_a_claim_of_originality_is_found(self):
        broken = self.page.replace("## Discussion\n", "## Discussion\n\nThis is shown for the first time.\n")
        self.assertTrue(any("originality" in f for f in manuscript.validate(broken)))

    def test_invented_authors_or_a_publication_claim_are_found(self):
        self.assertTrue(any("Authors" in f for f in manuscript.validate(self.page.replace(f"Authors: {manuscript.NOT_STATED}", "Authors: A. Person"))))
        self.assertTrue(any("publication claim" in f for f in manuscript.validate(self.page + "\nAccepted for publication.\n")))
        self.assertTrue(any("INTERNAL DRAFT" in f for f in manuscript.validate(self.page.replace("Status: INTERNAL DRAFT", "Status: article"))))

    def test_a_draft_cannot_be_registered_as_a_publication(self):
        with self.assertRaises(ValueError):
            manuscript.register_as_publication(self.page)
        entry = next(p for p in Products.stored if p["id"] == "O10")
        self.assertIn("not submitted, not published", entry["components"]["internal draft"])

    def test_every_number_of_the_results_is_read_from_a_file(self):
        facts = manuscript.facts()
        self.assertEqual((facts["contrasts"], facts["reference_dominant"], facts["below"], facts["subsets"]), (7, 6, 41, 63))
        self.assertTrue(all((ROOT / path).is_file() for path, _ in manuscript.SOURCES.values()))


class NoPromotion(unittest.TestCase):
    """T12 and T21 on the stored atlas."""

    table = rows("manifests/cycle6/products/atlas/observations.csv")

    def test_rna_is_never_read_as_protein_function_or_reversibility(self):
        rna = [r for r in self.table if r["extraction_axis"] == "RNA"]
        self.assertTrue(rna)
        for r in rna:
            self.assertNotIn(r["state_axis"], ("protein activity", "native cone current", "post-synaptic response", "behaviour", "final fate", "metabolism"), r["id"])
            self.assertIn(r["R"], ("R0", "R_UNKNOWN", "NOT_APPLICABLE"), r["id"])
        self.assertEqual(atlas.state_axis("RNA", "cone", "Gnat2 transcripts"), "relative expression")

    def test_no_line_is_given_a_clinical_grade(self):
        self.assertFalse([r["id"] for r in self.table if re.search(r"\bF[34]\b", r["evidence_class"])])

    def test_the_window_rule(self):
        status = lambda *a, **k: atlas.window_status(*a, **k)[0]
        self.assertEqual(status(False, False), "WINDOW_NOT_ESTIMABLE")                   # residual function only
        self.assertEqual(status(False, True), "WINDOW_NOT_ESTIMABLE")                    # one gain with no earlier worsening
        self.assertEqual(status(True, False), "WINDOW_NOT_ESTIMABLE")                    # the follow-up ends
        self.assertEqual(status(True, True, same_unit=False), "WINDOW_NOT_ESTIMABLE")    # two different animals
        self.assertEqual(status(True, True), "CANDIDATE_WINDOW_ONE_OBSERVATION")
        self.assertEqual(status(True, True, sustained=True), "CANDIDATE_WINDOW_SUSTAINED")
        for outcome in (atlas.window_status(True, False), atlas.window_status(True, True, sustained=True)):
            self.assertIn("irreversib", outcome[1])
            self.assertNotIn("IRREVERSIBLE", outcome[0])

    def test_stored_windows_follow_the_rule(self):
        for w in rows("manifests/cycle6/products/O05/recovery_windows.csv"):
            self.assertEqual(w["window"], atlas.window_status(False, False)[0])


if __name__ == "__main__":
    unittest.main()
