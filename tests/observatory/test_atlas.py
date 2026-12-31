"""Integrity, independence, missingness and numerical checks for the publication view."""
from copy import deepcopy
from hashlib import sha256
import json
from math import log2
from unittest import TestCase
from unittest.mock import patch

from retina_discovery import observatory as obs, revision
from retina_discovery import observatory_design as design
from scripts import observatory_export


class Observatory(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view = obs.atlas()
        cls.pins = obs.inventory()

    def validate(self, **changes):
        view = self.view | changes
        obs.validate(*(view[key] for key in ("shared", "sources", "hypotheses", "evidence", "structures")))

    def test_import_excludes_numbers_without_identifiers(self):
        text = ("PMID 35413909, pubmed.ncbi.nlm.nih.gov/35413909/ · PMID:25957687 "
                "NCT07408232 and 20261230 or PMC9006580")
        self.assertEqual(obs.extract_pmids(text), ["35413909", "25957687"])
        self.assertEqual(obs.extract_pmids(" ".join(p["url"] for p in self.view["sources"]["papers"]
                                                   if p["origin"] == "share")),
                         self.view["shared"]["linked_pmids"])

    def test_compare_share_reports_drift_without_echoing_body(self):
        shared = {"linked_pmids": ["35413909", "25957687"]}
        text = "Title and details. PMID 25957687 PMID 25957687 [new](https://pubmed.ncbi.nlm.nih.gov/41578023/)"
        self.assertEqual(obs.compare_share(text, shared), dict(matches_in_order=False, unique_pmids=2,
                         missing=["35413909"], unreviewed=["41578023"]))
        self.assertFalse(obs.compare_share("PMID 25957687 PMID 35413909", shared)["matches_in_order"])
        self.assertTrue(obs.compare_share("PMID 35413909 PMID 25957687", shared)["matches_in_order"])

    def test_corpus_and_sources(self):
        v = self.view
        self.assertEqual(len(v["evidence"]), 40)
        self.assertEqual(len(v["genes"]), 33)
        papers = v["sources"]["papers"]
        self.assertEqual(len(papers), 38)
        self.assertEqual(sum(bool(p["body_chars"]) for p in papers), 24)
        self.assertEqual(sum(p["origin"] == "share" and bool(p["matches"]) for p in papers), 13)
        obs.compare_indexes(v["sources"], self.pins)

    def test_ledger_and_estimands(self):
        self.assertEqual(self.view["clinical_n"], 0)
        states = self.view["ledger"]
        for key in ("D02", "G4", "G6", "Chen S02", "OCT-980"):
            self.assertEqual(states[key], "BLOCKED")
        self.assertEqual(states["D01"], "REFUTED")
        self.assertEqual(states["D03"], "F2")
        self.assertEqual({x["level"] for x in self.view["evidence"]},
                         {"F1", "F2", "Protocol", "Literature", "Review"})

    def test_no_promotion_or_unknown_source(self):
        for key, value in (("level", "F4"), ("refs", ["123"]), ("hypotheses", ["H6"]),
                           ("anatomy", ["unknown"]), ("n", ""), ("independent_unit", "")):
            rows = deepcopy(self.view["evidence"])
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate(evidence=rows)

    def test_two_constructions_have_the_same_captured_contrasts(self):
        experiment = self.view["design"]
        self.assertEqual((experiment["level"], experiment["eligible"], experiment["clinical_n"]), ("F1", False, 0))
        a, b = [experiment["scenarios"][key] for key in ("weights", "hidden")]
        self.assertEqual([a["census"]["absolute_G"], b["census"]["absolute_G"]], [-1, 0])
        for name, ratio in (("shared", 6/5), ("expanded", 9/10)):
            x, y = a["pools"][name], b["pools"][name]
            self.assertEqual(x["simulated"], y["simulated"])
            self.assertAlmostEqual(x["simulated"]["CP"], log2(ratio))
            self.assertEqual(x["predicted"], x["simulated"])
            self.assertEqual(y["predicted"]["CP"], 0)
            self.assertEqual(x["common"]["CP"], 0)
            self.assertEqual(y["common"], y["simulated"])
            self.assertEqual(x["common"]["GP"], y["common"]["GP"])

    def test_design_null_and_missing_coverage(self):
        for row in design.scenario(design.CONTROL)["pools"].values():
            for key in ("predicted", "simulated", "common"):
                self.assertEqual(set(row[key].values()), {0})
        with self.assertRaisesRegex(ValueError, "Missing stratum"):
            design.forecast([(4, 7, 5), (4, 3, 5)], [4, 0])
        with self.assertRaisesRegex(ValueError, "positive ratio"):
            design.contrasts([1, 0, 1], [1, 1, 1])

    def test_reused_data_cannot_lose_link(self):
        rows = deepcopy(self.view["evidence"])
        next(r for r in rows if r["id"] == "TREM-RNA")["links"] = []
        with self.assertRaisesRegex(ValueError, "reuse"):
            self.validate(evidence=rows)

    def test_reject_citation_identity_collision(self):
        for field in ("pmid", "pmcid", "doi"):
            sources = deepcopy(self.view["sources"])
            sources["papers"][1][field] = sources["papers"][0][field]
            with self.assertRaises(ValueError):
                self.validate(sources=sources)

    def test_acyclic_and_traceable(self):
        for row in self.view["hypotheses"]:
            obs.validate_graph(row)
            for path in row["sources"]:
                name, line = path.rsplit(":", 1)
                self.assertTrue((obs.ROOT / name).read_text().splitlines()[int(line)-1].strip())
            with self.assertRaises(ValueError):
                obs.validate_graph(row | {"edges": row["edges"] + [["functional", "cause"]]})

    def test_no_untracked_edition(self):
        past = revision.cycle_four_edition()
        latest = revision.observatory_edition()
        self.assertEqual(latest.keys() - past.keys(), revision.OBS_ADD)
        self.assertEqual({k for k in past if latest[k] != past[k]}, revision.OBS_REPLACE)
        active = revision.updates()
        for name in revision.OBS_ADD | revision.OBS_REPLACE:
            self.assertEqual(sha256((obs.ROOT/name).read_bytes()).hexdigest(), active[name])
        # The issue 19 layer replaces only its closed list and adds no path.
        self.assertEqual(active.keys() - latest.keys(), {"scripts/verify_phase2.py"} - latest.keys())
        self.assertEqual(latest.keys() - active.keys(), set())
        self.assertEqual({k for k in active if active[k] != latest.get(k)}, revision.I19_REPLACE)
        issue_lines = (obs.DATA/"issue19.sha256").read_text().splitlines()
        for bad in [issue_lines[:-1], issue_lines+issue_lines[:1],
                    issue_lines+["0"*64+"  docs/discovery/observatory/CAUSAL.md"],
                    issue_lines+["0"*64+"  ../other"]]:
            with self.assertRaises(ValueError):
                revision.issue19(latest, bad)
        lines = (obs.DATA/"observatory.sha256").read_text().splitlines()
        for bad in [lines[:-1], lines+lines[:1], lines+["0"*64+"  manifests/discovery/result.json"],
                    lines+["0"*64+"  ../other"], ["x"+lines[0][1:], *lines[1:]]]:
            with self.assertRaises(ValueError):
                revision.observatory(past, bad)

    def test_aggregate_pins_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "input changed"):
            obs.measurements(self.pins | {obs.EXPRESSION: "0"*64}, {"RHO"})

    def test_missing_cone_data_and_reversal(self):
        v = self.view["measurements"]["selections"]
        for key in ["strict", "veto"]:
            self.assertIsNone(v[key]["cone"]["genes"])
            self.assertIsNone(v[key]["rod_minus_cone"])
        self.assertLess(v["primary"]["rod_minus_cone"], 0)
        self.assertGreater(v["alternate"]["rod_minus_cone"], 0)
        self.assertTrue(all(r["cone"]["S"] < 0 for r in v.values() if r["cone"]["S"] is not None))

    def test_gene_and_age_maps(self):
        m = self.view["measurements"]
        self.assertEqual([r["age"] for r in m["prox1"]], [25, 35, 45, 60])
        self.assertLess(m["idua"][0]["difference"]*m["idua"][1]["difference"], 0)
        rows = {(r["geo"], r["cell"]): r for r in m["human"] if r["gene"] == "NXNL1"}
        self.assertGreater(rows["GSE137537","Rods"]["median"], rows["GSE137537","Cones"]["median"])
        self.assertLess(rows["GSE148077","Rods"]["median"], rows["GSE148077","Cones"]["median"])
        self.assertEqual(rows["GSE148077","Cones"]["n"], 6)
        self.assertTrue(all(r["low"] <= r["median"] <= r["high"] for r in m["human"]))

    def test_offline_same_data_and_script_safety(self):
        with patch.object(observatory_export, "atlas", return_value=self.view | {"trick":"</script>"}):
            payload = observatory_export.build().decode()
        embedded = payload.split('id="records">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), self.view | {"trick":"</script>"})
        self.assertNotIn("http://127.0.0.1", payload)
        self.assertNotIn("<script src", payload)
