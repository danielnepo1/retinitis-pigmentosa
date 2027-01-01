"""C5-ARTIFACT/1: does a fall of cone phototransduction transcripts in bulk retina outlast the fall of cone markers?"""

from fractions import Fraction
from hashlib import sha256
import gzip
import io
import json
import os
import unittest
import zipfile

import numpy as np
from scipy.optimize import nnls
from scipy.sparse import csc_matrix

from retina_cycle5 import ROOT, artifact, artifact_screen as screen
from retina_discovery import single_cell

MARKERS = ["Arr3", "Rxrg", "Gnat2", "Pde6h"]
OUTCOME = ["Opn1sw", "Opn1mw", "Pde6c", "Cnga3"]
ROD_ID = ["Nrl", "Nr2e3"]
ROD_OUT = ["Gnat1", "Cnga1", "Pde6a"]
OTHER = ["Vsx2", "Glul", "Gad1"]
SETS = dict(cone_markers=MARKERS, cone_outcome=OUTCOME, identity_markers=["Arr3", "Rxrg"],
            rod_markers=ROD_ID, rod_outcome=ROD_OUT, other_signature=OTHER)
RULE = dict(alpha="1/20", fraction="1/2", minimum_genes=2, floor=1.0)
COLUMNS = ["w1", "w2", "w3", "m1", "m2", "m3"]
SPEC = dict(name="model vs wild type", case=["m1", "m2", "m3"], control=["w1", "w2", "w3"], tier="LATER")


def table(cone=(1, 1, 1), outcome=(1, 1, 1), rod=(1, 1, 1), library=(1, 2, 3, 1, 5, 7), drop=()):
    """Six samples. Each factor multiplies one class of genes in the three model samples."""
    base = {**{g: 200.0 for g in MARKERS}, **{g: 80.0 for g in OUTCOME}, **{g: 900.0 for g in ROD_ID + ROD_OUT},
            **{g: 300.0 for g in OTHER}, "Actb": 50000.0}
    factor = {**{g: cone for g in MARKERS}, **{g: outcome for g in OUTCOME}, **{g: rod for g in ROD_ID + ROD_OUT}}
    values = {}
    for gene, level in base.items():
        if gene in drop:
            continue
        model = factor.get(gene, (1, 1, 1))
        values[gene] = np.array([level] * 3 + [level * f for f in model]) * np.array(library, dtype=float)
    return dict(columns=COLUMNS, values=values, total=sum(values.values()), scale="library")


def run(**changes):
    return artifact.contrast(table(**changes), SPEC, SETS, RULE)


class Verdict(unittest.TestCase):
    def test_a_pure_change_of_cone_fraction_is_an_artifact(self):
        out = run(cone=(0.4, 0.4, 0.4), outcome=(0.4, 0.4, 0.4))
        self.assertEqual((out["verdict"], out["basis"]), ("ARTIFACT", "explained"))
        self.assertAlmostEqual(out["delta"]["A"], 0.0, places=9)
        self.assertLess(out["delta"]["P"], -1.2)

    def test_a_fall_beyond_the_markers_survives(self):
        out = run(cone=(0.8, 0.8, 0.8), outcome=(0.2, 0.2, 0.2))
        self.assertEqual((out["verdict"], out["basis"]), ("SURVIVES", "residual"))
        self.assertAlmostEqual(out["delta"]["A"], -2.0, places=9)
        self.assertEqual(out["p"]["A"], "1/10")
        self.assertGreaterEqual(out["fraction_remaining"], 0.5)

    def test_no_fall_before_adjustment_leaves_nothing_to_adjust(self):
        out = run()
        self.assertEqual((out["verdict"], out["basis"]), ("INDETERMINATE", "not_down"))

    def test_a_separated_residual_under_half_of_the_fall_is_partial(self):
        out = run(cone=(0.25, 0.25, 0.25), outcome=(0.2, 0.2, 0.2))
        self.assertEqual((out["verdict"], out["basis"]), ("INDETERMINATE", "partial"))
        self.assertLess(out["fraction_remaining"], 0.5)

    def test_a_large_residual_that_is_not_separated_is_unresolved(self):
        out = run(cone=(0.9, 0.9, 0.9), outcome=(0.1, 0.2, 0.9))
        self.assertEqual((out["verdict"], out["basis"]), ("INDETERMINATE", "unresolved"))
        self.assertGreaterEqual(out["fraction_remaining"], 0.5)

    def test_outcome_genes_that_fall_less_than_the_markers_are_an_artifact(self):
        out = run(cone=(0.2, 0.2, 0.2), outcome=(0.5, 0.5, 0.5))
        self.assertEqual(out["verdict"], "ARTIFACT")
        self.assertGreater(out["delta"]["A"], 0)

    def test_fewer_than_two_outcome_genes_is_infeasible(self):
        out = run(outcome=(0.2, 0.2, 0.2), drop=OUTCOME[1:])
        self.assertEqual((out["verdict"], out["basis"]), ("INDETERMINATE", "infeasible"))
        self.assertIn("cone_outcome", out["why"])

    def test_the_size_of_a_library_changes_nothing(self):
        one = run(cone=(0.7, 0.6, 0.5), outcome=(0.3, 0.2, 0.25))
        other = run(cone=(0.7, 0.6, 0.5), outcome=(0.3, 0.2, 0.25), library=(9, 1, 4, 2, 2, 30))
        for key in ("P", "C", "A"):
            self.assertAlmostEqual(one["delta"][key], other["delta"][key], places=9)
        self.assertEqual(one["verdict"], other["verdict"])

    def test_every_animal_and_every_gene_is_reported(self):
        out = run(cone=(0.8, 0.8, 0.8), outcome=(0.2, 0.2, 0.2))
        self.assertEqual([a["column"] for a in out["per_animal"]], ["w1", "w2", "w3", "m1", "m2", "m3"])
        self.assertEqual({a["group"] for a in out["per_animal"]}, {"control", "case"})
        self.assertEqual(set(out["per_gene"]), set(MARKERS + OUTCOME + ROD_ID + ROD_OUT + OTHER))
        self.assertAlmostEqual(out["per_gene"]["Opn1sw"]["log2_ratio"], np.log2(0.2), delta=0.02)

    def test_a_gene_under_the_floor_in_the_controls_is_left_out_and_named(self):
        low = table(outcome=(0.2, 0.2, 0.2))
        low["values"]["Cnga3"] = low["values"]["Cnga3"] * 1e-4
        out = artifact.contrast(low, SPEC, SETS, RULE)
        self.assertIn("Cnga3", out["genes"]["cone_outcome"]["below_floor"])
        self.assertNotIn("Cnga3", out["genes"]["cone_outcome"]["used"])

    def test_the_identity_only_markers_and_each_marker_left_out_are_reported(self):
        out = run(cone=(0.8, 0.8, 0.8), outcome=(0.2, 0.2, 0.2))
        self.assertEqual(out["sensitivity"]["identity_markers"]["markers"], ["Arr3", "Rxrg"])
        self.assertEqual(sorted(out["sensitivity"]["identity_markers"]["outcome"]), sorted(OUTCOME + ["Gnat2", "Pde6h"]))
        self.assertEqual([s["left_out"] for s in out["sensitivity"]["leave_one_marker_out"]], MARKERS)
        self.assertTrue(out["sensitivity"]["stable"])

    def test_the_rod_readings_are_reported_and_take_no_part_in_the_verdict(self):
        intact = run(cone=(0.8, 0.8, 0.8), outcome=(0.2, 0.2, 0.2))
        lost = run(cone=(0.8, 0.8, 0.8), outcome=(0.2, 0.2, 0.2), rod=(0.1, 0.1, 0.1))
        self.assertEqual(intact["verdict"], lost["verdict"])
        self.assertAlmostEqual(lost["controls"]["rod_outcome_over_rod_markers"]["delta"], 0.0, places=9)
        self.assertLess(lost["controls"]["rod_outcome_over_cone_markers"]["delta"], -2.5)
        self.assertLess(lost["controls"]["rod_markers"]["delta"], -2.5)


class Exact(unittest.TestCase):
    def test_the_smallest_p_of_a_design(self):
        self.assertEqual(artifact.smallest(3, 3), Fraction(1, 10))
        self.assertEqual(artifact.smallest(4, 4), Fraction(1, 35))
        self.assertEqual(artifact.smallest(4, 3), Fraction(1, 35))

    def test_three_against_three_separates_only_when_no_value_overlaps(self):
        self.assertTrue(artifact.separated([1, 2, 3], [4, 5, 6], Fraction(1, 20)))
        self.assertFalse(artifact.separated([1, 2, 4], [3, 5, 6], Fraction(1, 20)))

    def test_four_against_four_keeps_one_twentieth(self):
        self.assertTrue(artifact.separated([1, 2, 3, 4], [5, 6, 7, 8], Fraction(1, 20)))
        self.assertFalse(artifact.separated([1, 2, 5, 6], [3, 4, 7, 8], Fraction(1, 20)))


class Deconvolution(unittest.TestCase):
    def test_small_nnls_agrees_with_scipy(self):
        rng = np.random.default_rng(5)
        for _ in range(60):
            a, b = rng.uniform(0, 1, (9, 3)), rng.uniform(-1, 2, 9)
            self.assertTrue(np.allclose(artifact.nnls3(a, b), nnls(a, b)[0], atol=1e-8))

    def shares(self):
        return {**{g: dict(cone=0.8, rod=0.15, other=0.05) for g in MARKERS + OUTCOME},
                **{g: dict(cone=0.02, rod=0.9, other=0.08) for g in ROD_ID + ROD_OUT},
                **{g: dict(cone=0.01, rod=0.09, other=0.9) for g in OTHER}}

    def mixture(self, rho, within=1.0):
        shares = self.shares()
        return {g: (s["cone"] * rho[0] + s["rod"] * rho[1] + s["other"] * rho[2]) * (within if g in OUTCOME else 1)
                for g, s in shares.items()}

    def test_a_mixture_of_classes_is_recovered_and_leaves_no_residual(self):
        rho, residual = artifact.deconvolve(self.mixture((0.5, 0.2, 1.3)), self.shares(), SETS)
        self.assertTrue(np.allclose([rho["cone"], rho["rod"], rho["other"]], (0.5, 0.2, 1.3), atol=1e-9))
        self.assertAlmostEqual(residual, 0.0, places=9)

    def test_a_fall_inside_cones_shows_as_a_residual(self):
        _, residual = artifact.deconvolve(self.mixture((0.5, 0.2, 1.3), within=0.5), self.shares(), SETS)
        self.assertAlmostEqual(residual, -1.0, places=9)

    def test_a_class_without_a_signature_gene_is_not_estimated(self):
        ratios = {g: v for g, v in self.mixture((0.5, 0.2, 1.3)).items() if g not in OTHER}
        self.assertEqual(artifact.deconvolve(ratios, self.shares(), SETS), (None, None))


class Reference(unittest.TestCase):
    def setUp(self):
        self.names = list(single_cell.LABELS) + ["Pde6c", "Gnb3", "Glul"]
        cells = dict(cone=[0, 0, 0, 9, 9, 9, 0, 6, 1, 0], rod=[9, 9, 9, 0, 0, 0, 0, 0, 2, 0],
                     other=[0, 0, 0, 0, 0, 0, 0, 0, 4, 7], mixed=[9, 9, 9, 9, 9, 9, 9, 3, 3, 3])
        order = ["cone", "cone", "rod", "rod", "rod", "other", "mixed", "cone", "rod", "other"]
        self.tags = np.array([3, 4, 3, 4, 4, 3, 3, 1, 2, 1])
        self.matrix = csc_matrix(np.array([cells[k] for k in order], dtype=np.int64).T)
        self.spec = dict(animals=[3, 4], genes=["Arr3", "Pde6c", "Gnb3", "Glul", "Absent"])

    def test_shares_come_from_the_wild_type_animals_only(self):
        ref = artifact.reference(self.names, self.matrix, self.tags, self.spec)
        self.assertEqual(ref["cells"], dict(cone=2, rod=3, other=1, mixed=1))
        self.assertEqual(ref["genes"]["Pde6c"]["counts"], dict(cone=12, rod=0, other=0))
        self.assertEqual(ref["genes"]["Pde6c"]["share"]["cone"], 1.0)
        self.assertAlmostEqual(ref["genes"]["Gnb3"]["share"]["cone"], 2 / (2 + 6 + 4))
        changed = self.matrix.tolil()
        changed[:, 7] = 50
        again = artifact.reference(self.names, changed.tocsc(), self.tags, self.spec)
        self.assertEqual(again["genes"], ref["genes"])

    def test_the_shares_of_a_gene_add_up_to_one_and_an_absent_gene_is_named(self):
        ref = artifact.reference(self.names, self.matrix, self.tags, self.spec)
        for gene in ("Arr3", "Pde6c", "Gnb3", "Glul"):
            self.assertAlmostEqual(sum(ref["genes"][gene]["share"].values()), 1.0)
        self.assertEqual(ref["absent"], ["Absent"])
        self.assertAlmostEqual(sum(ref["rna_share"].values()), 1.0)

    def test_an_outcome_gene_is_kept_when_cones_hold_half_of_its_counts(self):
        ref = artifact.reference(self.names, self.matrix, self.tags, self.spec)
        self.assertEqual(artifact.kept(ref, ["Pde6c", "Gnb3", "Absent"], "cone", 0.5), ["Pde6c"])


def gz(text):
    return gzip.compress(text.encode("utf-8"))


def xlsx(rows, strings):
    """A minimal workbook. A cell is (reference, value); a str value goes to the shared strings."""
    def cell(ref, value):
        if isinstance(value, str):
            return f'<c r="{ref}" t="s"><v>{strings.index(value)}</v></c>'
        return f'<c r="{ref}"><v>{value}</v></c>'
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    sheet = f'<worksheet {ns}><sheetData>' + "".join(
        f'<row r="{i}">' + "".join(cell(*c) for c in row) + "</row>" for i, row in enumerate(rows, 1)
    ) + "</sheetData></worksheet>"
    shared = f'<sst {ns}>' + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>"
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", sheet)
        z.writestr("xl/sharedStrings.xml", shared)
    return out.getvalue()


class Loaders(unittest.TestCase):
    def test_a_delimited_table_sums_repeated_symbols_and_drops_counter_rows(self):
        raw = gz("Genes\ta\tb\tnote\nArr3\t1\t2\tx\nArr3\t10\t20\tx\nRxrg\t5\t6\tx\n__no_feature\t1000\t1000\tx\n")
        fmt = dict(kind="delimited", separator="\t", key="Genes", drop_prefix=["__"])
        out = artifact.load(fmt, raw, ["b", "a"], ["Arr3", "Rxrg", "Gnat2"])
        self.assertEqual(out["columns"], ["b", "a"])
        self.assertEqual(out["values"]["Arr3"].tolist(), [22.0, 11.0])
        self.assertEqual(out["total"].tolist(), [28.0, 16.0])
        self.assertNotIn("Gnat2", out["values"])

    def test_a_symbol_column_other_than_the_first_can_be_the_key(self):
        raw = gz('id\ta_count\tSymbol\nENS1\t4\tArr3\nENS2\t6\t"Rxrg"\n')
        fmt = dict(kind="delimited", separator="\t", key="Symbol", drop_prefix=[])
        out = artifact.load(fmt, raw, ["a_count"], ["Arr3", "Rxrg"])
        self.assertEqual((out["values"]["Arr3"].tolist(), out["values"]["Rxrg"].tolist()), ([4.0], [6.0]))

    def test_a_missing_column_stops_the_load(self):
        fmt = dict(kind="delimited", separator="\t", key="Genes", drop_prefix=[])
        with self.assertRaisesRegex(ValueError, "column"):
            artifact.load(fmt, gz("Genes\ta\nArr3\t1\n"), ["a", "zz"], ["Arr3"])

    def test_a_workbook_is_read_by_cell_reference_not_by_position(self):
        strings = ["Gene", "skip", "w", "m", "Arr3", "Rxrg"]
        rows = [[("A1", "Gene"), ("B1", "skip"), ("C1", "w"), ("D1", "m")],
                [("A2", "Arr3"), ("B2", 99), ("C2", 3), ("D2", 4.5)],
                [("A3", "Rxrg"), ("D3", 7)],  # No cell B3 and no cell C3.
                [("A4", "Arr3"), ("C4", 1), ("D4", 1)]]
        fmt = dict(kind="xlsx", sheet="xl/worksheets/sheet1.xml", key="Gene")
        out = artifact.load(fmt, xlsx(rows, strings), ["w", "m"], ["Arr3", "Rxrg"])
        self.assertEqual(out["values"]["Arr3"].tolist(), [4.0, 5.5])
        self.assertEqual(out["values"]["Rxrg"].tolist(), [0.0, 7.0])
        self.assertEqual(out["total"].tolist(), [4.0, 12.5])

    def test_a_series_matrix_averages_the_probe_sets_of_a_gene_on_the_linear_scale(self):
        raw = gz('!Series_title\t"x"\n!series_matrix_table_begin\n"ID_REF"\t"G1"\t"G2"\n'
                 '"p1"\t3\t5\n"p2"\t5\t5\n"p3"\t10\t11\n"p9"\t12\tnull\n!series_matrix_table_end\n')
        fmt = dict(kind="series_matrix", probesets=dict(Arr3=["p1", "p2"], Rxrg=["p3"], Gnat2=["absent"]))
        out = artifact.load(fmt, raw, ["G2", "G1"], ["Arr3", "Rxrg", "Gnat2"])
        self.assertEqual(out["values"]["Arr3"].tolist(), [32.0, 20.0])
        self.assertEqual(out["values"]["Rxrg"].tolist(), [2048.0, 1024.0])
        self.assertNotIn("Gnat2", out["values"])
        self.assertIsNone(out["total"])
        self.assertEqual(out["scale"], "log2 values, read as 2 to the power of the value")

    def test_a_series_matrix_of_linear_values_is_left_as_it_is(self):
        raw = gz('!series_matrix_table_begin\n"ID_REF"\t"G1"\n"p1"\t300\n"p3"\t50\n!series_matrix_table_end\n')
        fmt = dict(kind="series_matrix", probesets=dict(Arr3=["p1"]))
        out = artifact.load(fmt, raw, ["G1"], ["Arr3"])
        self.assertEqual(out["values"]["Arr3"].tolist(), [300.0])
        self.assertEqual(out["scale"], "linear values")

    def test_bytes_that_do_not_match_the_pin_are_refused(self):
        pin = dict(name="t.txt.gz", bytes=3, sha256=sha256(b"abc").hexdigest())
        self.assertEqual(artifact.authentic(b"abc", pin), b"abc")
        with self.assertRaisesRegex(ValueError, "pin"):
            artifact.authentic(b"abd", pin)


class Analyze(unittest.TestCase):
    def plan(self):
        return dict(id=artifact.ID, genes=SETS, rule=RULE, datasets=[
            dict(id="D1", held=False, contrasts=[dict(SPEC, age="P30", stage_source="KAR-06")]),
            dict(id="D2", held=True, contrasts=[dict(SPEC, age="3 months", stage_source="TOM-06")])])

    def reference(self):
        return dict(genes={g: dict(share=s) for g, s in Deconvolution().shares().items()},
                    rna_share=dict(cone=0.03, rod=0.57, other=0.40))

    def test_a_held_dataset_is_not_read_and_says_so(self):
        result = artifact.analyze(self.plan(), self.reference(), dict(D1=table(cone=(0.4,) * 3, outcome=(0.4,) * 3)))
        by_id = {d["id"]: d for d in result["datasets"]}
        self.assertEqual(by_id["D2"]["status"], "HELD")
        self.assertNotIn("contrasts", by_id["D2"])
        self.assertEqual(by_id["D1"]["contrasts"][0]["verdict"], "ARTIFACT")
        self.assertEqual(result["summary"], dict(ARTIFACT=1, SURVIVES=0, INDETERMINATE=0, held=1))

    def test_a_held_dataset_is_read_only_after_its_release(self):
        tables = dict(D1=table(cone=(0.4,) * 3, outcome=(0.4,) * 3), D2=table(cone=(0.8,) * 3, outcome=(0.2,) * 3))
        result = artifact.analyze(self.plan(), self.reference(), tables, released=["D2"])
        by_id = {d["id"]: d for d in result["datasets"]}
        self.assertEqual((by_id["D2"]["status"], by_id["D2"]["released"]), ("RUN", True))
        self.assertEqual(by_id["D2"]["contrasts"][0]["verdict"], "SURVIVES")
        self.assertFalse(by_id["D1"]["released"])
        self.assertEqual(result["summary"], dict(ARTIFACT=1, SURVIVES=1, INDETERMINATE=0, held=0))
        page = artifact.markdown(self.plan(), result)
        self.assertEqual(page.count("read after the owner's release"), 1)

    def test_a_dataset_takes_the_verdict_that_all_its_contrasts_share(self):
        plan = self.plan()
        plan["datasets"][0]["contrasts"].append(dict(SPEC, name="the same again", age="P60", stage_source="KAR-06"))
        result = artifact.analyze(plan, self.reference(), dict(D1=table(cone=(0.4,) * 3, outcome=(0.4,) * 3)))
        self.assertEqual((result["datasets"][0]["verdict"], result["datasets"][0]["basis"]), ("ARTIFACT", "every contrast"))
        self.assertEqual(result["by_dataset"], dict(D1="ARTIFACT", D2="HELD"))

    def test_a_dataset_whose_contrasts_disagree_is_indeterminate(self):
        plan = self.plan()
        swapped = dict(SPEC, name="roles swapped", case=SPEC["control"], control=SPEC["case"], age="P60", stage_source="KAR-06")
        plan["datasets"][0]["contrasts"].append(swapped)
        result = artifact.analyze(plan, self.reference(), dict(D1=table(cone=(0.4,) * 3, outcome=(0.4,) * 3)))
        self.assertEqual([c["verdict"] for c in result["datasets"][0]["contrasts"]], ["ARTIFACT", "INDETERMINATE"])
        self.assertEqual((result["datasets"][0]["verdict"], result["datasets"][0]["basis"]), ("INDETERMINATE", "contrasts_disagree"))
        self.assertIn("contrasts_disagree", artifact.markdown(plan, result))

    def test_the_cone_share_of_each_animal_is_estimated_from_the_reference(self):
        result = artifact.analyze(self.plan(), self.reference(), dict(D1=table(cone=(0.5,) * 3, outcome=(0.5,) * 3)))
        animals = result["datasets"][0]["contrasts"][0]["per_animal"]
        wild, model = animals[0], animals[3]
        self.assertAlmostEqual(wild["cone_rna_share"], 0.03, places=3)
        self.assertLess(model["cone_rna_share"], 0.5 * 0.03 * 1.2)
        self.assertAlmostEqual(model["cone_relative"], 0.5, delta=0.02)

    def test_the_page_states_grade_verdicts_and_what_was_not_estimated(self):
        plan = self.plan()
        result = artifact.analyze(plan, self.reference(), dict(D1=table(cone=(0.4,) * 3, outcome=(0.4,) * 3, drop=OTHER)))
        page = artifact.markdown(plan, result)
        for text in ("F2", "D1", "ARTIFACT", "D2", "HELD", "not estimated"):
            self.assertIn(text, page)
        self.assertNotIn("None", page)
        self.assertNotIn("nan", page.lower())


class Committed(unittest.TestCase):
    """The pre-registration that is in the repository."""

    @classmethod
    def setUpClass(cls):
        cls.plan = artifact.plan()
        cls.reference = json.loads(artifact.REFERENCE.read_text(encoding="utf-8"))
        cls.screen = json.loads(screen.SCREEN.read_text(encoding="utf-8"))

    def test_the_plan_takes_its_datasets_and_pins_from_the_screen(self):
        rows = {r["id"]: r for r in self.screen["rows"] if r["status"] == "ELIGIBLE" or "HELD_FOR_OWNER" in r["reasons"]}
        self.assertEqual({d["id"] for d in self.plan["datasets"]}, set(rows))
        for dataset in self.plan["datasets"]:
            row = rows[dataset["id"]]
            self.assertEqual(dataset["held"], row["status"] != "ELIGIBLE")
            for key in ("url", "bytes", "sha256"):
                self.assertEqual(dataset["table"][key], row["table"][key])
            self.assertEqual([(c["name"], c["case"], c["control"]) for c in dataset["contrasts"]],
                             [(c["name"], c["case_columns"], c["control_columns"]) for c in row["contrasts"]])

    def test_markers_outcomes_and_controls_share_no_gene_and_no_mutated_gene_is_used(self):
        genes = self.plan["genes"]
        sets = [genes[k] for k in ("cone_markers", "cone_outcome", "rod_markers", "rod_outcome", "other_signature")]
        flat = [g for s in sets for g in s]
        self.assertEqual(len(flat), len(set(flat)))
        self.assertEqual(genes["cone_markers"], ["Arr3", "Rxrg", "Gnat2", "Pde6h"])
        self.assertFalse({"Rho", "Pde6b", "Rpe65"} & set(flat))
        self.assertLessEqual(set(genes["identity_markers"]), set(genes["cone_markers"]))

    def test_the_reference_is_the_pinned_matrix_and_its_wild_type_animals(self):
        source = single_cell.sources()
        self.assertEqual(self.reference["matrix_sha256"], source["matrix"]["sha256"])
        self.assertEqual(self.reference["metadata_sha256"], source["metadata"]["sha256"])
        self.assertEqual(self.reference["animals"], list(single_cell.GROUPS["WT"]))
        self.assertEqual(self.plan["reference"]["sha256"], sha256(artifact.REFERENCE.read_bytes()).hexdigest())

    def test_the_plan_cites_the_screen_as_committed_and_has_opened_no_outcome(self):
        self.assertEqual(self.plan["screen"]["sha256"], sha256(screen.SCREEN.read_bytes()).hexdigest())
        self.assertEqual(self.plan["outcomes_opened"], 0)
        self.assertFalse(artifact.RELEASE.exists() and not artifact.RESULT.exists())

    def test_every_gene_of_the_array_has_its_probe_sets_fixed_in_the_plan(self):
        array = next(d for d in self.plan["datasets"] if d["format"]["kind"] == "series_matrix")
        used = {g for key in artifact.SETS for g in self.plan["genes"][key]}
        self.assertEqual(set(array["format"]["probesets"]), used)
        self.assertEqual(array["identifiers"]["without_probe_set"], [g for g, p in array["format"]["probesets"].items() if not p])

    @unittest.skipUnless(os.environ.get("RETINA_C5_MATRIX"), "needs the pinned single-cell matrix of GSE183206")
    def test_the_reference_is_rebuilt_from_the_pinned_matrix(self):
        from retina_cycle5.within_cone import read

        names, matrix, tags = read(os.environ["RETINA_C5_MATRIX"])
        spec = dict(animals=self.reference["animals"], genes=list(self.reference["genes"]))
        again = json.loads(json.dumps(artifact._rounded(artifact.reference(names, matrix, tags, spec))))
        for key in ("cells", "counts", "rna_share", "genes", "absent"):
            self.assertEqual(again[key], self.reference[key], key)

    def test_the_outcome_genes_are_the_candidates_that_the_reference_keeps(self):
        genes, rule = self.plan["genes"], self.plan["reference"]["filters"]
        for kind, cls in (("cone_outcome", "cone"), ("other_signature", "other")):
            self.assertEqual(genes[kind], artifact.kept(self.reference, genes[kind + "_candidates"], cls, rule[cls]))
        for gene in genes["cone_markers"]:
            self.assertGreaterEqual(self.reference["genes"][gene]["share"]["cone"], rule["cone"], gene)

    def test_the_rule_is_fixed_in_the_plan(self):
        rule = self.plan["rule"]
        self.assertEqual((rule["alpha"], rule["fraction"], rule["minimum_genes"]), ("1/20", "1/2", 2))
        self.assertEqual(self.plan["grade"], "F2, exploratory")
        self.assertEqual(self.plan["verdicts"], ["ARTIFACT", "SURVIVES", "INDETERMINATE"])

    def test_the_inventory_lists_the_pre_registration(self):
        listed = (screen.DATA / "artifact/artifact.sha256").read_text(encoding="utf-8")
        for path in ("manifests/cycle5/artifact/plan.json", "manifests/cycle5/artifact/reference.json",
                     "retina_cycle5/artifact.py", "tests/cycle5/test_artifact.py"):
            self.assertIn("  " + path, listed)


if __name__ == "__main__":
    unittest.main()
