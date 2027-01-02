"""T: the stored results of Cycle 6 agree with each other, and nothing protected was changed."""

import json
import unittest

from retina_cycle6 import DATA, PLANS, RESULTS, ROOT, audit


def result(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


class Plans(unittest.TestCase):
    def test_every_plan_is_exploratory_or_a_check_and_is_pinned(self):
        listed = (DATA / "cycle6.sha256").read_text(encoding="utf-8")
        for path in sorted(PLANS.glob("*.json")):
            plan = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn(f"manifests/cycle6/plans/{path.name}", listed)
            self.assertTrue(plan["id"].startswith("C6-"))
            self.assertIn("grade", plan)
            grade = plan["grade"].lower()   # a plan of this cycle may name pre-registration only to deny it
            self.assertTrue("pre-registration" not in grade or "not an independent pre-registration" in grade)
        self.assertGreaterEqual(len(list(PLANS.glob("*.json"))), 3)

    def test_inventory(self):
        self.assertEqual(audit.check_inventory(), [])


class Audit(unittest.TestCase):
    def test_no_recorded_value_is_contradicted(self):
        summary = result("C6-AUDIT-1.summary.json")
        self.assertEqual(summary["tally"]["MISMATCH"], 0)
        self.assertEqual(summary["tally"]["INDETERMINATE_BY_ROUNDING"], 0)
        self.assertTrue(summary["knew_the_results"])
        self.assertIn("not an independent review", summary["name"])
        self.assertEqual(summary["targets"]["C5-SORTED/1"]["tally"]["MATCH"], 1081)
        self.assertEqual(summary["targets"]["C5-ARTIFACT/1"]["tally"]["MATCH"], 344)

    def test_failed_attempts_of_the_audit_are_kept(self):
        self.assertEqual([a["mismatches"] for a in result("C6-SORTED-AUDIT-1.json")["attempts"]][:2], [39, 2])
        self.assertEqual(result("C6-ARTIFACT-AUDIT-1.json")["attempts"][0]["mismatches"], 74)

    def test_the_table_has_one_row_per_compared_value(self):
        lines = (RESULTS / "audit_table.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines) - 1, result("C6-AUDIT-1.summary.json")["rows"])


class Refit(unittest.TestCase):
    def test_counts_of_the_recorded_procedure_are_the_recorded_ones(self):
        found = result("C6-REFIT-1A.json")["summary"]
        self.assertEqual(found["main"]["recorded"], dict(ARTIFACT=4, SURVIVES=0, INDETERMINATE=3))
        self.assertEqual(found["main"]["R0_recorded"], found["main"]["recorded"])
        self.assertEqual(found["identity_only"]["recorded"], dict(ARTIFACT=1, SURVIVES=0, INDETERMINATE=6))
        self.assertEqual(found["identity_only"]["R0_recorded"], found["identity_only"]["recorded"])

    def test_the_held_series_was_not_read(self):
        found = result("C6-ARTIFACT-AUDIT-1.json")
        self.assertEqual([h["dataset"] for h in found["held"]], ["GSE281959"])
        self.assertNotIn("GSE281959", {c["dataset"] for c in result("C6-REFIT-1A.json")["contrasts"]})

    def test_part_b_never_ran_the_sealed_seed(self):
        found = result("C6-REFIT-1B.json")
        self.assertEqual(found["seeds"], [11, 12])
        self.assertFalse(found["sealed_seed_run"])
        self.assertEqual(found["recorded_rows_reproduced_exactly"], found["rows_compared"])
        from retina_cycle6 import custody, states_refit
        with self.assertRaises(custody.Refused):
            states_refit.task((20261231, "S00_null", 0))


class Influence(unittest.TestCase):
    found = result("C6-INFLUENCE-1.json")

    def test_no_verdict_and_the_confounding_is_visible(self):
        self.assertTrue(self.found["verdict"].startswith("none"))
        self.assertEqual(self.found["label"], "strain-confounded F2")
        self.assertEqual(self.found["I11_design_rank"]["rank"], 2)
        self.assertEqual(self.found["clinical_n"], 0)

    def test_gene_contributions_sum_to_the_primary_difference(self):
        total = sum(g["contribution_to_primary"] for g in self.found["I1_contribution"])
        self.assertAlmostEqual(total, self.found["I3_declared_panels"]["all_six"]["primary"]["difference"], places=5)

    def test_sign_depends_on_the_genes_and_not_on_the_retinas(self):
        self.assertGreater(self.found["I3_declared_panels"]["without_Opn1sw"]["primary"]["difference"], 0)
        self.assertLess(self.found["I3_declared_panels"]["without_Pde6c"]["primary"]["difference"], 0)
        for scale in ("primary", "co_primary"):
            self.assertEqual(self.found["I4_retina_removal"][scale]["two_retinas"]["at_or_above_zero"], 0)
        self.assertEqual(self.found["both_groups_paired"]["primary"]["below_alpha"], 0)


class Protection(unittest.TestCase):
    def test_protected_folders_are_unchanged(self):
        changed = audit.protected_changes()
        if changed is None:
            self.skipTest("git is not available")
        self.assertEqual(changed, [])

    def test_review_register(self):
        found = json.loads((DATA / "review_pr24.json").read_text(encoding="utf-8"))
        self.assertEqual(found["handled"], 11)
        self.assertEqual(len({e["comment"] for e in found["entries"] if e["comment"]}), 11)
        for entry in found["entries"]:
            self.assertIn(entry["disposition"], ("FIXED_UNDER_NEW_IDENTIFIER", "CLARIFIED", "DISPUTED_WITH_EVIDENCE", "FIXED_IN_PLACE"))
            self.assertTrue((ROOT / entry["evidence"]).exists(), entry["evidence"])


if __name__ == "__main__":
    unittest.main()
