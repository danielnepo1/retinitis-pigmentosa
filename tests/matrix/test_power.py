"""Dimensionamento com piloto artificial, sem acesso ao avaliador privado."""

import json
from pathlib import Path
from statistics import stdev
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from retina_matrix import power


HEADER = "partition,unit,group,reference_mae,candidate_mae"
ROWS = [f"synthetic,px,demo-{i},1,{v}" for i, v in enumerate([1.1, 0.8, 0.8, 1, 0.9, 1.15])]


class PowerTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.csv = Path(tmp.name) / "piloto.csv"
        self.write(ROWS)

    def write(self, rows):
        self.csv.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf8")

    def run_power(self, **kwargs):
        opts = dict(effect=0.12, margin=0.05, sizes=[8, 32], simulations=100)
        return power.estimate(self.csv, **(opts | kwargs))

    def test_cli_example(self):
        output = subprocess.check_output(
            [
                sys.executable,
                "-m",
                "retina_matrix.power",
                str(self.csv),
                "--sizes",
                "12",
                "24",
                "48",
                "96",
                "--effect",
                "0.12",
                "--margin",
                "0.05",
            ]
        )
        self.assertNotIn(b"demo-", output)
        self.assertNotIn(str(self.csv).encode(), output)
        result = json.loads(output)
        self.assertEqual(result["first_power_size"], 48)
        self.assertAlmostEqual(result["scenarios"][2]["power"]["estimate"], 0.901)
        self.assertTrue(result["scenarios"][1]["excess_at_margin"])
        self.assertEqual(result["pilot_groups"], 6)
        self.assertAlmostEqual(result["pilot_mean_gain"], 0.25 / 6)
        self.assertAlmostEqual(result["pilot_sd_gain"], stdev([-0.1, 0.2, 0.2, 0.0, 0.1, -0.15]))

    def test_compare_direct_bootstrap(self):
        # Réplica direta dos 2.000 sorteios por grupo, sem matriz de frequências.
        n, seed = 7, 704
        gains = np.sort(1 - np.array([1.1, 0.8, 0.8, 1, 0.9, 1.15]))
        err = (gains - gains.mean()) * (6 / 5) ** 0.5
        outer = np.random.default_rng([seed, n])
        draws = np.random.default_rng(3001).integers(n, size=(2000, n))
        studies = outer.choice(err, size=(40, n))
        lower = np.quantile(studies[:, draws].mean(axis=2), 0.025, axis=1)
        r = self.run_power(sizes=[n], simulations=40, seed=seed)["scenarios"][0]
        self.assertEqual(r["power"]["hits"], int(sum(lower > -0.07)))
        self.assertEqual(r["at_margin"]["hits"], int(sum(lower > 0)))

    def test_reproducibility_and_direction(self):
        a = self.run_power()
        self.assertEqual(a, self.run_power(sizes=[32, 8]))
        self.write(ROWS[::-1])
        self.assertEqual(a["scenarios"], self.run_power()["scenarios"])
        b = self.run_power(effect=0.25)
        c = self.run_power(margin=0.11)
        for x, y, z in zip(a["scenarios"], b["scenarios"], c["scenarios"], strict=True):
            self.assertLessEqual(z["power"]["hits"], x["power"]["hits"])
            self.assertLessEqual(x["power"]["hits"], y["power"]["hits"])
            self.assertEqual(x["at_margin"], y["at_margin"])
        self.assertIsNone(self.run_power(target=0.99999)["first_power_size"])

    def test_input_guards(self):
        for row in [
            ROWS[0],
            "test,px,Z,1,1",
            "pilot,px,Z,1,1",
            "synthetic,ns,Z,1,1",
            "synthetic,px,Z,1,nan",
            "synthetic,px,Z,-1,1",
            "synthetic,px,,1,1",
            "synthetic,px,Z,0,inf",
            "synthetic,px,Z,1,1,other",
        ]:
            self.write(ROWS + [row])
            with self.assertRaises(ValueError):
                self.run_power()
        for rows in [[], ROWS[:1], ROWS[1:3]]:
            self.write(rows)
            with self.assertRaises(ValueError):
                self.run_power()
        self.write(ROWS)
        for bad in [
            dict(margin=0.12),
            dict(effect=0.02),
            dict(margin=-1),
            dict(effect=float("inf")),
            dict(target=1),
            dict(simulations=0),
            dict(seed=-1),
            dict(sizes=[2, 2]),
            dict(sizes=[1]),
            dict(sizes=[5001]),
        ]:
            with self.assertRaises(ValueError):
                self.run_power(**bad)

    def test_monte_carlo_endpoints(self):
        lo, hi = power._rate(0, 100, 0.025)["mc_ci95"]
        self.assertEqual(lo, 0)
        self.assertAlmostEqual(hi, 1 - 0.025**0.01)
        lo, hi = power._rate(100, 100, 0.025)["mc_ci95"]
        self.assertAlmostEqual(lo, 0.025**0.01)
        self.assertEqual(hi, 1)
