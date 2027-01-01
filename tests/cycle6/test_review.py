"""T: the corrections of C6-REVIEW/1. Each test shows the defect in the old function where one can be shown."""

from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from retina_cycle6 import review


class SelectionLoss(unittest.TestCase):
    def test_a_state_without_cells(self):
        from retina_cycle5 import controls
        with self.assertRaises(ZeroDivisionError):
            controls.selection_loss([4, 1], [1, 0], 2)
        found = review.selection_loss([4, 1], [1, 0], 2)
        self.assertIsNone(found["loss"])                      # every cell is at 4: removing cells cannot give a mean of 2
        self.assertEqual(found["states_without_cells"], [F(1)])
        self.assertEqual(review.selection_loss([4, 1], [1, 0], 5)["loss"], F(0))

    def test_agrees_with_the_old_function_when_every_state_has_cells(self):
        from retina_cycle5 import controls
        for levels, shares, target in (([4, 1], ["1/2", "1/2"], 2), ([8, 4, 2, 1], ["1/4"] * 4, 3), ([5, 3], ["1/3", "2/3"], 4),
                                       ([9, 1], ["9/10", "1/10"], "3/2"), ([2, 6], ["1/2", "1/2"], 1)):
            old, new = controls.selection_loss(levels, shares, target), review.selection_loss(levels, shares, target)
            self.assertEqual(old["loss"], new["loss"])
            self.assertEqual(old["loss_by_level"], new["loss_by_level"])

    def test_equal_levels_are_merged(self):
        self.assertEqual(review.selection_loss([4, 4, 1], ["1/4", "1/4", "1/2"], 2)["loss"], review.selection_loss([4, 1], ["1/2", "1/2"], 2)["loss"])

    def test_shares_must_sum_to_one(self):
        with self.assertRaises(ValueError):
            review.selection_loss([1, 2], ["1/2", "1/3"], 1)


class Eligibility(unittest.TestCase):
    def test_models_are_written_in_one_order(self):
        self.assertEqual(review.models_cell("{'WT', 'P23H'}"), review.models_cell("{'P23H', 'WT'}"))
        self.assertEqual(review.models_cell("{'WT', 'P23H'}"), ["P23H", "WT"])
        self.assertEqual(review.models_cell("set()"), [])
        self.assertEqual(review.models_cell("rd10;WT"), ["WT", "rd10"])

    def test_the_table_of_cycle_6_has_no_set_text(self):
        text = review.MODELS.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(text), 142)
        self.assertFalse(any("{" in line.split(",")[2] or "set()" == line.split(",")[2] for line in text[1:]))


class Replay(unittest.TestCase):
    def module(self, folder):
        result, page = Path(folder) / "result.json", Path(folder) / "PAGE.md"
        result.write_text("frozen result\n")
        page.write_text("frozen page\nwith a note added after the run\n")
        return SimpleNamespace(RESULT=result, PAGE=page)

    def test_a_different_replay_raises_and_writes_nothing(self):
        with tempfile.TemporaryDirectory(dir=review.ROOT) as folder:
            module = self.module(folder)
            def main():
                module.RESULT.write_text("frozen result\n")
                module.PAGE.write_text("frozen page\n")
            with self.assertRaises(review.Mismatch):
                review.guarded_replay(module, ("RESULT", "PAGE"), main)
            self.assertEqual((Path(folder) / "PAGE.md").read_text(), "frozen page\nwith a note added after the run\n")
            self.assertEqual(module.PAGE, Path(folder) / "PAGE.md")
            found = review.guarded_replay(module, ("RESULT", "PAGE"), main, strict=False)
            self.assertEqual([v["same_bytes"] for v in found.values()], [True, False])

    def test_an_equal_replay_passes(self):
        with tempfile.TemporaryDirectory(dir=review.ROOT) as folder:
            module = self.module(folder)
            def main():
                module.RESULT.write_text("frozen result\n")
                module.PAGE.write_text("frozen page\nwith a note added after the run\n")
            self.assertTrue(all(v["same_bytes"] for v in review.guarded_replay(module, ("RESULT", "PAGE"), main).values()))

    def test_a_failing_run_restores_the_paths(self):
        with tempfile.TemporaryDirectory(dir=review.ROOT) as folder:
            module = self.module(folder)
            def main():
                raise RuntimeError("stopped")
            with self.assertRaises(RuntimeError):
                review.guarded_replay(module, ("RESULT", "PAGE"), main)
            self.assertEqual(module.RESULT, Path(folder) / "result.json")


class Seal(unittest.TestCase):
    def test_the_addendum_holds_the_battery_module(self):
        self.assertTrue(review.check_battery_seal())
        now = review.battery_seal()
        self.assertIn("battery.py", now["code_sha256"])
        self.assertTrue(all(now["in_the_cycle5_inventory"].values()))
        self.assertFalse(now["sealed_seed_run"])


if __name__ == "__main__":
    unittest.main()
