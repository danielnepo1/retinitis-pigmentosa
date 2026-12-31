"""C5-WITHIN/1: the fixed rules, on arrays whose answer is known. No real matrix is read here."""

from fractions import Fraction
from hashlib import sha256
import json
import unittest

import numpy as np
from scipy.sparse import csc_matrix

from retina_cycle5 import within_cone


def small_plan():
    plan = within_cone.plan()
    return dict(plan, qc=dict(plan["qc"], min_detected=1), min_cells=1)


class Strata(unittest.TestCase):
    def setUp(self):
        # Cells: both markers; Arr3 only; a rod with ambient Arr3; Rxrg only; both markers but failing QC.
        genes = dict(Arr3=[3, 1, 1, 0, 2], Rxrg=[1, 0, 0, 1, 1], Nrl=[0, 0, 1, 0, 0],
                     Nr2e3=[0, 1, 1, 0, 0], Gngt1=[0, 0, 5, 0, 0])
        genes = {k: np.array(v) for k, v in genes.items()}
        self.masks = within_cone.strata(genes, np.array([True, True, True, True, False]), small_plan())

    def test_two_identity_markers_and_no_rod_vote_is_retained(self):
        self.assertEqual(self.masks["retained"].tolist(), [True, False, False, False, False])

    def test_arr3_alone_is_single_even_with_one_rod_label(self):
        self.assertEqual(self.masks["single"].tolist(), [False, True, False, False, False])

    def test_a_rod_with_ambient_arr3_and_a_cell_without_arr3_are_not_candidates(self):
        self.assertEqual(self.masks["candidate"].tolist(), [True, True, False, False, False])


class Score(unittest.TestCase):
    def test_the_score_is_log1p_of_counts_per_ten_thousand_of_the_background(self):
        got = within_cone.score(np.array([[1, 0], [1, 2]]), np.array([10000, 20000]))
        np.testing.assert_allclose(got, np.log1p([2.0, 1.0]))


class Decompose(unittest.TestCase):
    def test_a_pure_change_of_mix_has_no_within_part(self):
        means = dict(retained=2.0, single=1.0)
        got = within_cone.decompose(dict(retained=0.8, single=0.2), means, dict(retained=0.2, single=0.8), means)
        self.assertAlmostEqual(got["within"], 0.0)
        self.assertAlmostEqual(got["composition"], -0.6)
        self.assertAlmostEqual(got["total"], -0.6)

    def test_a_pure_fall_within_strata_has_no_composition_part(self):
        shares = dict(retained=0.5, single=0.5)
        got = within_cone.decompose(shares, dict(retained=2.0, single=1.0), shares, dict(retained=1.0, single=0.5))
        self.assertAlmostEqual(got["composition"], 0.0)
        self.assertAlmostEqual(got["within"], -0.75)

    def test_the_two_parts_add_up_to_the_total(self):
        got = within_cone.decompose(dict(retained=0.7, single=0.3), dict(retained=2.1, single=0.9),
                                    dict(retained=0.4, single=0.6), dict(retained=1.6, single=1.1))
        self.assertAlmostEqual(got["within"] + got["composition"], got["total"])
        self.assertAlmostEqual(got["total"], (0.4 * 1.6 + 0.6 * 1.1) - (0.7 * 2.1 + 0.3 * 0.9))


class Exact(unittest.TestCase):
    def test_two_animals_fully_below_two_others_give_one_third(self):
        self.assertEqual(within_cone.exact([1.0, 1.2], [2.0, 2.5]), Fraction(1, 3))

    def test_interleaved_animals_give_more_than_one_third(self):
        self.assertGreater(within_cone.exact([1.0, 2.4], [2.0, 2.5]), Fraction(1, 3))


def library(fall, shift):
    """Four animals. Each has cones with two markers, cones with one, and rods. Counts are fixed, not random."""
    plan = small_plan()
    names = [g for key in ("identity", "rod_labels", "outcome_primary", "ambient_control") for g in plan["sets"][key]]
    names += ["mt-Co1"] + [f"Filler{i}" for i in range(5)]
    columns, tags = [], []
    for animal in (1, 2, 3, 4):
        rd10 = animal in (1, 2)
        two = 2 if rd10 and shift else 6
        for kind in ["two"] * two + ["one"] * (8 - two) + ["rod"] * 4:
            cell = dict.fromkeys(names, 0)
            cell.update({f"Filler{i}": 100 for i in range(5)})
            if kind == "rod":
                cell.update(Nrl=2, Nr2e3=1, Gngt1=9, Gnat1=20, Cnga1=5, Pde6a=5, Pde6g=10)
            else:
                level = (10 if kind == "two" else 4) - (fall if rd10 else 0)
                cell.update(Arr3=5, Rxrg=1 if kind == "two" else 0, Gngt1=1)
                cell.update({g: level for g in plan["sets"]["outcome_primary"]})
            columns.append([cell[g] for g in names])
            tags.append(animal)
    return names, csc_matrix(np.array(columns).T), np.array(tags), plan


class Analyze(unittest.TestCase):
    def test_a_fall_inside_retained_cones_is_called_within_and_consistent(self):
        names, matrix, tags, plan = library(fall=3, shift=False)
        result = within_cone.analyze(names, matrix, tags, plan)
        self.assertEqual(result["cells"]["1"], dict(total=12, qc=12, candidate=8, retained=6, single=2))
        parts = result["decomposition"]["outcome_primary"]
        self.assertLess(parts["within"], 0)
        self.assertAlmostEqual(parts["composition"], 0.0)
        self.assertEqual(result["verdict"], "CONSISTENT")

    def test_a_change_of_mix_alone_is_called_composition_and_not_consistent(self):
        names, matrix, tags, plan = library(fall=0, shift=True)
        result = within_cone.analyze(names, matrix, tags, plan)
        parts = result["decomposition"]["outcome_primary"]
        self.assertAlmostEqual(parts["within"], 0.0)
        self.assertLess(parts["composition"], 0)
        self.assertLess(parts["total"], 0)
        self.assertEqual(result["verdict"], "NOT_CONSISTENT")

    def test_a_stratum_with_too_few_cells_is_infeasible(self):
        names, matrix, tags, plan = library(fall=3, shift=False)
        result = within_cone.analyze(names, matrix, tags, dict(plan, min_cells=7))
        self.assertEqual(result["verdict"], "INFEASIBLE")

    def test_the_page_names_what_was_not_estimated_and_gives_no_flag_then(self):
        names, matrix, tags, plan = library(fall=3, shift=False)
        plan = dict(plan, min_cells=7)
        result = dict(within_cone.analyze(names, matrix, tags, plan), plan_sha256="p", matrix_sha256="m")
        page = within_cone.markdown(plan, result)
        self.assertIn("Ambient flag: not estimated.", page)
        self.assertIn("retained in animal 1 (6 cells)", page)

    def test_every_gene_and_every_animal_is_reported(self):
        names, matrix, tags, plan = library(fall=3, shift=False)
        result = within_cone.analyze(names, matrix, tags, plan)
        self.assertEqual(len(result["genes"]), 9)
        self.assertEqual(sorted(result["genes"]["Gnat2"]["retained"]), ["1", "2", "3", "4"])

    def test_a_missing_gene_stops_the_run(self):
        names, matrix, tags, plan = library(fall=3, shift=False)
        names[names.index("Pdc")] = "Other"
        with self.assertRaisesRegex(ValueError, "Pdc"):
            within_cone.analyze(names, matrix, tags, plan)


class Committed(unittest.TestCase):
    def test_no_outcome_or_control_gene_is_used_to_choose_cells(self):
        sets = within_cone.plan()["sets"]
        chosen = set(sets["identity"]) | set(sets["rod_labels"])
        measured = set(sets["outcome_primary"]) | set(sets["ambient_control"])
        self.assertFalse(chosen & measured)
        self.assertEqual(set(sets["outcome_cone_specific"]) | set(sets["outcome_rod_shared"]), set(sets["outcome_primary"]))

    def test_the_plan_pins_the_matrix_that_d03_pins(self):
        from retina_discovery import single_cell
        source = within_cone.plan()["source"]
        self.assertEqual(source["matrix_sha256"], single_cell.sources()["matrix"]["sha256"])
        self.assertEqual(source["metadata_sha256"], single_cell.sources()["metadata"]["sha256"])

    @unittest.skipUnless(within_cone.RESULT.exists(), "the result is added by a later commit than the plan")
    def test_the_result_was_made_with_the_committed_plan_and_the_page_is_its_rendering(self):
        result = json.loads(within_cone.RESULT.read_text(encoding="utf-8"))
        self.assertEqual(result["plan_sha256"], sha256(within_cone.PLAN.read_bytes()).hexdigest())
        self.assertEqual(result["matrix_sha256"], within_cone.plan()["source"]["matrix_sha256"])
        self.assertEqual(within_cone.PAGE.read_text(encoding="utf-8"), within_cone.markdown(within_cone.plan(), result))


if __name__ == "__main__":
    unittest.main()
