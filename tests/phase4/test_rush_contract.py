import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("rush_contract", Path(__file__).resolve().parents[2] / 'scripts/phase4/rush_contract.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class RushContract(unittest.TestCase):
    def fixture(self):
        p = {f"i{i}": 15.0 for i in range(6)}
        p["outside"] = 8.0
        return p, {f"i{i}": ["outside"] for i in range(6)}

    def test_access_blocked(self):
        with self.assertRaises(PermissionError):
            r.transition({}, {}, kind="clinical")

    def test_original_eye_not_best_followup(self):
        eyes = [dict(eye_id="R", original_study_eye=True, ez48=1), dict(eye_id="L", original_study_eye=False, ez48=8)]
        self.assertEqual(r.study_eye(eyes, kind="synthetic"), "R")
        eyes[1]["original_study_eye"] = True
        with self.assertRaises(ValueError):
            r.study_eye(eyes, kind="synthetic")
        with self.assertRaises(ValueError):
            r.study_eye([dict(eye_id="R")], kind="synthetic")

    def test_baseline_leakage_rejected(self):
        repeat = dict(month=48, grid_ok=True, complete=True, approved=True, reliability=0, points={"p": 12})
        with self.assertRaises(ValueError):
            r.baseline_mean([repeat, repeat], kind="synthetic")

    def test_reliability_and_repeat_requirements(self):
        a = dict(month=0, grid_ok=True, complete=True, approved=True, reliability=30, points={"p": 12})
        b = dict(a, reliability=31)
        with self.assertRaises(ValueError):
            r.baseline_mean([a, b], kind="synthetic")
        self.assertEqual(r.baseline_mean([a, a], kind="synthetic"), {"p": 12})

    def test_ties_preserved(self):
        p, grid = self.fixture()
        selected, value = r.transition(p, grid, kind="synthetic")
        self.assertEqual(len(selected), 6)
        self.assertEqual(value, 15)

    def test_ftp_boundaries_and_insufficient(self):
        p, grid = self.fixture()
        p["outside"] = 8.01
        with self.assertRaises(ValueError):
            r.transition(p, grid, kind="synthetic")
        p = {key: 8.0 if key != "outside" else 1.0 for key in p}
        self.assertEqual(r.transition(p, grid, kind="synthetic")[1], 8)
        p["i0"] = p["i1"] = 7.99
        with self.assertRaises(ValueError):
            r.transition(p, grid, kind="synthetic")

    def test_grid_missing_and_duplicates_rejected(self):
        p, grid = self.fixture()
        grid["i0"] = ["outside", "outside"]
        with self.assertRaises(ValueError):
            r.transition(p, grid, kind="synthetic")

    def test_grouping_stable_with_repeated_eyes_visits(self):
        ids = [f"synthetic_{i}" for i in range(20)]
        a = r.participant_folds(ids, kind="synthetic")
        b = r.participant_folds(ids[::-1] * 3, kind="synthetic")
        self.assertEqual(a, b)
        self.assertEqual([list(a.values()).count(i) for i in range(5)], [4]*5)

    def test_pairing_identity_and_direction(self):
        y = [1, 2, 3, 4]
        result = r.paired_errors(y, y, y, kind="synthetic")
        self.assertEqual(result["ci95"], (0, 0))
        self.assertEqual(r.paired_errors(y, y, [2,3,4,5], kind="synthetic")["delta_mae"], -1)
        with self.assertRaises(ValueError):
            r.paired_errors(y, y[:-1], y, kind="synthetic")


if __name__ == "__main__":
    unittest.main()
