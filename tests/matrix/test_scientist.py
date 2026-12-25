"""Independent F1 studies with private directories and clean process replay."""

import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from retina_lab.core.identity import digest, encode
from retina_matrix import DATA, ROOT, bench, release
from retina_matrix.scientist import (
    ProtocolSpec,
    audit_study,
    design_study,
    evaluate_study,
    list_studies,
    preregister,
    propose_next,
    run_study,
)
from retina_matrix.scientist.analysis import analyze
from retina_matrix.scientist.protocol import NOTICE, parse


class ScientistTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory()))
        self.root = self.home / "scientist"
        self.uid = "independente"
        self.path = self.root / self.uid
        self.spec = design_study(self.uid, seed=51, model="rho", factor="chaperone")
        self.p = self.spec.as_dict()

    def execute(self, spec):
        preregister(self.root, spec)
        run = run_study(self.root, self.uid)
        return run, evaluate_study(self.root, self.uid)

    def test_closed_contract_and_budget(self):
        p = self.p
        for bad in [
            {"id": "../outra"},
            {"clinical_n": 5},
            {"evidence": "F3"},
            {"truth": 1},
            {"groups": [p["groups"][1]] * 2},
            {"n_per_group": 4, "technical": 10},
            {"n_per_group": 13},
            {"batches": True},
            {"times": [0, 0, 2]},
            {"seed": -1},
            {"times": [0, 2, math.inf]},
            {"models": ["energy"]},
            {"primary": p["primary"] | {"margin": 0.0001}},
            {"instrument": {"noise": 0}},
            {"instrument": {"lod": math.nan}},
            {"instrument": {"unit": "mmol/L"}},
            {"groups": [p["groups"][0], p["groups"][1] | {"glia": 1.01}]},
        ]:
            with self.subTest(change=bad), self.assertRaises(ValueError):
                ProtocolSpec(p | bad)
        for key, n in bench.cost(p).items():
            with self.subTest(limit=key), self.assertRaises(ValueError):
                ProtocolSpec(p | {"budget": p["budget"] | {key: n - 1}})
        with self.assertRaises(ValueError):
            parse('{"primary":{"time":2,"time":3}}')

    def test_immutable_preregistration_and_independent_hash(self):
        with self.assertRaises(ValueError):
            run_study(self.root, self.uid)
        record = preregister(self.root, self.spec)
        expected = record.pop("sha256")
        self.assertEqual(digest(encode(record)), expected)
        self.assertTrue(
            {"decision", "baseline", "interval", "sensitivity"} <= record["plan"].keys()
        )
        record["plan"].clear()
        record["units"].clear()
        self.p["groups"].clear()
        self.assertEqual(len(self.spec.as_dict()["groups"]), 2)
        run = run_study(self.root, self.uid)
        self.assertEqual(run["previous"], expected)
        self.assertTrue(run["blinded"])
        self.assertNotIn("allocation", run)
        with self.assertRaises(ValueError):
            run_study(self.root, self.uid)
        with self.assertRaises(ValueError):
            preregister(self.root, self.spec)
        file = self.path / "preregistration.json"
        # Recomputing the first hash still breaks the link to the run.
        changed = json.loads(file.read_bytes())
        changed["protocol"]["primary"]["margin"] = 0.9
        del changed["sha256"]
        changed["sha256"] = digest(encode(changed))
        file.chmod(0o600)
        file.write_text(json.dumps(changed, sort_keys=True, ensure_ascii=False, indent=2) + "\n")
        with self.assertRaisesRegex(ValueError, "run"):
            evaluate_study(self.root, self.uid)
        with self.assertRaises(ValueError):
            audit_study(self.root, self.uid, expected)

    def test_tampered_reading_refused_before_opening(self):
        preregister(self.root, self.spec)
        raw = run_study(self.root, self.uid)
        raw["readings"][0]["value"] = 0.99
        file = self.path / "run.json"
        file.chmod(0o600)
        file.write_bytes(encode(raw) + b"\n")
        with patch("retina_matrix.scientist.workflow._bench") as worker:
            with self.assertRaisesRegex(ValueError, "Integrity check failed for run"):
                evaluate_study(self.root, self.uid)
            worker.assert_not_called()
        # The receipt also checks all content after recomputing the local hash.
        del raw["sha256"]
        raw["sha256"] = digest(encode(raw))
        file.write_bytes(encode(raw) + b"\n")
        with self.assertRaisesRegex(ValueError, "Bench rejected the run or unblinding request"):
            evaluate_study(self.root, self.uid)
        self.assertFalse((self.path / "evaluation.json").exists())

    def test_rejected_calibration_preserves_blinding_and_cost(self):
        spec = ProtocolSpec(self.p | {"instrument": {"calibration_failure": 1}})
        preregister(self.root, spec)
        raw = run_study(self.root, self.uid)
        self.assertEqual(raw["cost"], bench.cost(self.p))
        self.assertFalse(raw["qc_passed"])
        with patch("retina_matrix.scientist.workflow._bench") as worker:
            result = evaluate_study(self.root, self.uid)
            worker.assert_not_called()
        self.assertTrue(result["blinded"])
        self.assertIsNone(result["allocation"])
        self.assertEqual(result["analysis"]["verdict"], "BLOQUEADO_POR_DADOS")
        self.assertIsNone(propose_next(self.root, self.uid)["protocol"])
        self.assertEqual(audit_study(self.root, self.uid)["status"], "PASS")

    def test_pseudoreplication_and_animal_budget(self):
        raw, result = self.execute(self.spec)
        self.assertEqual(sum(result["analysis"]["n"].values()), raw["cost"]["animals"])
        item = next(r for r in raw["readings"] if r["time"] == self.p["primary"]["time"])
        raw["readings"].append(item.copy())
        with self.assertRaisesRegex(ValueError, "Pseudoreplication"):
            analyze(self.p, raw, result["allocation"])

    def test_every_deviation_is_frozen_separately(self):
        spec = ProtocolSpec(self.p | {"models": list(bench.MODELS), "technical": 1})
        preregister(self.root, spec)
        run_study(self.root, self.uid)
        alternative = {
            "primary": self.p["primary"] | {"model": "tissue"},
            "hypothesis": "The glial marker increases compared with vehicle.",
        }
        with self.assertRaises(ValueError):
            evaluate_study(self.root, self.uid, explore=alternative)
        main = evaluate_study(self.root, self.uid)
        before = {f: f.read_bytes() for f in self.path.iterdir()}
        extra = evaluate_study(self.root, self.uid, explore=alternative)
        self.assertEqual(extra["classification"], "EXPLORATÓRIA")
        self.assertEqual(extra["allocation"], main["allocation"])
        branch = self.path / ("explore-" + extra["previous"])
        self.assertEqual(
            json.loads((branch / "amendment.json").read_bytes())["previous"], main["sha256"]
        )
        self.assertIn("EXPLORATORY", (branch / "report.md").read_text())
        self.assertEqual(before, {f: f.read_bytes() for f in before})
        self.assertEqual(list_studies(self.root)[0]["analysis"], main["analysis"])
        self.assertEqual(audit_study(self.root, self.uid)["files"], 8)
        with self.assertRaises(ValueError):
            evaluate_study(self.root, self.uid, explore=alternative | {"bootstrap": 501})

    def test_selector_confronts_fixed_predictions_in_fresh_animals(self):
        raw, main = self.execute(self.spec)
        plan = propose_next(self.root, self.uid)
        self.assertEqual(plan["previous"], main["sha256"])
        self.assertEqual(plan["wet_assay"], main["wet_assay"])
        self.assertGreater(plan["candidates"], 1)
        self.assertTrue(0 < plan["expected_bits"] <= math.log2(3) + 1e-12)
        self.assertEqual(plan["predictions"]["null"], 0)
        q = plan["protocol"]
        self.assertEqual(q["rivals"], plan["predictions"])
        self.assertNotEqual(q["seed"], self.p["seed"])
        for key, limit in self.p["budget"].items():
            self.assertEqual(q["budget"][key], limit - raw["cost"][key])
            self.assertLessEqual(plan["cost"][key], q["budget"][key])
        preregister(self.root, ProtocolSpec(q))
        run_study(self.root, q["id"])
        new = evaluate_study(self.root, q["id"])
        self.assertTrue(set(new["allocation"]).isdisjoint(main["allocation"]))
        a = new["analysis"]
        self.assertEqual(set(a["rival_mae"]), {"null", "constant", "proportional"})
        self.assertAlmostEqual(a["rival_mae"]["null"], a["baseline"]["null_mae"])

    def test_no_virtual_money_or_animals_after_exhaustion(self):
        self.execute(ProtocolSpec(self.p | {"budget": bench.cost(self.p)}))
        q = propose_next(self.root, self.uid)
        self.assertEqual(sum(q["remaining"].values()), 0)
        self.assertIsNone(q["protocol"])

    def test_cli_is_stdlib_only_and_replays_bitwise(self):
        script = """
from retina_matrix.scientist.cli import main
import sys
main(sys.argv[1:])
assert not any(k.startswith(('retina_lab.biology', 'retina_lab.adapters', 'retina_matrix.bench.__main__',
                             'retina_matrix.rho', 'retina_matrix.energy', 'retina_matrix.tissue',
                             'retina_matrix.progression')) for k in sys.modules)
"""

        def invoke(*args, check_imports=False):
            cli = ["-c", script] if check_imports else ["-m", "retina_matrix", "scientist"]
            raw = subprocess.check_output([sys.executable, "-S", *cli, *args], cwd=ROOT)
            return json.loads(raw)

        design = invoke("design", self.uid, "--seed", "74")
        file = self.home / "p.json"
        file.write_bytes(encode(design))
        for folder in (self.home, self.home / "fresh"):
            reg = invoke("preregister", file, "--home", folder)
            run = invoke("run", self.uid, "--home", folder, check_imports=True)
            final = invoke("evaluate", self.uid, "--home", folder, check_imports=True)
            for doc in (reg, run, final, invoke("propose", self.uid, "--home", folder)):
                self.assertEqual(
                    (doc["evidence"], doc["clinical_n"], doc["notice"]), ("F1", 0, NOTICE)
                )
                self.assertTrue(doc["domain"])
            self.assertEqual(invoke("list", "--home", folder)[0]["status"], "EVALUATED")
            self.assertEqual(
                invoke("audit", self.uid, "--expected", reg["sha256"], "--home", folder)["status"],
                "PASS",
            )
        for f in self.path.iterdir():
            self.assertEqual(
                f.read_bytes(), (self.home / "fresh" / "scientist" / self.uid / f.name).read_bytes()
            )
        report = self.path / "report.md"
        self.assertIn(
            "Next biological experiment to test or refute this prediction",
            report.read_text(),
        )
        report.chmod(0o600)
        report.write_text("tampered")
        with self.assertRaisesRegex(ValueError, "Replay"):
            audit_study(self.root, self.uid)

    def test_published_protocols_and_negative_controls(self):
        items = {row["id"]: row for row in list_studies(DATA / "studies")}
        self.assertEqual(
            {v["analysis"]["verdict"] for v in items.values()},
            {"CORROBORADO_IN_SILICO", "INCONCLUSIVO", "REFUTADO", "BLOQUEADO_POR_DADOS"},
        )
        negative = items["glia-cruzada"]
        self.assertLess(negative["analysis"]["ci"][1], negative["primary"]["margin"])
        self.assertGreater(negative["analysis"]["controls_ci"]["positive"][0], 0)
        self.assertEqual(items["estrutura-deriva"]["status"], "QC_FAILED")
        for row in items.values():
            self.assertEqual(row["evidence"], "F1")
            self.assertTrue(row["domain"] and row["wet_assay"])
            self.assertEqual(
                propose_next(DATA / "studies", row["id"])["wet_assay"], row["wet_assay"]
            )
        self.assertEqual(release.published("progression")["clinical_n"], 0)
        self.assertEqual(release.published("erg")["unit"], "µV e ms")
        self.assertIn("CPM", release.published("tissue")["unit"])
