"""Estimators and adapters of the Cycle 5 battery, on synthetic cohorts. Grade F1."""

from dataclasses import replace
import os
from pathlib import Path
import unittest

import numpy as np

from retina_cycle5 import methods, simulate as sim

M1_ROOT = os.environ.get("RETINA_M1_ROOT", "")


def cohort(name, seed=11, cells=2500):
    s = sim.SCENARIOS[name]
    return sim.generate(replace(s, wt=replace(s.wt, cells=cells, empties=400),
                                rp=replace(s.rp, cells=cells, empties=400)), seed)


class Pooled(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.null, cls.deficit, cls.mixture = (cohort(n) for n in (
            "S00_null", "S01_uniform_deficit", "S02_latent_mixture"))

    def test_oracle_calls_are_the_true_cones_that_pass_quality_control(self):
        s = self.null[0]
        called = methods.classify(s, "oracle")["called"]
        self.assertTrue(np.all(np.char.startswith(s.label[called], "cone:")))
        self.assertGreater(called.sum(), 0.8 * np.char.startswith(s.label, "cone:").sum())

    def test_no_deficit_is_reported_when_nothing_changed(self):
        r = methods.pooled(self.null, "oracle")
        self.assertEqual((r["status"], r["verdict"]), ("ESTIMATE", "NO_DEFICIT"))
        self.assertLess(abs(r["S"]["mean"]), 0.25)

    def test_a_uniform_deficit_is_estimated_and_meets_both_registered_limits(self):
        r = methods.pooled(self.deficit, "oracle")
        self.assertEqual(r["verdict"], "DEFICIT")
        self.assertLess(abs(r["S"]["mean"] + 1.0), 0.75 * r["S"]["width"])
        self.assertLessEqual(r["G"]["high"], -0.25)

    def test_the_interval_has_a_width_and_names_the_animals_used(self):
        r = methods.pooled(self.deficit, "oracle")
        self.assertAlmostEqual(r["S"]["width"], r["S"]["high"] - r["S"]["low"])
        self.assertEqual(r["animals_used"], {"WT": 6, "RP": 6})

    def test_marker_votes_keep_fewer_wild_type_cones_because_of_ambient_rod_rna(self):
        r = methods.pooled(self.null, "votes")
        self.assertLess(r["coverage"]["WT"], r["coverage"]["RP"])

    def test_the_veto_removes_most_cones_where_ambient_rod_rna_is_high(self):
        r = methods.pooled(self.null, "veto")
        self.assertLess(r["coverage"]["WT"], 0.25)
        self.assertGreater(r["coverage"]["RP"], r["coverage"]["WT"])

    def test_too_few_animals_make_the_estimator_abstain(self):
        r = methods.pooled(self.deficit[:2] + self.deficit[6:8], "oracle")
        self.assertEqual(r["status"], "ABSTAIN")
        self.assertIn("FEWER_THAN_4_ANIMALS_PER_ARM", r["reasons"])

    def test_a_pool_below_the_floors_is_not_used(self):
        tiny = cohort("S12_few_cones")
        r = methods.pooled(tiny, "oracle")
        self.assertEqual(r["status"], "ABSTAIN")

    def test_a_hidden_mixture_gives_a_deficit_that_selection_could_buy_at_a_price_below_the_true_one(self):
        r = methods.pooled(self.mixture, "oracle")
        self.assertEqual(r["verdict"], "DEFICIT")
        self.assertEqual(r["state"]["verdict"], "SELECTION_BOUND")
        self.assertEqual(r["reading"], "DEFICIT_SELECTION_BOUNDED")
        self.assertGreater(r["selection_loss_min"], 0.10)
        self.assertLessEqual(r["selection_loss_min"], 0.75)

    def test_a_uniform_deficit_is_one_that_selection_could_buy_only_with_most_cones_missing(self):
        r = methods.pooled(self.deficit, "oracle")
        self.assertEqual(r["reading"], "DEFICIT_SELECTION_NEEDS_MOST_CONES")
        self.assertGreaterEqual(r["selection_loss_min"], 0.80)

    def test_without_a_shift_no_price_is_reported_as_shown(self):
        r = methods.pooled(cohort("S00_null", cells=4000), "oracle")
        self.assertEqual(r["state"]["verdict"], "NO_BOUND")

    def test_results_can_be_written_as_json(self):
        import json
        json.dumps(methods.pooled(self.deficit, "votes"))


class Flags(unittest.TestCase):
    def test_repressed_identity_markers_are_flagged_without_reading_an_outcome(self):
        r = methods.pooled(cohort("S04_marker_repression"), "votes")
        self.assertIn("MARKER_SHIFT", r["flags"])
        self.assertIn("CONE_TO_OTHER_SHIFT", r["flags"])

    def test_fewer_cones_for_the_same_inner_retina_is_flagged_whatever_its_cause(self):
        self.assertIn("CONE_TO_OTHER_SHIFT", methods.pooled(cohort("S07_fragile_cones"), "oracle")["flags"])

    def test_rod_death_alone_does_not_raise_that_flag(self):
        self.assertNotIn("CONE_TO_OTHER_SHIFT", methods.pooled(cohort("S00_null", cells=4000), "votes")["flags"])

    def test_a_shift_between_opsin_subtypes_is_flagged(self):
        self.assertIn("OPSIN_SHIFT", methods.pooled(cohort("S06_opsin_subtypes"), "oracle")["flags"])

    def test_unequal_depth_is_flagged(self):
        self.assertIn("DEPTH_ASYMMETRY", methods.pooled(cohort("S10_ambient_depth"), "oracle")["flags"])

    def test_a_clean_null_raises_no_flag_with_true_cones(self):
        self.assertEqual(methods.pooled(cohort("S00_null"), "oracle")["flags"], [])


class GateSix(unittest.TestCase):
    def test_the_registered_evaluator_scores_a_synthetic_cohort_in_its_synthetic_scope(self):
        r = methods.gate_six(cohort("S01_uniform_deficit"))
        self.assertIn(r["status"], {"REPLICATED_SELECTIVITY", "INDETERMINATE_NONIDENTIFIABLE",
                                    "REFUTED_MINIMUM", "BLOCKED_INPUT_INCOMPLETE"})
        self.assertEqual(r.get("scope", "F1"), "F1")
        self.assertTrue(r["register_id"].startswith("F1-"))

    def test_two_animals_per_arm_are_blocked_by_the_gate(self):
        r = methods.gate_six(cohort("S13_two_animals"))
        self.assertEqual(r["status"], "BLOCKED_INPUT_INCOMPLETE")


@unittest.skipUnless(M1_ROOT and Path(M1_ROOT, "retina_cone_m1").is_dir(),
                     "set RETINA_M1_ROOT to a checkout of pull request 21 to test the cone method adapter")
class MethodOne(unittest.TestCase):
    def test_the_adapter_returns_the_status_of_the_cone_method(self):
        r = methods.method_one(cohort("S01_uniform_deficit", cells=4000), M1_ROOT)
        self.assertIn(r["status"], {"PASS", "REFUTED", "INDETERMINATE", "BLOCKED"})
        self.assertIn("reasons", r)


if __name__ == "__main__":
    unittest.main()
