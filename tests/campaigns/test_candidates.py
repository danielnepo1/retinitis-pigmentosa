from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

from retina_campaigns import candidates as c


def samples(fn=lambda x, u: 0.2 + 0.4 * x * u, levels=(0.0, 0.25, 0.5, 0.75, 1.0)):
    return [
        dict(strength=x, time=t, value=fn(x, t / 4), mechanism="M3") for x in levels for t in range(5)
    ]


class Candidates(TestCase):
    def test_replay_and_identity(self):
        rows = samples()
        models = c.propose("B", rows, 42)
        root, mutated = models
        self.assertEqual(root["status"], "EXPLORATÓRIO")
        self.assertAlmostEqual(root["mae"], 0)
        self.assertAlmostEqual(root["sensitivity"][-1], 0.4)
        self.assertAlmostEqual(root["gain"], root["baseline_mae"])
        self.assertEqual(mutated["parent"], root["id"])
        self.assertEqual(mutated["status"], "REFUTADO")
        self.assertEqual(mutated["margin"], 0.002)
        self.assertEqual(mutated["parent_mae"], root["mae"])
        self.assertEqual(models, c.propose("B", list(reversed(rows)) * 2, 42))
        self.assertEqual(models, json.loads(json.dumps(models, allow_nan=False)))
        self.assertEqual(root["id"], c.propose("B", rows, 31)[0]["id"])
        self.assertAlmostEqual(c.predict(root, [dict(time=4, strength=0.65)])[0], 0.46)

    def test_mutation_and_no_holdout_leak(self):
        rows = samples(lambda x, u: 0.2 + 0.4 * x * x * u)
        root, child = c.propose("B", rows, 2)
        self.assertEqual(child["structure"], ["square", "linear"])
        self.assertEqual(child["status"], "EXPLORATÓRIO")
        self.assertAlmostEqual(child["mae"], 0)
        self.assertGreater(child["gain_over_parent"], 0)
        self.assertFalse(set(child["train"]) & set(child["held_out"]))
        for row in rows:
            if row["strength"] in child["held_out"]:
                row["value"] = 0.1
        for original, perturbed in zip([root, child], c.propose("B", rows, 2), strict=True):
            for field in ("id", "dsl", "trace", "train_sha256"):
                self.assertEqual(original[field], perturbed[field])
            self.assertNotEqual(original["test_sha256"], perturbed["test_sha256"])
            self.assertEqual(perturbed["status"], "REFUTADO")

    def test_exactly_one_highest_level_held(self):
        rows = samples(levels=[i / 16 for i in range(17)])
        root, child = c.propose("B", rows, 22)
        for candidate in (root, child):
            self.assertEqual(candidate["held_out"], [1.0])
            self.assertEqual(candidate["train"], [i / 16 for i in range(16)])
            self.assertEqual(len(candidate["residuals"]), 5)

    def test_constant_and_insufficient(self):
        models = c.propose("B", samples(lambda x, u: 0.2, levels=(0, 0.25, 0.5)), 1)
        self.assertTrue(all(m["status"] == "INCONCLUSIVO" and m["mae"] == 0 for m in models))
        for rows in [[], samples()[:10], [row for row in samples() if row["time"] == 0]]:
            (candidate,) = c.propose("B", rows, 3)
            self.assertTrue(candidate["blocked"])
            self.assertIsNone(candidate["mae"])

    def test_no_extrapolation_or_imputation(self):
        rows = samples()
        rows.pop(3)  # Missing training time, not a missing test observation.
        root = c.propose("B", rows, 0)[0]
        self.assertNotIn(3, root["times"])
        self.assertNotIn(3, root["test_times"])
        with self.assertRaises(ValueError):
            c.predict(root, [dict(strength=0.1, time=3)])
        rows = samples(lambda x, u: 0.1 + 1.6 * x * u, levels=(0, 0.1, 0.2, 0.3))
        root = c.propose("B", rows, 1)[0]
        self.assertTrue(root["blocked"])
        self.assertIsNone(root["dsl"])

    def test_missing_test_time_does_not_change_fit(self):
        rows = samples()
        full = c.propose("B", rows, 0)
        rows.pop(-2)  # Only the reserved level lacks time 3.
        for original, partial in zip(full, c.propose("B", rows, 0), strict=True):
            for field in ("id", "times", "trace", "dsl", "train_sha256", "sensitivity"):
                self.assertEqual(original[field], partial[field])
            self.assertNotEqual(original["test_sha256"], partial["test_sha256"])
            self.assertEqual(partial["test_times"], [0, 1, 2, 4])
            self.assertEqual(partial["residuals"], original["residuals"][:3] + original["residuals"][4:])
            point = [dict(strength=1.0, time=3)]
            self.assertEqual(c.predict(original, point), c.predict(partial, point))

    def test_no_post_baseline_holdout_blocks_score_only(self):
        rows = samples()
        full = c.propose("B", rows, 0)
        for keep in (0, 1):
            missing = c.propose("B", rows[:20 + keep], 0, reserved=1.0)
            for original, blocked in zip(full, missing, strict=True):
                for field in ("id", "train", "held_out", "train_sha256", "trace", "dsl"):
                    self.assertEqual(original[field], blocked[field])
                self.assertEqual(blocked["test_times"], [0] if keep else [])
                self.assertTrue(blocked["blocked"])
                self.assertIsNone(blocked["mae"])
                self.assertEqual(blocked["status"], "INCONCLUSIVO")
        for invalid in (True, 0.5, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                c.propose("B", rows, 0, reserved=invalid)

    def test_inputs_and_dsl(self):
        for change in (
            {"strength": True},
            {"strength": -0.5},
            {"time": 1.5},
            {"time": 5},
            {"value": float("nan")},
            {"mechanism": "M2"},
            {"state": {}},
            {"value": None},
        ):
            rows = samples()
            rows[0].update(change)
            with self.assertRaises(ValueError):
                c.propose("B", rows, 42)
        candidate = c.propose("B", samples(), 42)[0]
        with self.assertRaises(ValueError):
            c.predict(candidate, [dict(strength=2, time=4)])
        for change in (dict(slope=-0.01), dict(shape=["unexpected", "square"]), dict(other=0)):
            draft = deepcopy(candidate)
            draft["dsl"].update(change)
            with self.assertRaises(ValueError):
                c.predict(draft, [dict(strength=0.35, time=4)])

    def test_fail_closed(self):
        with patch.object(c.subprocess, "run", side_effect=PermissionError):
            (candidate,) = c.propose("B", samples(), 42)
            self.assertTrue(candidate["blocked"])
            self.assertEqual(candidate["status"], "INCONCLUSIVO")
            self.assertIsNone(candidate["mae"])
            self.assertIn("Executor", candidate["decision"])

    def test_process_boundary(self):
        # Even the evaluator receives only the test coordinates.
        with patch.object(c.subprocess, "run", wraps=c.subprocess.run) as runner:
            candidate = c.propose("B", samples(), 8)[0]
            c.predict(candidate, [dict(time=1, strength=0.3, private="NÃO ENVIAR")])
        calls = runner.call_args_list
        self.assertEqual(len(calls), 4)
        for call in calls:
            self.assertIn("-I", call.args[0])
            self.assertTrue(call.kwargs["close_fds"])
            self.assertEqual(call.kwargs["env"], {})
            self.assertEqual(call.kwargs["cwd"], "/")
            payload = json.loads(call.kwargs["input"])
            if payload["action"] == "fit":
                self.assertTrue(all(x < 1.0 for x, t, y in payload["train"]))
            else:
                self.assertEqual(set(payload), {"action", "model", "points"})
                self.assertTrue(all(len(point) == 2 for point in payload["points"]))
