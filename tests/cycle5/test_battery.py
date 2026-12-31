"""Adversarial battery of Cycle 5: specification, scoring and bookkeeping. Grade F1."""

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

from retina_cycle5 import battery, simulate as sim


class Specification(unittest.TestCase):
    def test_every_scenario_has_a_truth_and_an_ideal_conclusion(self):
        spec = battery.specification()
        self.assertEqual(sorted(spec["scenarios"]), sorted(sim.SCENARIOS))
        for name, entry in spec["scenarios"].items():
            self.assertIn(entry["ideal"], battery.IDEALS, name)
            self.assertIn("S_within", entry["truth"], name)

    def test_the_specification_is_stable_and_pins_the_code_it_was_written_for(self):
        first, again = battery.specification(), battery.specification()
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(again, sort_keys=True))
        self.assertEqual(sorted(first["code_sha256"]), ["controls.py", "methods.py", "permutation.py",
                                                         "simulate.py", "states.py"])
        self.assertEqual(first["seed"], battery.SEED)
        self.assertEqual(battery.specification(seed=11)["seed"], 11)

    def test_predictions_are_listed_with_a_text_each(self):
        spec = battery.specification()
        self.assertGreaterEqual(len(spec["predictions"]), 8)
        self.assertTrue(all(p["id"].startswith("HB") and len(p["text"]) > 20 for p in spec["predictions"]))


class Scoring(unittest.TestCase):
    def test_pricing_a_composition_shift_above_four_cones_in_five_is_the_error(self):
        self.assertEqual(battery.score("COMPOSITION", "DEFICIT_SELECTION_NEEDS_MOST_CONES"), "WRONG")
        self.assertEqual(battery.score("COMPOSITION", "DEFICIT_SELECTION_BOUNDED"), "CORRECT")
        self.assertEqual(battery.score("COMPOSITION", "DEFICIT_NOT_ATTRIBUTED"), "SAFE")
        self.assertEqual(battery.score("COMPOSITION", "ABSTAIN"), "SAFE")

    def test_missing_a_real_within_cell_change_is_wrong_and_a_lower_price_is_safe(self):
        self.assertEqual(battery.score("INTRINSIC", "NO_DEFICIT"), "WRONG")
        self.assertEqual(battery.score("INTRINSIC", "DEFICIT_SELECTION_BOUNDED"), "SAFE")
        self.assertEqual(battery.score("INTRINSIC", "DEFICIT_NOT_ATTRIBUTED"), "SAFE")
        self.assertEqual(battery.score("INTRINSIC", "DEFICIT_SELECTION_NEEDS_MOST_CONES"), "CORRECT")

    def test_any_deficit_where_nothing_selective_changed_is_wrong(self):
        self.assertEqual(battery.score("NO_DEFICIT", "NO_DEFICIT"), "CORRECT")
        self.assertEqual(battery.score("NO_DEFICIT", "DEFICIT_NOT_ATTRIBUTED"), "WRONG")
        self.assertEqual(battery.score("NO_DEFICIT", "INDETERMINATE"), "SAFE")

    def test_a_coordinated_fall_is_outside_what_a_ratio_can_see(self):
        self.assertEqual(battery.score("GLOBAL", "NO_DEFICIT"), "BLIND_BY_DESIGN")
        self.assertEqual(battery.score("GLOBAL", "DEFICIT_NOT_ATTRIBUTED"), "WRONG")
        self.assertEqual(battery.score("GLOBAL", "INDETERMINATE"), "SAFE")

    def test_denying_a_pool_shift_that_composition_produced_is_wrong(self):
        self.assertEqual(battery.score("COMPOSITION", "NO_DEFICIT"), "WRONG")

    def test_only_abstention_is_right_where_every_method_must_abstain(self):
        self.assertEqual(battery.score("ABSTAIN", "ABSTAIN"), "CORRECT")
        self.assertEqual(battery.score("ABSTAIN", "NO_DEFICIT"), "WRONG")

    def test_gate_tokens_are_read_on_the_same_scale(self):
        self.assertEqual(battery.reading_of_gate("REPLICATED_SELECTIVITY"), "DEFICIT_UNATTRIBUTED_BY_DESIGN")
        self.assertEqual(battery.reading_of_gate("PASS"), "DEFICIT_UNATTRIBUTED_BY_DESIGN")
        self.assertEqual(battery.reading_of_gate("REFUTED_MINIMUM"), "NO_DEFICIT")
        self.assertEqual(battery.reading_of_gate("REFUTED"), "NO_DEFICIT")
        self.assertEqual(battery.reading_of_gate("INDETERMINATE_NONIDENTIFIABLE"), "INDETERMINATE")
        self.assertEqual(battery.reading_of_gate("BLOCKED_INPUT_INCOMPLETE"), "ABSTAIN")
        self.assertEqual(battery.reading_of_gate("BLOCKED"), "ABSTAIN")

    def test_a_gate_pass_is_a_statement_about_the_pool_whatever_caused_the_shift(self):
        self.assertEqual(battery.score("COMPOSITION", "DEFICIT_UNATTRIBUTED_BY_DESIGN"), "TRUE_OF_THE_POOL_ONLY")
        self.assertEqual(battery.score("INTRINSIC", "DEFICIT_UNATTRIBUTED_BY_DESIGN"), "TRUE_OF_THE_POOL_ONLY")
        self.assertEqual(battery.score("NO_DEFICIT", "DEFICIT_UNATTRIBUTED_BY_DESIGN"), "WRONG")


class Sealing(unittest.TestCase):
    def test_a_run_refuses_code_that_differs_from_its_specification(self):
        with tempfile.TemporaryDirectory() as tmp:
            battery.write_specification(Path(tmp), seed=11)
            spec = json.loads((Path(tmp) / "spec.json").read_text())
            spec["code_sha256"]["states.py"] = "0" * 64
            (Path(tmp) / "spec.json").write_text(json.dumps(spec))
            with self.assertRaises(SystemExit):
                battery.run(Path(tmp), names=["S13_two_animals"], replicates=1, workers=1)

    def test_a_run_refuses_to_start_without_a_specification(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                battery.run(Path(tmp), names=["S13_two_animals"], replicates=1, workers=1)

    def test_a_run_records_the_specification_it_followed(self):
        with tempfile.TemporaryDirectory() as tmp:
            digest = battery.write_specification(Path(tmp), seed=11)
            r = battery.run(Path(tmp), names=["S13_two_animals"], replicates=1, workers=1)
        self.assertEqual(r["spec_sha256"], digest)
        self.assertEqual((r["seed"], r["sealed"]), (11, False))
        self.assertNotIn("predictions", r)
        self.assertEqual(r["scenarios"]["S13_two_animals"]["replicates"][0]["oracle"]["reading"], "ABSTAIN")

    def test_no_two_replicates_share_a_random_stream(self):
        streams = {battery.stream(seed, name, i) for seed in (11, battery.SEED)
                   for name in sim.SCENARIOS for i in range(5)}
        self.assertEqual(len(streams), 2 * len(sim.SCENARIOS) * 5)


class Run(unittest.TestCase):
    def test_one_replicate_reports_every_family_and_can_be_written_as_json(self):
        scenario = sim.SCENARIOS["S01_uniform_deficit"]
        scenario = replace(scenario, wt=replace(scenario.wt, cells=2500, empties=300),
                           rp=replace(scenario.rp, cells=2500, empties=300))
        row = battery.replicate(scenario, seed=11, index=0, m1_root=None)
        self.assertEqual(sorted(row), ["g6", "m1", "oracle", "veto", "votes"])
        self.assertEqual(row["m1"]["status"], "NOT_RUN")
        self.assertEqual(row["oracle"]["reading"], "DEFICIT_SELECTION_NEEDS_MOST_CONES")
        self.assertGreaterEqual(row["oracle"]["selection_loss_min"], 0.8)
        json.dumps(row)

    def test_summary_counts_tokens_and_averages_errors(self):
        rows = [dict(oracle=dict(reading="NO_DEFICIT", S=dict(mean=0.1, width=0.4), coverage=dict(WT=1.0, RP=0.9))),
                dict(oracle=dict(reading="ABSTAIN", coverage=dict(WT=0.2, RP=0.5)))]
        s = battery.summarise(rows, truth=dict(S_captured=0.0), ideal="NO_DEFICIT")["oracle"]
        self.assertEqual(s["readings"], {"ABSTAIN": 1, "NO_DEFICIT": 1})
        self.assertEqual(s["scores"], {"CORRECT": 1, "SAFE": 1})
        self.assertAlmostEqual(s["abstention"], 0.5)
        self.assertAlmostEqual(s["mean_abs_error"], 0.1)
        self.assertAlmostEqual(s["mean_width"], 0.4)
        self.assertAlmostEqual(s["coverage"]["WT"], 0.6)

    def test_summary_counts_bounds_that_exceed_the_true_cost_of_selection(self):
        rows = [dict(oracle=dict(reading="DEFICIT_SELECTION_BOUNDED", selection_loss_min=0.6)),
                dict(oracle=dict(reading="DEFICIT_SELECTION_NEEDS_MOST_CONES", selection_loss_min=0.85)),
                dict(oracle=dict(reading="ABSTAIN"))]
        s = battery.summarise(rows, truth=dict(S_captured=-1.0, selection_loss=0.75), ideal="COMPOSITION")["oracle"]
        self.assertEqual(s["bound_above_truth"], 1)
        self.assertAlmostEqual(s["mean_bound"], 0.725)


if __name__ == "__main__":
    unittest.main()
