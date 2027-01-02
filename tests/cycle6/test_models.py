"""Front 6D (O04, O06, O07): generator and evaluator apart, exact arithmetic, identifiability and the stored results."""

from fractions import Fraction as F
import copy
import csv
import inspect
import json
import re
import unittest

from retina_cycle6 import DATA, RESULTS, ROOT, custody, models, novelty
from retina_cycle6 import sim_evaluator as ev
from retina_cycle6 import sim_generator as gen

PRODUCTS = DATA / "products"


def rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class Separation(unittest.TestCase):
    def test_the_evaluator_cannot_see_the_truth(self):
        source = inspect.getsource(ev)
        self.assertNotIn("sim_generator", source)
        self.assertNotIn("truth", source.replace("no truth", ""))
        self.assertEqual(list(inspect.signature(ev.judge).parameters), ["table", "one", "rule"])

    def test_the_registered_rule_is_the_frozen_one(self):
        frozen = json.loads((ROOT / "manifests" / "cycle5" / "artifact" / "plan.json").read_text(encoding="utf-8"))["rule"]
        self.assertEqual(ev.registered_rule(), {k: frozen[k] for k in ("alpha", "fraction", "minimum_genes", "floor")})

    def test_sealed_and_recorded_seeds_are_refused(self):
        with self.assertRaises(custody.Refused):
            gen.allowed(20261231)
        for seed in gen.plan()["seeds"]["development"]:
            self.assertEqual(gen.allowed(seed), seed)

    def test_same_seed_same_tables(self):
        one = [t for t, _, _ in gen.stream("null", 3, 20270101, 3)]
        two = [t for t, _, _ in gen.stream("null", 3, 20270101, 3)]
        self.assertEqual(one, two)
        self.assertNotEqual(one, [t for t, _, _ in gen.stream("null", 3, 20270102, 3)])


class KnownAnswers(unittest.TestCase):
    def quiet(self):
        spec = copy.deepcopy(gen.plan())
        spec["generator"]["noise"] = dict(gene_log_sd=0.01, animal_cone_log_sd=0.01)
        return spec

    def verdict(self, name):
        import random
        table, one, truth = gen.draw(name, 3, random.Random(1), self.quiet())
        return ev.judge(table, one)[0], truth

    def test_a_deficit_of_the_outcome_survives(self):
        verdicts, truth = self.verdict("deficit_outcome_only")
        self.assertTrue(truth)
        self.assertEqual((verdicts["A_recorded"], verdicts["B_recorded"], verdicts["B_refit"]), ("SURVIVES",) * 3)

    def test_a_loss_of_cones_is_called_an_artifact(self):
        verdicts, truth = self.verdict("pure_composition")
        self.assertFalse(truth)
        self.assertEqual((verdicts["A_recorded"], verdicts["B_recorded"]), ("ARTIFACT", "ARTIFACT"))

    def test_the_twin_with_the_opposite_truth_gets_the_same_verdict(self):
        verdicts, truth = self.verdict("global_proportional")
        self.assertTrue(truth)
        self.assertEqual(verdicts["B_recorded"], "ARTIFACT")

    def test_the_adverse_scenarios_defeat_the_identity_reading(self):
        self.assertEqual(self.verdict("adverse_masked_deficit")[0]["B_recorded"], "ARTIFACT")
        self.assertEqual(self.verdict("adverse_false_signal")[0]["B_recorded"], "SURVIVES")

    def test_disagreeing_identity_genes_make_the_extension_abstain(self):
        verdicts, _ = self.verdict("marker_loss_with_composition")
        self.assertEqual((verdicts["B_refit"], verdicts["B_abstain"]), ("ARTIFACT", "INDETERMINATE"))

    def test_small_benchmark_is_complete_and_repeatable(self):
        one, summary = models.benchmark(limit=3)
        two, _ = models.benchmark(limit=3)
        self.assertEqual(one, two)
        self.assertEqual(len(one), 16 * 4 * 2)
        self.assertTrue(summary["partial"])
        for row in one:
            self.assertEqual(row["SURVIVES"] + row["ARTIFACT"] + row["INDETERMINATE"], row["n"])
            self.assertEqual(row["n"], 6)


class Mixture(unittest.TestCase):
    def test_the_numbers_of_the_mandate(self):
        m = models.mixture()["means"]
        self.assertEqual((m["sample_1"], m["sample_2"], m["difference"], m["relative_fall"], m["fixed_composition"]), ("84", "36", "-48", "4/7", "36"))
        self.assertEqual(m["relative_fall_per_cent"], 57.14)

    def test_every_explanation_gives_the_same_mean(self):
        for e in models.mixture()["explanations_of_a_mean_of_36"]:
            mean, _ = models.mixture_mean(e["counts"], [F(r) for r in e["recovered"]], e["levels"])
            self.assertEqual(mean, 36, e["name"])

    def test_capture_is_apart_from_count_and_level(self):
        mean, shares = models.mixture_mean([80, 20], [F(1, 16), 1], [100, 20])
        self.assertEqual((mean, shares), (36, [F(1, 5), F(4, 5)]))

    def test_the_demo_reads_no_result_file(self):
        source = inspect.getsource(models.mixture) + inspect.getsource(models.mixture_mean)
        self.assertNotIn("RESULTS", source)
        self.assertNotIn("open(", source)
        self.assertEqual(models.mixture()["grade"], "F1")


class Decomposition(unittest.TestCase):
    def setUp(self):
        self.designs = {tuple(d["channels"]): d for d in models.d02()["designs"]}

    def test_rank(self):
        self.assertEqual(models.rank([[1, 1, 1, 1]]), 1)
        self.assertEqual(models.rank([[1, 0], [2, 0], [0, 3]]), 2)

    def test_bulk_alone_identifies_nothing(self):
        d = self.designs[("Y",)]
        self.assertEqual((d["rank"], d["identified"]), (1, []))
        self.assertIn(["F_cancellation", "G_nothing"], d["collisions"])

    def test_counts_identify_only_the_count_term(self):
        self.assertEqual(self.designs[("Y", "K")]["identified"], ["C"])

    def test_counts_that_share_the_bias_lose_the_count_term(self):
        d = self.designs[("Y", "K_shared")]
        self.assertNotIn("C", d["identified"])
        self.assertIn(["A_rod_loss", "C_capture"], d["collisions"])

    def test_all_five_channels_identify_everything(self):
        d = self.designs[("Y", "K", "X", "Z", "W")]
        self.assertEqual((d["rank"], d["collisions"], d["not_identified"]), (4, [], []))

    def test_without_the_mixture_channel_regulation_and_mixture_collide(self):
        self.assertIn(["B_regulation", "D_mixture"], self.designs[("Y", "K", "X", "Z")]["collisions"])

    def test_imperfect_counts_widen_the_interval_until_it_holds_zero(self):
        intervals = models.d02()["imperfect_counts"]["intervals"]
        self.assertEqual([i["contains_zero"] for i in intervals], [False, True, True, True])


class SurvivalAndFunction(unittest.TestCase):
    def test_frame(self):
        self.assertEqual(models.quadrant(1, F(1, 2)), "SURVIVAL_PRESERVED+FUNCTION_REDUCED")
        self.assertEqual(models.quadrant(F(1, 2), 1), "SURVIVAL_REDUCED+FUNCTION_PRESERVED")
        self.assertEqual(models.quadrant(None, 1), "NOT_EVALUABLE")

    def test_four_conditions_fill_four_cells(self):
        frame = models.survival_function()
        self.assertEqual(len({c["quadrant"] for c in frame["conditions"]}), 4)
        by = {c["condition"]: c for c in frame["conditions"]}
        self.assertEqual(by["survival only"]["output_linear"], by["response only"]["output_linear"])
        self.assertEqual(by["both"]["summed_current"], F(1, 4))

    def test_counterexamples_are_arithmetic(self):
        c = {x["name"]: x for x in models.survival_function()["counterexamples"]}
        self.assertEqual(c["selective loss among unequal cones"]["response_per_remaining_cone"], (F(1, 2) * F(3, 2)) / F(1, 2))
        rescued = c["rescued cones that do not respond"]
        self.assertEqual(rescued["response_per_remaining_cone"], (F(1, 2) * F(1, 2)) / F(4, 5))
        self.assertEqual(rescued["summed_current"], F(1, 2) * F(1, 2))
        self.assertGreaterEqual(models.saturating(F(1, 2), F(1, 10)), models.PRESERVED)

    def test_no_published_source_fills_the_frame(self):
        found = models.not_evaluable()
        self.assertEqual(len(found), 7)
        self.assertEqual({r["quadrant"] for r in found}, {"NOT_EVALUABLE"})


class Pairs(unittest.TestCase):
    def setUp(self):
        self.rows = models.pairs()

    def test_fifteen_pairs_and_the_mixture(self):
        self.assertEqual(len(self.rows), 16)
        self.assertLessEqual({r["status"] for r in self.rows}, {"DISTINGUISHABLE_UNDER_ASSUMPTIONS", "INCONCLUSIVE_BY_UNCERTAINTY", "INDISTINGUISHABLE_IN_MODEL"})

    def test_nothing_is_separated_in_the_open_data(self):
        self.assertEqual({r["in_open_data"] for r in self.rows}, {"INDISTINGUISHABLE_IN_OBSERVED_DATA"})

    def test_a_pair_that_no_single_isolated_measure_separates(self):
        pair = next(r for r in self.rows if r["pair"] == "C6-MET | C6-PHOTO")
        self.assertEqual((pair["smallest_separating_set"], pair["single_isolated_measure_suffices"]), ("T", False))
        self.assertGreaterEqual(sum(not r["single_isolated_measure_suffices"] for r in self.rows), 2)

    def test_two_axes_needed_when_neither_alone_separates(self):
        pad = lambda a, b: (a, b) + (0,) * 7 + ("none",)
        one, two = {pad(-1, 0), pad(0, -1)}, {pad(-1, -1), pad(0, 0)}
        self.assertEqual(models.separating(one, two, ("Vr", "Pr")), [["Vr", "Pr"]])

    def test_optional_effects_only_widen_a_pattern_set(self):
        for name in models.HYPOTHESES:
            self.assertLessEqual(models.patterns(name, False), models.patterns(name, True))

    def test_the_change_of_the_table_is_on_record(self):
        self.assertIn("post hoc", models.ATTEMPTS[0]["change"])


class Profiles(unittest.TestCase):
    def setUp(self):
        self.rows, self.stability = models.profiles()

    def test_entries_and_labels(self):
        for row in self.rows:
            for axis in models.PROFILE_AXES:
                self.assertIn(row[axis], ("DIRECT", "INDIRECT", "DISCORDANT", "NO_DATA"))
                if row[axis] == "NO_DATA":
                    self.assertNotIn("normal", row[axis + "_note"].lower())
            self.assertIn(row["label"], models.PROFILE_AXES + ("RP-F", "INDETERMINATE"))

    def test_no_data_alone_never_gives_a_profile(self):
        for row in self.rows:
            if all(row[a] in ("NO_DATA", "DISCORDANT") for a in models.PROFILE_AXES):
                self.assertEqual(row["label"], "INDETERMINATE")

    def test_clustering_was_not_run(self):
        self.assertEqual(self.stability["rows_with_three_direct_axes"], 0)
        self.assertTrue(self.stability["clustering"].startswith("NOT_RUN"))
        self.assertIn("No person is classified", self.stability["not_a_subtype"])

    def test_an_unknown_claim_is_refused(self):
        saved = models.MATRIX[0]["entries"]["RP-C"]
        models.MATRIX[0]["entries"]["RP-C"] = ("INDIRECT", ["XXX-99"], "x")
        try:
            with self.assertRaises(KeyError):
                models.profiles()
        finally:
            models.MATRIX[0]["entries"]["RP-C"] = saved


class Hypotheses(unittest.TestCase):
    def setUp(self):
        self.map = json.loads((DATA / "models" / "hypotheses.json").read_text(encoding="utf-8"))

    def test_six_hypotheses_with_every_field(self):
        self.assertEqual(sorted(self.map["hypotheses"]), sorted(models.HYPOTHESES))
        for one in self.map["hypotheses"].values():
            for field in ("statement", "support", "contrary_or_limits", "unobserved", "indispensable_measurement", "would_weaken", "inconclusive",
                          "validity_by_model", "coexists_with", "conditional_decision"):
                self.assertTrue(one[field], field)

    def test_no_share_of_the_cause_is_given(self):
        text = json.dumps(self.map)
        self.assertIsNone(re.search(r"\d+\s*(%|per cent)", text))

    def test_every_source_is_on_record(self):
        records = json.loads(novelty.RECORDS.read_text(encoding="utf-8"))["records"]
        claims = models._claims()
        for one in self.map["hypotheses"].values():
            for s in one["support"]:
                self.assertIn(s["reading"], self.map["reading"])
                if s["source"].startswith("PMID "):
                    self.assertIn(s["source"][5:], records)
                elif s["reading"] == "CLAIM":
                    self.assertIn(s["source"], claims)
            for text in one["contrary_or_limits"]:
                for pmid in re.findall(r"PMID (\d+)", text):
                    self.assertIn(pmid, records)


class Stored(unittest.TestCase):
    def setUp(self):
        self.result = json.loads((RESULTS / "C6-MODELS-1.json").read_text(encoding="utf-8"))
        self.bench = rows(PRODUCTS / "O04" / "bias_benchmark.csv")

    def test_the_run_is_whole_and_within_budget(self):
        self.assertEqual(self.result["state"], "VERIFIED")
        self.assertFalse(self.result["benchmark"]["partial"])
        self.assertLessEqual(self.result["benchmark"]["readings_with_the_post_hoc_diagnostic"], 90000)
        self.assertEqual(len(self.bench), 128)
        self.assertEqual({(r["design"], r["n"]) for r in self.bench}, {("3v3", "2000"), ("5v5", "600")})
        self.assertEqual({r["grade"] for r in self.bench}, {"F1"})

    def test_denominators_and_intervals(self):
        for r in self.bench:
            self.assertEqual(int(r["SURVIVES"]) + int(r["ARTIFACT"]) + int(r["INDETERMINATE"]), int(r["n"]))
            self.assertLessEqual(float(r["wrong_low"]), float(r["wrong_rate"]))
            self.assertLessEqual(float(r["wrong_rate"]), float(r["wrong_high"]))
            self.assertEqual(sum(int(x.split(": ")[1].split("/")[0]) for x in r["wrong_by_seed"].split("; ")), int(r["wrong_calls"]))

    def test_the_twins_get_the_same_share_of_artifact(self):
        for key, v in self.result["benchmark"]["twin_scenarios"]["verdicts"].items():
            a, b = (F(v[k]) for k in ("global_proportional_ARTIFACT", "pure_composition_ARTIFACT"))
            self.assertLess(abs(a - b), F(4, 100), key)

    def test_the_worst_scenario_is_reported_for_each_rule(self):
        self.assertEqual(len(self.result["benchmark"]["worst"]), 8)
        for w in self.result["benchmark"]["worst"]:
            self.assertEqual(max(float(r["wrong_rate"]) for r in self.bench if (r["design"], r["rule"]) == (w["design"], w["rule"])), w["wrong_rate"])

    def test_the_flag_diagnostic_is_marked_post_hoc(self):
        flag = self.result["discordance_flag"]
        self.assertIn("post hoc", flag["status"])
        self.assertTrue(all(0.3 < r["rate"] < 0.6 for r in flag["rows"]))

    def test_stored_tables_match_the_code(self):
        self.assertEqual(json.loads((PRODUCTS / "O04" / "mixture_demo.json").read_text(encoding="utf-8"))["means"], models.mixture()["means"])
        stored = rows(PRODUCTS / "O07" / "identifiability.csv")
        self.assertEqual([(r["pair"], r["status"]) for r in stored], [(r["pair"], r["status"]) for r in models.pairs()])
        self.assertEqual(len(rows(PRODUCTS / "O06" / "mechanism_profiles.csv")), len(models.profiles()[0]))


if __name__ == "__main__":
    unittest.main()
