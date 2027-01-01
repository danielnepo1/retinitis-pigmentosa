"""T: C6-PANEL/1 and C6-SIGNALS/1 on small tables whose answer is known (F1), and the consistency of their stored results."""

from math import log2
import csv
import json
import unittest

from retina_cycle6 import DATA, RESULTS, panels, signals


def table(genes):
    columns = [f"s{i}" for i in range(6)]
    return dict(kind="array", totals=None, genes={g: dict(zip(columns, v)) for g, v in genes.items()}, note={}), \
        dict(control=columns[:3], case=columns[3:])


SETS = dict(A=dict(markers=["i1", "i2", "x1", "x2"], outcome=["o1", "o2"]), B=dict(markers=["i1", "i2"], outcome=["o1", "o2"]),
            C=dict(markers=["i1", "i2"], outcome=["o1", "o2", "x1", "x2"]))
RULE = dict(alpha="1/20", fraction="1/2", minimum_genes=2, floor=1.0)
FLAT, HALF = [2, 2, 2, 2, 2, 2], [2, 2, 2, 1, 1, 1]


class Decomposition(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(panels.token(-0.4, -0.1), "REFERENCE_DOMINANT")
        self.assertEqual(panels.token(-0.1, -0.4), "PANEL_DOMINANT")
        self.assertEqual(panels.token(-0.3, -0.2), "BOTH")
        self.assertEqual(panels.token(0.3, -0.2), "BOTH+OPPOSED")

    def test_two_steps_of_known_size(self):
        # Only the two genes that move between the sets fall by half in the cases.
        found = panels.decompose(*table(dict(i1=FLAT, i2=FLAT, x1=HALF, x2=HALF, o1=FLAT, o2=FLAT)), SETS, RULE)
        step = log2(0.75)   # mean of ratios 1, 1, 0.5, 0.5
        self.assertAlmostEqual(found["delta"]["A"], -step)
        self.assertAlmostEqual(found["delta"]["B"], 0.0)
        self.assertAlmostEqual(found["delta"]["C"], step)
        self.assertAlmostEqual(found["reference_step"]["value"], step)
        self.assertAlmostEqual(found["panel_step"]["value"], step)
        self.assertLess(found["sum_check"], 1e-12)
        self.assertEqual(found["token"], "BOTH")

    def test_no_step_when_the_moving_genes_do_not_change(self):
        found = panels.decompose(*table(dict(i1=FLAT, i2=FLAT, x1=FLAT, x2=FLAT, o1=HALF, o2=HALF)), SETS, RULE)
        self.assertAlmostEqual(found["reference_step"]["value"], 0.0)
        self.assertAlmostEqual(found["panel_step"]["value"], log2(0.75) - log2(0.5))
        self.assertAlmostEqual(found["delta"]["A"], -1.0)

    def test_a_missing_identity_gene_blocks_the_contrast(self):
        found = panels.decompose(*table(dict(i1=FLAT, x1=HALF, x2=HALF, o1=FLAT, o2=FLAT)), SETS, RULE)
        self.assertEqual(found["status"], "BLOCKED_INPUT_INCOMPLETE")
        self.assertIn("i2 is missing", found["why"])

    def test_no_gene_is_in_the_reference_and_in_the_outcome_of_one_reading(self):
        from retina_cycle6 import artifact_audit
        for name, one in panels.readings(artifact_audit.plan()).items():
            self.assertFalse(set(one["markers"]) & set(one["outcome"]), name)


class PanelResult(unittest.TestCase):
    found = json.loads((RESULTS / "C6-PANEL-1.json").read_text(encoding="utf-8"))

    def test_recorded_readings_are_the_recorded_counts(self):
        counts = self.found["reading_counts"]
        self.assertEqual(counts["A"]["R0_recorded"], dict(ARTIFACT=4, SURVIVES=0, INDETERMINATE=3))
        self.assertEqual(counts["C"]["R0_recorded"], dict(ARTIFACT=1, SURVIVES=0, INDETERMINATE=6))

    def test_steps_add_up_and_the_held_series_is_absent(self):
        self.assertEqual(self.found["contrasts_computed"], 7)
        self.assertEqual(self.found["held"], ["GSE281959"])
        for one in self.found["contrasts"]:
            self.assertNotEqual(one["dataset"], "GSE281959")
            self.assertAlmostEqual(one["reference_step"]["value"] + one["panel_step"]["value"], one["total"], places=5)
            self.assertAlmostEqual(one["delta"]["B"] - one["delta"]["A"], one["reference_step"]["value"], places=5)

    def test_nothing_is_called_significant(self):
        self.assertFalse(self.found["any_step_below_1_20_after_holm"])
        self.assertTrue(self.found["verdict"].startswith("none"))
        self.assertEqual(self.found["family_size"], 14)


class Signals(unittest.TestCase):
    found = json.loads((RESULTS / "C6-SIGNALS-1.json").read_text(encoding="utf-8"))

    def test_reference_token(self):
        context = dict(genes=dict(Arr3=dict(difference=0.5), Rxrg=dict(difference=-0.3), **{g: dict(difference=-1.0) for g in signals.GENES}))
        reference, candidates = signals.describe(context)
        self.assertEqual(reference["token"], "REFERENCE_DISCORDANT")
        self.assertAlmostEqual(candidates["Gnat2"]["relative"], -1.1)
        self.assertAlmostEqual(candidates["six-gene mean of C5-SORTED/1"]["difference"], -1.0)
        self.assertAlmostEqual(candidates["S = G - (C + P)/2 of the Observatory"]["difference"], 0.0)
        context["genes"]["Rxrg"]["difference"] = 0.4
        self.assertEqual(signals.describe(context)[0]["token"], "REFERENCE_CONCORDANT")
        context["genes"]["Rxrg"] = dict(state="missing")
        self.assertEqual(signals.describe(context)[0]["token"], "NOT_COMPUTABLE")

    def test_no_functional_claim(self):
        self.assertEqual(self.found["functional_level"], "BLOCKED_NO_PAIRED_FUNCTION")
        self.assertTrue(self.found["out_of_sample_error"].startswith("NOT_ESTIMABLE"))
        self.assertNotIn("proven compensation", json.dumps(self.found).lower())
        self.assertTrue(self.found["wording"].startswith("molecular pattern associated with the group; not a signature of function"))
        self.assertEqual({c["function"] for c in self.found["contexts"]}, {signals.NO_FUNCTION})

    def test_each_gene_faces_at_least_four_rivals(self):
        with open(DATA / "products/O02/rival_explanations.csv", newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 6 * len(signals.RIVALS))
        for gene in signals.GENES:
            mine = [r for r in rows if r["gene"] == gene]
            self.assertGreaterEqual(len(mine), 4)
            self.assertTrue(all(r["evidence"] and r["status"] in ("SUFFICIENT_ALONE", "ALIASED", "NOT_EXCLUDED", "EVIDENCE_AGAINST", "NOT_TESTABLE_HERE") for r in mine))
        self.assertTrue(all(r["status"] != "SUPPORTED" for r in rows if r["rival"] == "compensatory response"))

    def test_the_historical_values_of_the_six_genes(self):
        with open(DATA / "products/O02/compensation_evidence.csv", newline="", encoding="utf-8") as handle:
            rows = [r for r in csv.DictReader(handle) if r["context"].startswith("Sorted cones, rd1")]
        got = {r["gene"]: round(float(r["difference_log2"]), 3) for r in rows}
        self.assertEqual(got, dict(Gnat2=-0.960, Cnga3=0.096, Pde6c=3.172, Opn1mw=-0.061, Opn1sw=-2.418, Guca1b=-1.049))

    def test_candidates_table_has_every_candidate_in_every_context(self):
        with open(DATA / "products/O01/signature_candidates.csv", newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 8 * len(self.found["contexts"]))
        self.assertEqual({r["level"] for r in rows}, {"DESCRIPTIVE"})

    def test_synthetic_example_is_labelled_and_repeatable(self):
        stored = json.loads((DATA / "products/O01/synthetic_example_F1.json").read_text(encoding="utf-8"))
        self.assertEqual(stored["grade"], "F1")
        again = signals.loso(601, 0.8)
        self.assertAlmostEqual(again["mean_error_with_minus_without"], stored["informative"]["mean_error_with_minus_without"], places=6)
        self.assertLess(again["mean_error_with_minus_without"], 0)
        self.assertEqual(signals.loso(602, 0.0)["true_slope"], 0.0)


if __name__ == "__main__":
    unittest.main()
