"""Firewall, calibration, identification and verdict rules of protocol M1. Synthetic data only."""

from dataclasses import replace
import math
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scipy import sparse

from retina_cone_m1 import PLAN, bench, confirm, lock, model


def cohort(name="base", animals=4, cells=1200, seed=0, **changes):
    """Development entropy 99. The sealed entropy never reaches these tests."""
    values = bench.settings(name, seed, 99)
    out = []
    for a, arm in enumerate(("WT", "RP")):
        for i in range(animals):
            rng = np.random.default_rng([99, a, i, seed])
            out.append(bench.simulate(rng, f"{arm}{i}", arm, values[arm] | {"cells": cells, "cones": 0.1} | changes))
    return [x for x, _ in out], [t for _, t in out]


def edit(library, rows, factor):
    """Multiply the counts of some genes in cells and empty droplets."""
    scale = np.ones(len(library.genes), dtype=int)
    scale[[library.genes.index(g) for g in rows]] = factor
    d = sparse.diags(scale, dtype=int)
    return replace(library, cells=(d @ library.cells).tocsc(), empty=(d @ library.empty).tocsc())


class Protocol(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.libraries, cls.truth = cohort()
        cls.raw = [model.read(x) for x in cls.libraries]
        cls.views, cls.calls, cls.fit = model.identify(cls.raw)

    def test_lock_holds_and_change_is_refused(self):
        lock()
        with patch("retina_cone_m1.LOCK", "0" * 64), self.assertRaisesRegex(ValueError, "changed"):
            lock()

    def test_classifier_never_holds_an_outcome_gene(self):
        panels = {g for f in model.CONE for g in f} | set(model.ROD) | set(model.VETO)
        self.assertFalse(panels & model.OUTCOMES)
        self.assertEqual({"Gnat2", "Cnga3", "Pde6c"} - model.OUTCOMES, set())
        for v in self.views:
            self.assertFalse((set(v.umi) | set(v.profile)) & model.OUTCOMES)

    def test_outcome_counts_cannot_move_a_call_or_a_threshold(self):
        changed = [edit(x, PLAN["outcomes"]["cone"], 50 if x.arm == "RP" else 3) for x in self.libraries]
        _, calls, fit = model.identify([model.read(x) for x in changed])
        self.assertEqual(fit, self.fit)
        for a, b in zip(calls, self.calls):
            np.testing.assert_array_equal(a, b)

    def test_calibration_refuses_rp_and_ignores_it(self):
        with self.assertRaisesRegex(model.Blocked, "CALIBRATION_NOT_WT"):
            model.calibrate(self.views)
        with self.assertRaisesRegex(model.Blocked, "CALIBRATION_NOT_WT"):
            model.calibrate([])
        changed = [edit(x, ["Arr3", "Rho"], 9) if x.arm == "RP" else x for x in self.libraries]
        self.assertEqual(model.identify([model.read(x) for x in changed])[2], self.fit)

    def test_wild_type_is_cross_fitted(self):
        fits, everyone = model.crossfit(self.views)
        wt = [v for v in self.views if v.arm == "WT"]
        for v, fit in zip(self.views, fits):
            expected = model.calibrate([w for w in wt if w.animal != v.animal]) if v.arm == "WT" else everyone
            self.assertEqual(fit, expected)
        with self.assertRaisesRegex(model.Blocked, "TOO_FEW_WT_ANIMALS"):
            model.crossfit(wt[:3])

    def test_same_input_gives_same_bytes(self):
        again = model.identify([model.read(x) for x in self.libraries])
        self.assertEqual([c.tobytes() for c in again[1]], [c.tobytes() for c in self.calls])
        source = (model.__file__, confirm.__file__)
        for path in source:
            with open(path, encoding="utf-8") as stream:
                self.assertNotIn("random", stream.read().replace("draws a random number", ""))

    def test_ambient_load_is_recovered(self):
        truth = bench.settings("base", 0, 99)
        for v in self.views:
            self.assertAlmostEqual(v.load / truth[v.arm]["load"], 1, delta=0.2)

    def test_sparse_rod_rna_uses_the_zero_class(self):
        x = np.random.default_rng(5).poisson(0.4, 4000)
        x[:200] += 50
        self.assertEqual(np.median(x), 0)
        self.assertAlmostEqual(model.typical(x), 0.4, delta=0.08)

    def test_veto_survival_follows_the_closed_form(self):
        rng = np.random.default_rng(6)
        load, share = 300, 0.01
        free = np.mean(rng.poisson(load * share, 200000) == 0)
        self.assertAlmostEqual(free, math.exp(-load * share), delta=0.002)
        for v, t in zip(self.views, self.truth):
            kept = (model.legacy(v) | (v.total(model.VETO) == 0))[t["cone"] & v.qc].mean()
            self.assertAlmostEqual(kept, math.exp(-v.load * v.frequency(model.VETO)), delta=0.2)

    def test_method_keeps_cones_and_rejects_rods_and_rod_doublets(self):
        for v, c, t in zip(self.views, self.calls, self.truth):
            called = c == model.IS_CONE
            self.assertGreater(called[t["cone"] & v.qc].mean(), 0.8)
            self.assertLess((called & ~t["any"]).sum() / called.sum(), 0.05)
        self.assertLessEqual(self.fit.doublet_leak, PLAN["gates"]["doublet_leak_max"])

    def test_mutated_panel_gene_is_dropped_in_both_arms(self):
        views = [model.equip(v, None, ("Rho",)) for v in self.raw]
        self.assertTrue(all("Rho" not in v.rod and len(v.rod) == 5 for v in views))
        with self.assertRaisesRegex(model.Blocked, "PANEL_TOO_SMALL"):
            model.equip(self.raw[0], None, ("Rho", "Nrl", "Nr2e3"))

    def test_missing_empty_droplets_block(self):
        x = self.libraries[0]
        with self.assertRaisesRegex(model.Blocked, "EMPTY_DROPLETS"):
            model.read(replace(x, empty=x.empty[:, :50]))
        renamed = tuple("Gnat2-renamed" if g == "Gnat2" else g for g in x.genes)
        with self.assertRaisesRegex(model.Blocked, "OUTCOME_GENE_MISSING"):
            model.read(replace(x, genes=renamed))
        with self.assertRaisesRegex(model.Blocked, "DUPLICATE_GENE"):
            model.read(replace(x, genes=x.genes[:-1] + x.genes[:1]))

    def test_ambient_correction_formula(self):
        x, v, c = self.libraries[0], self.views[0], self.calls[0] == model.IS_CONE
        size = np.asarray(x.empty.tocsr()[model.without_outcomes(x.genes)].sum(axis=0)).ravel()
        empty = x.empty[:, np.flatnonzero((size >= 10) & (size <= 100))].toarray()
        total = empty[model.without_outcomes(x.genes)].sum()
        out = model.pool(x, v, c)
        for g, y, a in zip(PLAN["outcomes"]["cone"], out["counts"], out["ambient_counts"]):
            row = x.genes.index(g)
            self.assertEqual(y, x.cells.toarray()[row, c].sum())
            self.assertAlmostEqual(a, v.load * c.sum() * empty[row].sum() / total)

    def test_animal_is_the_unit(self):
        keys = [("WT", "a"), ("WT", "a"), ("WT", "b")]
        rows = [dict(n=1, x=np.array([1., 2.])), dict(n=2, x=np.array([3., 4.])), dict(n=5, x=np.array([0., 1.]))]
        out = confirm.by_animal(keys, rows)
        self.assertEqual((len(out), out[keys[0]]["n"], out[keys[0]]["x"].tolist()), (2, 3, [4, 6]))
        # Twenty times more cells in every animal do not narrow an interval over animals.
        a = confirm.welch([1, 2, 3, 4], [0, 1, 0, 1])
        self.assertAlmostEqual(a["high"] - a["mean"], a["mean"] - a["low"])
        from scipy import stats
        ci = stats.ttest_ind([1, 2, 3, 4], [0, 1, 0, 1], equal_var=False).confidence_interval(0.95)
        self.assertAlmostEqual(a["low"], ci.low)
        self.assertAlmostEqual(a["high"], ci.high)
        one = stats.ttest_1samp([1, 2, 3, 5], 0).confidence_interval(0.95)
        self.assertAlmostEqual(confirm.one_sample([1, 2, 3, 5])["low"], one.low)

    def test_two_libraries_of_one_animal_count_once(self):
        few = [x for x in self.libraries if x.animal not in ("RP2", "RP3")]
        twice = few + [replace(x, animal="RP0") for x in self.libraries if x.animal in ("RP2", "RP3")]
        self.assertEqual(len(twice), len(self.libraries))
        self.assertEqual(confirm.evaluate(twice)["reasons"], ["TOO_FEW_ANIMALS"])
        both = self.libraries + [replace(self.libraries[0], arm="RP")]
        self.assertEqual(confirm.evaluate(both)["reasons"], ["ANIMAL_IN_TWO_ARMS"])


class Verdicts(TestCase):
    def test_outcome_rule(self):
        def x(s, g):
            return dict(S=dict(low=s[0], high=s[1]), G=dict(low=g[0], high=g[1]))
        self.assertEqual(confirm.outcome_verdict(x((-1, -.5), (-1, -.25))), "PASS")
        self.assertEqual(confirm.outcome_verdict(x((-1, -.49), (-1, -.25))), "INDETERMINATE")
        self.assertEqual(confirm.outcome_verdict(x((-1, -.5), (-1, -.24))), "INDETERMINATE")
        self.assertEqual(confirm.outcome_verdict(x((-.49, .2), (-1, -.3))), "REFUTED")
        self.assertEqual(confirm.outcome_verdict(x((-.5, .2), (-1, -.3))), "INDETERMINATE")

    def test_contrast_formula(self):
        def p(counts, total):
            return dict(counts=np.array(counts, float), total=total, ambient=0.0, ambient_counts=np.zeros(3))
        pools = {("WT", "a"): p([100, 50, 50], 1e4), ("WT", "b"): p([200, 100, 100], 2e4),
                 ("RP", "c"): p([25, 50, 50], 1e4), ("RP", "d"): p([50, 100, 100], 2e4)}
        out = confirm.contrast(pools, True)
        self.assertAlmostEqual(out["S"]["mean"], -2)
        self.assertAlmostEqual(out["G"]["mean"], -2)
        pools[("RP", "d")]["counts"][0] = 0
        with self.assertRaisesRegex(model.Blocked, "OUTCOME_COVERAGE"):
            confirm.contrast(pools, True)

    def test_failed_gate_leaves_outcomes_unread(self):
        libraries, _ = cohort("overload")
        with patch.object(model, "pool", side_effect=AssertionError("outcomes read")):
            out = confirm.evaluate(libraries)
        self.assertEqual(out["status"], "INDETERMINATE")
        self.assertIn("AMBIENT_OVERLOAD", out["reasons"])
        self.assertIsNone(out["H3"])

    def test_every_set_of_calls_is_hashed_before_outcomes(self):
        libraries, _ = cohort()
        order, pool, digest = [], model.pool, confirm._digest

        def reader(*args):
            order.append("outcome")
            return pool(*args)

        def freezer(calls):
            order.append("freeze")
            return digest(calls)

        with patch.object(model, "pool", reader), patch.object(confirm, "_digest", freezer):
            out = confirm.evaluate(libraries)
        self.assertEqual(order[:7], ["freeze"] * 7)
        self.assertEqual(set(order[7:]), {"outcome"})
        self.assertEqual(len(out["calls_sha256"]), 7)
        self.assertEqual(out["status"], "PASS")
        for animal in out["animals"].values():
            self.assertEqual(animal["barcodes"], 1200)
            self.assertLess(animal["ambient_fraction_of_cones"], 0.35)

        # A leave-one-out run that fails blocks a PASS and keeps S and G.
        real = confirm._without
        with patch.object(confirm, "_without", lambda raw, i, genes: real(raw, i, genes) if i else None):
            out = confirm.evaluate(libraries)
        self.assertEqual((out["status"], out["H3"]["S_without_marker"]["Arr3"]), ("INDETERMINATE", None))
        self.assertLess(out["H3"]["corrected"]["S"]["high"], -0.5)

    def test_every_hypothesis_can_be_refuted(self):
        out = confirm.evaluate(cohort(load=20)[0])  # Little ambient RNA: the veto keeps its cones.
        self.assertEqual(out["H1"]["verdict"], "REFUTED")
        out = confirm.evaluate(cohort("intrinsic")[0])
        self.assertEqual((out["H2"]["verdict"], out["status"], out["H3"]), ("REFUTED", "INDETERMINATE", None))
        self.assertIn("AMBIENT_MODEL_REFUTED", out["reasons"])
        out = confirm.evaluate(cohort("null", cells=2500)[0])
        self.assertEqual((out["H3"]["verdict"], out["status"]), ("REFUTED", "REFUTED"))

    def test_method_failure_is_indeterminate_and_missing_input_is_blocked(self):
        libraries, _ = cohort(cones=0.002)
        out = confirm.evaluate(libraries)
        self.assertEqual((out["status"], out["reasons"]), ("INDETERMINATE", ["TOO_FEW_WT_SEEDS"]))
        libraries, _ = cohort()
        out = confirm.evaluate([replace(x, empty=x.empty[:, :50]) for x in libraries])
        self.assertEqual((out["status"], out["reasons"]), ("BLOCKED", ["EMPTY_DROPLETS"]))
        silent = [edit(x, model.ROD, 0) if x.arm == "RP" else x for x in libraries]
        for x in silent:
            x.cells.eliminate_zeros()
        out = confirm.evaluate(silent)
        self.assertEqual((out["status"], out["H3"]), ("INDETERMINATE", None))
        self.assertIn("LOW_ROD_AMBIENT", out["reasons"])

    def test_doublet_estimate_formula(self):
        v = self.view(mixed=9, cone=30, rod=60, other=40, failed=10)
        out = confirm.diagnostics([("WT", "a")], *v, 0.1)["a"]
        self.assertAlmostEqual(out["estimated_doublet_fraction"], 9 / 0.9 * (0.1 + 40 / 60) / 30)

    @staticmethod
    def view(mixed, cone, rod, other, failed):
        calls = np.repeat([model.MIXED, model.IS_CONE, model.IS_ROD, model.OTHER], [mixed, cone, rod, other + failed])
        n = len(calls)
        qc = np.arange(n) < n - failed
        return [model.View("a", "WT", np.full(n, 1000.0), qc, {}, {g: 0.001 for g in model.VETO}, load=100.0)], [calls]
