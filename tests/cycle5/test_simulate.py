"""Independent droplet simulator of Cycle 5. Synthetic libraries only, grade F1."""

from dataclasses import replace
import math
import unittest

import numpy as np

from retina_cycle5 import simulate as sim


def small(name, **changes):
    scenario, size = sim.SCENARIOS[name], dict(cells=1200, empties=200) | changes
    return replace(scenario, animals=3, wt=replace(scenario.wt, **size), rp=replace(scenario.rp, **size))


class Truth(unittest.TestCase):
    def test_latent_mixture_moves_the_pool_and_no_cell(self):
        t = sim.truth(sim.SCENARIOS["S02_latent_mixture"])
        self.assertAlmostEqual(t["S_tissue"], math.log2(8 / 17), places=12)
        self.assertEqual(t["S_within"], 0.0)
        self.assertEqual(t["changed_fraction"], 0.0)

    def test_uniform_deficit_is_all_within_cells(self):
        t = sim.truth(sim.SCENARIOS["S01_uniform_deficit"])
        self.assertAlmostEqual(t["S_tissue"], -1.0, places=12)
        self.assertAlmostEqual(t["S_within"], -1.0, places=12)
        self.assertEqual(t["changed_fraction"], 1.0)

    def test_new_state_changes_four_cones_in_five(self):
        t = sim.truth(sim.SCENARIOS["S03_new_state"])
        self.assertAlmostEqual(t["S_tissue"], math.log2(0.4), places=12)
        self.assertAlmostEqual(t["S_within"], -1.6, places=12)
        self.assertAlmostEqual(t["changed_fraction"], 0.8, places=12)

    def test_coordinated_suppression_is_invisible_to_the_ratio(self):
        t = sim.truth(sim.SCENARIOS["S11_global_suppression"])
        self.assertAlmostEqual(t["S_tissue"], 0.0, places=12)
        self.assertAlmostEqual(t["G_tissue"], -1.0, places=12)

    def test_equal_loss_of_every_class_leaves_the_captured_mix_unchanged(self):
        lost, kept = sim.truth(sim.SCENARIOS["S09_loss_hidden"]), sim.truth(sim.SCENARIOS["S00_null"])
        self.assertEqual(lost["captured"]["RP"], kept["captured"]["RP"])
        self.assertAlmostEqual(lost["tissue_cones"]["RP"], kept["tissue_cones"]["RP"] / 2)

    def test_fragile_cones_lower_the_captured_share_and_not_the_ratio(self):
        t, null = sim.truth(sim.SCENARIOS["S07_fragile_cones"]), sim.truth(sim.SCENARIOS["S00_null"])
        self.assertLess(t["captured"]["RP"]["cone"], 0.5 * null["captured"]["RP"]["cone"])
        self.assertEqual(t["tissue_cones"]["RP"], null["tissue_cones"]["RP"])
        self.assertEqual(t["S_captured"], 0.0)

    def test_fragile_state_hides_part_of_a_real_deficit(self):
        t = sim.truth(sim.SCENARIOS["S08_fragile_state"])
        self.assertAlmostEqual(t["S_tissue"], math.log2(0.4), places=12)
        self.assertAlmostEqual(t["S_captured"], math.log2(0.625), places=12)

    def test_observable_subtypes_shift_the_pool_without_any_cell_changing(self):
        t = sim.truth(sim.SCENARIOS["S06_opsin_subtypes"])
        self.assertAlmostEqual(t["S_tissue"], math.log2(0.475 / 0.775), places=12)
        self.assertEqual(t["S_within"], 0.0)


class Libraries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = sim.generate(small("S02_latent_mixture"), seed=11)

    def test_one_library_per_animal_and_arm(self):
        self.assertEqual([(s.arm, s.animal) for s in self.cohort],
                         [("WT", "W0"), ("WT", "W1"), ("WT", "W2"), ("RP", "R0"), ("RP", "R1"), ("RP", "R2")])

    def test_gene_names_are_unique_and_hold_panels_outcomes_and_mitochondrial_genes(self):
        genes = self.cohort[0].genes
        self.assertEqual(len(set(genes)), len(genes))
        for name in sim.CONE_PANEL + sim.ROD_PANEL + sim.OUTCOMES + sim.MITO:
            self.assertIn(name, genes)
        self.assertTrue(all(g.startswith("mt-") for g in sim.MITO))

    def test_matrices_are_genes_by_droplets_with_whole_counts(self):
        s = self.cohort[0]
        self.assertEqual(s.cells.shape, (len(s.genes), 1200))
        self.assertEqual(s.clean.shape, s.cells.shape)
        self.assertEqual(s.empty.shape, (len(s.genes), 200))
        self.assertEqual(len(s.label), 1200)
        self.assertTrue(np.issubdtype(s.cells.dtype, np.integer))
        self.assertGreaterEqual(s.cells.min(), 0)
        self.assertTrue((s.cells - s.clean).min() >= 0)

    def test_the_same_seed_gives_the_same_libraries_and_another_seed_does_not(self):
        again = sim.generate(small("S02_latent_mixture"), seed=11)
        other = sim.generate(small("S02_latent_mixture"), seed=12)
        self.assertEqual((self.cohort[0].cells != again[0].cells).nnz, 0)
        self.assertNotEqual((self.cohort[0].cells != other[0].cells).nnz, 0)

    def test_true_cones_pooled_recover_the_tissue_shift_within_three_standard_errors(self):
        cohort = sim.generate(replace(sim.SCENARIOS["S02_latent_mixture"], animals=12), seed=11)
        index = {g: i for i, g in enumerate(cohort[0].genes)}
        ratio = {"WT": [], "RP": []}
        for s in cohort:
            cones = np.char.startswith(s.label, "cone:")
            g, c, p = (s.clean[index[name]].toarray().ravel()[cones].sum() for name in ("Gnat2", "Cnga3", "Pde6c"))
            ratio[s.arm].append(math.log2(g) - (math.log2(c) + math.log2(p)) / 2)
        shift = np.mean(ratio["RP"]) - np.mean(ratio["WT"])
        error = math.sqrt(sum(np.var(v, ddof=1) / len(v) for v in ratio.values()))
        self.assertLess(error, 0.12)
        self.assertLess(abs(shift - math.log2(8 / 17)), 3 * error)

    def test_ambient_rod_rna_reaches_cones_more_where_rods_and_load_are_higher(self):
        index = {g: i for i, g in enumerate(self.cohort[0].genes)}
        rows = [index[g] for g in ("Gngt1", "Nrl", "Nr2e3")]

        def rod_umi_in_cones(s):
            cones = np.char.startswith(s.label, "cone:")
            return s.cells[rows].toarray()[:, cones].sum(axis=0).mean()
        wt = np.mean([rod_umi_in_cones(s) for s in self.cohort if s.arm == "WT"])
        rp = np.mean([rod_umi_in_cones(s) for s in self.cohort if s.arm == "RP"])
        self.assertGreater(wt, 2 * rp)

    def test_empty_droplets_hold_ambient_counts_only(self):
        s = self.cohort[0]
        totals = np.asarray(s.empty.sum(axis=0)).ravel()
        self.assertGreater(np.median(totals), 10)
        self.assertLess(np.median(totals), 100)

    def test_labels_are_never_cut_short_whatever_the_kind_names(self):
        cohort = sim.generate(small("S06_opsin_subtypes"), seed=11)
        self.assertEqual(set(np.unique(cohort[0].label)), {"rod", "other", "doublet", "cone:M", "cone:S"})

    def test_no_empty_droplets_when_the_scenario_has_none(self):
        cohort = sim.generate(small("S14_no_empties", empties=0), seed=11)
        self.assertEqual(cohort[0].empty.shape[1], 0)


class SelectionTruth(unittest.TestCase):
    """Share of control-like cones that must be missing for selection alone to give the captured mix."""

    def loss(self, name):
        return sim.truth(sim.SCENARIOS[name])["selection_loss"]

    def test_the_mandated_mixture_costs_three_cones_in_four(self):
        self.assertAlmostEqual(self.loss("S02_latent_mixture"), 0.75)

    def test_the_opsin_shift_costs_four_cones_in_seven(self):
        self.assertAlmostEqual(self.loss("S06_opsin_subtypes"), 4 / 7)

    def test_a_state_that_no_control_cone_holds_cannot_be_bought_by_selection(self):
        for name in ("S01_uniform_deficit", "S03_new_state", "S05_hidden_deficit", "S08_fragile_state"):
            self.assertEqual(self.loss(name), 1.0, name)

    def test_unchanged_shares_cost_nothing_even_when_cells_are_lost_or_all_three_genes_fall(self):
        for name in ("S00_null", "S07_fragile_cones", "S09_loss_hidden", "S11_global_suppression"):
            self.assertEqual(self.loss(name), 0.0, name)


if __name__ == "__main__":
    unittest.main()
