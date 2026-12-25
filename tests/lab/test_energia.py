"""B · paridade com a referência histórica e fronteiras de inferência."""

import json
import unittest
from pathlib import Path

from retina_lab.adapters import energia as e

ROOT = Path(__file__).resolve().parents[2]


class H01(unittest.TestCase):
    def test_parity(self):
        # scripts/fase4/metabolismo.py, ponto médio, 4 tau, dt=0.02.
        expected = (
            0.6557976142082116,
            0.8588624043177345,
            0.5720878591823482,
            0.8336573367278571,
            0.8801479526340666,
        )
        for model, truth in zip(e.MODELS, expected, strict=True):
            capacity = 2 if model == "M4" else 1
            after = e.advance(e.initial(), 4, model, capacity)
            self.assertAlmostEqual(after["A"], truth, delta=1e-12)
            fine = e.advance(e.initial(), 4, model, capacity, step=0.01)
            self.assertLess(abs(after["A"] - fine["A"]), 0.003)

    def test_conservation_and_resume(self):
        for model in e.MODELS:
            start = e.initial()
            state = start.copy()
            for _ in range(4):
                state = e.advance(state, 1, model)
                self.assertGreaterEqual(min(state.values()), 0.0)
                self.assertAlmostEqual(state["A"] + state["D"], 1.0, delta=1e-12)
                self.assertAlmostEqual(state["N"] + state["H"], 1.1, delta=1e-12)
                if model in ("M1", "M3", "M4"):
                    self.assertAlmostEqual(
                        2 * state["G"] + state["L"] + state["P"] + state["C"], 3.35, delta=1e-12
                    )
            self.assertEqual(state, e.advance(start, 4, model))
            self.assertEqual(start, e.initial())

    def test_confounded_capacity_and_null(self):
        start = e.initial()
        doubled = e.advance(start, 4, "M4", 2)
        self.assertEqual(doubled, e.advance(start, 4, "M3", 2))
        self.assertEqual(doubled, e.advance(start, 4, "M3", 1, {"vO": 1.1, "vL": 1.1}))
        self.assertEqual(e.advance(start, 4, "M0", 2), e.advance(start, 4, "M0", 1))
        self.assertEqual(e.advance(start, 4, params=dict(vG=0, vO=0, vR=0, vL=0, demand=0)), start)

    def test_invalid(self):
        for changes in (dict(G=-1), dict(D=0.7), dict(H=float("nan")), dict(X=0)):
            with self.assertRaises(ValueError):
                e.advance(e.initial() | changes, 1)
        for kwargs in (
            dict(dt=-1),
            dict(dt=1, model="M9"),
            dict(dt=1, step=-1),
            dict(dt=1, capacity=0),
            dict(dt=1, params={"yield": 0}),
        ):
            with self.assertRaises(ValueError):
                e.advance(e.initial(), **kwargs)

    def test_study_replay(self):
        for path in e.FILES:
            self.assertTrue((ROOT / path).is_file(), path)
        result = e.analyze(ROOT)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        details = result["details"]
        f = details["Feng · retina de rato RCS"]
        self.assertAlmostEqual(f["razão_ATP"], 1.48773886)
        err = f["teste_ATP_RCS"]
        self.assertGreater(err["Proporcional"]["erro_absoluto"], err["Persistência"]["erro_absoluto"])
        self.assertLess(err["Restauração RDY"]["erro_absoluto"], err["M2"]["erro_absoluto"])
        w = details["Wögenstein · inclinação do sensor"]["teste_P23H"]
        self.assertAlmostEqual(w["Bastonetes"]["erro_absoluto"], 0.171830668)
        self.assertAlmostEqual(w["WT"]["erro_absoluto"], 0.418612988)
        x = details["Xue · PercevalHR em cones rd1"]
        self.assertAlmostEqual(x["4B_MAE_e_extremos_2px"]["Lactato"][0], 0.309352518)
        self.assertLess(x["4C_lactato_menos_piruvato_e_extremos_2px"][2], 0)
        p = details["Sokolov · retina P4"]
        for label, wins in (("P4", True), ("P4 relativo", False)):
            self.assertEqual(
                p[label]["Proporcional"]["erro_absoluto"] < p[label]["Persistência"]["erro_absoluto"],
                wins,
            )

    def test_null_and_missing_assay(self):
        self.assertEqual(set(e.feng_predictions(1, 1, 2, 3, 3).values()), {1.0})
        with self.assertRaises(ValueError):
            e.feng_predictions(1, float("nan"), 2, 3, 3)
        with self.assertRaises(ValueError):
            e._bar(10, 10, 5)
