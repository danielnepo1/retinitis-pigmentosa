"""Simulator truth, sealed record, acceptance rules and the numbers of the report."""

from copy import deepcopy
import json
from math import log
from pathlib import Path
import re
from unittest import TestCase

import numpy as np

from retina_cone_m1 import DATA, PLAN, ROOT, bench, intake

DOCS = [ROOT / "docs/cone_m1" / name for name in ("PROTOCOL.md", "REPORT.md")]
SEALED = json.loads((DATA / "bench.json").read_bytes())


class Simulator(TestCase):
    def test_identities_partition_the_calls(self):
        x, t = bench.simulate(np.random.default_rng(3), "a", "WT", bench.settings("doublets", 0, 99)["WT"])
        self.assertTrue((t["cone"] <= t["pure"]).all() and (t["pure"] <= t["any"]).all())
        self.assertEqual(x.cells.shape[1], len(t["cone"]))
        self.assertEqual(x.genes, bench.GENES)

    def test_nuisance_values_move_within_locked_limits(self):
        for name in PLAN["bench"]["order"]:
            for seed in range(3):
                for arm, s in bench.settings(name, seed, 99).items():
                    base = PLAN["bench"]["base"][arm] | PLAN["bench"]["scenarios"][name].get("both", {})
                    base |= PLAN["bench"]["scenarios"][name].get(arm, {})
                    for key, width in PLAN["bench"]["jitter_log2"].items():
                        self.assertLessEqual(abs(np.log2(s[key] / base[key])), width)
        self.assertEqual(bench.settings("null", 0, 99)["RP"]["cone_log2"], {})

    def test_same_seed_same_library(self):
        a, b = (bench.simulate(np.random.default_rng(4), "a", "RP", bench.settings("base", 1, 99)["RP"])[0]
                for _ in range(2))
        self.assertEqual((a.cells != b.cells).nnz + (a.empty != b.empty).nnz, 0)


class Sealed(TestCase):
    def test_one_trial_matches_the_sealed_run(self):
        """The full replay is ``python -m retina_cone_m1 verify``. One scenario replays here."""
        n = PLAN["bench"]["replicates"]
        trials = [t | {"scenario": "base"} for t in SEALED["trials"] if t["scenario"] == "base"]
        self.assertEqual(len(trials), n)
        again = json.loads(json.dumps(bench.trial(("base", 0, SEALED["entropy"]))))
        self.assertTrue(bench.same(again, trials[0]), again)

    def test_summary_and_acceptance_follow_from_the_trials(self):
        out = json.loads(json.dumps(bench.summary(SEALED["trials"])))
        self.assertEqual(out, {k: v for k, v in SEALED.items() if k != "trials"})
        self.assertEqual((out["evidence"], out["clinical_n"], out["entropy"]), ("F1", 0, 582917))
        self.assertNotIn(out["entropy"], PLAN["bench"]["development_entropies"])

    def test_acceptance_can_fail(self):
        bad = deepcopy(SEALED["scenarios"])
        bad["null"]["status"] = {"PASS": 1}
        bad["base"]["methods"]["M1"]["recall"]["RP"] = 0.5
        out = bench.accept(bad)
        self.assertEqual((out["no_false_pass"], out["recall"]), ("FAILED", "FAILED"))

    def test_report_tables_are_the_sealed_numbers(self):
        text = DOCS[1].read_text(encoding="utf-8")
        for table in bench.tables(SEALED):
            self.assertIn(table, text)

        def percent(scenario, method, key):
            x = SEALED["scenarios"][scenario]["methods"][method][key]
            return [f"{100 * x[arm]:.0f}%" for arm in ("WT", "RP")]

        for sentence in (
                "the binary veto kept {} of the clean cones in WT and {} in RP".format(*percent("base", "veto", "recall")),
                "M1 kept {} and {}".format(*percent("base", "M1", "recall")),
                "calls {1} false cones in RP".format(*percent("acute", "votes", "false")),
                "{} of the called cones in WT and {} in RP are false".format(*percent("inner_cone", "M1", "false")),
                "{} of the WT cones and {} of the RP cones are mixed".format(*percent("doublets", "M1", "doublet")),
                "they are {} in WT and {} in RP".format(*percent("base", "M1", "doublet")),
                f"{SEALED['scenarios']['base']['status']['PASS']} of 10 `base` cohorts ended in PASS"):
            self.assertIn(sentence, text)
        missed = sum(SEALED["scenarios"][k]["status"].get("INDETERMINATE", 0)
                     for k in PLAN["bench"]["acceptance"]["core"] if k != "null")
        self.assertIn(f"{missed} of 70 cohorts ended INDETERMINATE", text)
        self.assertIn("vote rule kept {} and {}".format(*percent("base", "votes", "recall")), text)
        doublets = [[s["methods"][m]["doublet"]["WT"] for m in ("M1", "veto")] for s in SEALED["scenarios"].values()]
        self.assertIn(f"than the veto in {sum(a > b for a, b in doublets)} of 13 scenarios", text)
        self.assertEqual(set(SEALED["acceptance"].values()), {"PASS"})
        self.assertEqual(len(SEALED["acceptance"]), 11)
        covered = [s["methods"]["veto"]["covered"] for s in SEALED["scenarios"].values()]
        self.assertEqual(max(covered), 0)

    def test_recorded_aggregate_arithmetic(self):
        text = (ROOT / "docs/discovery/cycle3/SINGLECELL.md").read_text(encoding="utf-8")
        self.assertIn("| Primary or scaling | 15,344 / 10,974 | 167 / 570 |", text)
        self.assertIn("| Veto | 13,889 / 8,834 | 0 / 7 |", text)
        report = DOCS[1].read_text(encoding="utf-8")
        self.assertIn(f"{-log(7 / 570):.2f}", report)
        self.assertIn(f"{-log(1 - 0.05 ** (1 / 167)):.2f}", report)


class Documents(TestCase):
    def test_relative_links_exist(self):
        for path in DOCS:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith("https://"):
                    self.assertNotIn("#", link)
                    self.assertTrue((path.parent / link).resolve().exists(), link)

    def test_no_private_accession_and_no_archive(self):
        private = "PRJNA" + "707351"
        for folder in ("docs/cone_m1", "manifests/cone_m1", "retina_cone_m1", "tests/cone_m1"):
            for path in (ROOT / folder).rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts:
                    self.assertIn(path.suffix, (".py", ".md", ".json", ".sha256"))
                    self.assertNotIn(private, path.read_text(encoding="utf-8"))

    def test_design_reading_holds_no_result_and_admits_nothing(self):
        record = json.loads((DATA / "screen.json").read_bytes())
        locked = json.loads((DATA / "cohorts.json").read_bytes())
        self.assertEqual([x["accession"] for x in record["series"]], [x["accession"] for x in locked["screened"]])
        self.assertEqual((record["eligible"], record["counts_downloaded"]), ([], 0))
        report = DOCS[1].read_text(encoding="utf-8")
        for x in record["series"]:
            self.assertEqual((x["status"], x["decision"]), ("READ", "NOT_ELIGIBLE"))
            self.assertLessEqual({"!" + k for k in x["design"]}, set(intake.DESIGN))
            self.assertIn(f"| {x['accession']} | {x['samples']} samples", report)

    def test_network_record_holds_no_data(self):
        record = json.loads((DATA / "access.json").read_bytes())
        self.assertEqual({x["status"] for x in record["attempts"]}, {"BLOCKED"})
        self.assertFalse(any("design" in x or "counts" in x for x in record["attempts"]))
        self.assertEqual(Path(DATA / "access.json").parent, DATA)
