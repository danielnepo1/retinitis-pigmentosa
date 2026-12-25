"""Caixa-preta da bancada sintética, inclusive sem pacotes de site."""

import importlib
import json
import subprocess
import sys
import unittest
from collections import Counter
from statistics import fmean

from retina_lab.core.identity import digest, encode
from retina_matrix import ROOT, bench


def protocol(**settings):
    vehicle = {
        "name": "veiculo",
        "role": "negative",
        "genotype": "mutant",
        "chaperone": 0,
        "stress": 0,
        "glia": 0,
        "start": 1,
        "end": 3,
    }
    treatment = dict(vehicle, name="exposto", role="treatment", chaperone=1, stress=1, glia=1)
    p = {
        "id": "bancada",
        "groups": [vehicle, treatment],
        "seed": 705,
        "batches": 3,
        "n_per_group": 12,
        "technical": 2,
        "models": list(bench.MODELS),
        "times": [0, 2, 4],
        "instrument": bench.DEFAULT_INSTRUMENT | settings,
    }
    return dict(p, budget=bench.cost(p))


class BenchTests(unittest.TestCase):
    def call(self, p, action="run", *, denied=False, **args):
        proc = subprocess.run(
            [sys.executable, "-S", "-m", "retina_matrix.bench"],
            cwd=ROOT,
            check=False,
            capture_output=True,
            input=encode(dict(action=action, protocol=p, **args)),
            timeout=10,
        )
        if denied:
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertNotIn(b"Traceback", proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, encode(json.loads(proc.stdout)))
        return json.loads(proc.stdout)

    def test_blind_boundary_and_balanced_blocks(self):
        with self.assertRaises(ImportError):
            importlib.import_module("retina_matrix.bench.__main__")
        p = protocol()
        raw = self.call(p)
        self.assertEqual(raw.keys(), {"readings", "qc", "cost"})
        for g in p["groups"]:
            self.assertNotIn(g["name"], encode(raw).decode())
        self.assertEqual(len(raw["qc"]), 12)
        for qc in raw["qc"]:
            self.assertEqual(
                set(qc), {"model", "batch", "unit", "time_unit", "passed", "tolerance", "standards"}
            )
            self.assertTrue(qc["passed"])
            for check in qc["standards"]:
                self.assertEqual(set(check), {"time", "expected", "observed", "status", "passed"})
        self.call(p, "truth", denied=True)
        self.call(p, "open", denied=True)
        self.call(p, "open", receipt="0" * 64, denied=True)
        key = self.call(p, "open", receipt=digest(encode(raw)))
        self.assertEqual(len(key), 24)
        assignment = {}
        for r in raw["readings"]:
            self.assertEqual(
                set(r), {"model", "animal", "batch", "technical", "time", "status", "unit", "value"}
            )
            self.assertRegex(r["animal"], "^[0-9a-f]{24}$")
            self.assertEqual(assignment.setdefault(r["animal"], r["batch"]), r["batch"])
        counts = Counter((batch, key[a]) for a, batch in assignment.items())
        self.assertEqual(counts, {(b, g["name"]): 4 for g in p["groups"] for b in (1, 2, 3)})

    def test_addressable_streams_and_replay(self):
        p = protocol()
        raw = self.call(p)
        self.assertEqual(encode(raw), encode(self.call(p)))
        smaller = self.call(dict(p, models=["rho"], technical=1))
        self.assertEqual(
            smaller["readings"],
            [r for r in raw["readings"] if r["model"] == "rho" and r["technical"] == 1],
        )
        self.assertNotEqual(raw["readings"], self.call(dict(p, seed=706))["readings"])
        distinct = self.call(dict(p, id="outra-bancada"))
        self.assertTrue(
            {r["animal"] for r in raw["readings"]}.isdisjoint(
                r["animal"] for r in distinct["readings"]
            )
        )

    def test_exposure_and_specificity(self):
        p = protocol()
        run = self.call(p)
        key = self.call(p, "open", receipt=digest(encode(run)))

        def contrast(model, time):
            def arm(name):
                return fmean(
                    r["value"]
                    for r in run["readings"]
                    if r["model"] == model and r["time"] == time and key[r["animal"]] == name
                )

            return arm("exposto") - arm("veiculo")

        for model in p["models"]:
            self.assertLess(abs(contrast(model, 0)), 0.04)
        self.assertGreater(contrast("rho", 4), contrast("rho", 2))
        self.assertGreater(contrast("tissue", 4), 0.15)
        self.assertLess(contrast("energy", 4), -0.05)
        self.assertLess(contrast("progression", 4), -0.05)
        p["groups"][1]["stress"] = 0
        p["groups"][1]["glia"] = 0
        run = self.call(p)
        key = self.call(p, "open", receipt=digest(encode(run)))
        for model in ("tissue", "energy", "progression"):
            self.assertLess(abs(contrast(model, 4)), 0.04)

    def test_digitization_and_censoring(self):
        p = protocol(noise=0.2, missing=0.2, resolution=0.05, lod=0.2, saturation=0.7)
        rows = self.call(p)["readings"]
        self.assertEqual(
            {r["status"] for r in rows}, {"zero", "ok", "ausente", "saturado", "abaixo_ld"}
        )
        for r in rows:
            self.assertEqual(r["unit"], "u.a.")
            if r["status"] == "ok":
                self.assertTrue(0.2 <= r["value"] <= 0.7)
                self.assertAlmostEqual(round(r["value"] * 20), r["value"] * 20)
            elif r["status"] == "zero":
                self.assertEqual(r["value"], 0)
            else:
                self.assertIsNone(r["value"])

    def test_faults_block_opening_and_still_cost(self):
        for cfg in ({"calibration_failure": 1}, {"drift": 0.2}):
            p = protocol(**cfg)
            raw = self.call(p)
            self.assertTrue(all(not item["passed"] for item in raw["qc"]))
            self.assertEqual(raw["cost"], p["budget"])
            self.call(p, "open", receipt=digest(encode(raw)), denied=True)

    def test_loss_and_budget(self):
        p = protocol(systematic_loss=1)
        raw = self.call(p)
        self.assertEqual(raw["cost"], {"animals": 24, "credits": 2184, "minutes": 1524})
        key = self.call(p, "open", receipt=digest(encode(raw)))
        for r in raw["readings"]:
            self.assertEqual(r["status"] == "ausente", key[r["animal"]] == "exposto")
        for k in raw["cost"]:
            self.call(dict(p, budget=p["budget"] | {k: raw["cost"][k] - 1}), denied=True)

    def test_no_perfect_instrument_or_extra_channels(self):
        for cfg in (
            {"noise": 0},
            {"resolution": 0},
            {"noise": float("nan")},
            {"lod": 0.001},
            {"truth": True},
            {"missing": False},
            {"calibration_failure": 1.1},
        ):
            with self.subTest(cfg=cfg), self.assertRaises(ValueError):
                bench.validate_instrument(bench.DEFAULT_INSTRUMENT | cfg)
