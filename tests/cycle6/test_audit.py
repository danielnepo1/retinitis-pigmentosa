"""T: the audit implementations on small inputs whose answer is known, and the defects they correct."""

from fractions import Fraction as F
import gzip
import unittest

from retina_cycle6 import artifact_audit as aa, sorted_audit as sa, util


def counts_file(rows):
    lines = ["# Program:featureCounts", "Geneid\tChr\tStart\tEnd\tStrand\tLength\tsample.bam"]
    lines += [f"{gene}\t1\t1\t2\t+\t1\t{count}" for gene, count in rows]
    return gzip.compress("\n".join(lines).encode())


class Sorted(unittest.TestCase):
    wanted = {f"ENS{i}": g for i, g in enumerate(sa.GENES)}

    def sample(self, scale=1):
        rows = [(f"ENS{i}", 100 * scale) for i in range(len(sa.GENES))] + [("ENSother", 998_800 * scale), ("ENSzero", 0)]
        return sa.parse(counts_file(rows), self.wanted)

    def test_parse_counts_total_and_detected(self):
        found = self.sample()
        self.assertEqual((found["total"], found["detected"]), (1_000_000, 13))
        self.assertEqual(found["counts"]["Gnat2"], 100)

    def test_level_and_scores(self):
        one = sa.describe(self.sample())
        self.assertAlmostEqual(one["level"]["Gnat2"], 6.658211482751795)   # log2(100 + 1)
        self.assertEqual(one["excluded"], [])
        self.assertAlmostEqual(one["scores"]["co_primary"], 0.0)

    def test_a_missing_gene_stops_the_parse(self):
        with self.assertRaises(ValueError):
            sa.parse(counts_file([("ENS0", 1)]), self.wanted)

    def test_zero_total_is_an_exclusion_and_not_an_error(self):
        empty = dict(total=0, detected=0, counts=dict.fromkeys(sa.GENES, 0))
        one = sa.describe(empty)
        self.assertEqual(one["excluded"], ["LIBRARY_BELOW_MINIMUM"])
        self.assertIsNone(one["scores"])
        from retina_cycle5 import sorted_cones   # the old function, called only to show the defect (comment 5114912167)
        sets = sa.plan()["genes"]["sets"]
        old = dict(total=0, counts={identifier: 0 for group in sets.values() for identifier in group.values()})
        with self.assertRaises(ZeroDivisionError):
            sorted_cones.scores(old, sets)

    def test_small_library_and_missing_identity(self):
        small = sa.describe(self.sample())
        small = sa.describe(dict(small, total=400_000))
        self.assertIn("LIBRARY_BELOW_MINIMUM", small["excluded"])
        weak = self.sample()
        weak["counts"]["Arr3"] = 9
        self.assertIn("CONE_IDENTITY_NOT_DETECTED", sa.describe(weak)["excluded"])

    def test_both_groups_paired_cannot_reach_alpha(self):
        found = sa.both_paired([1, 2, 3, 4, 5, 6], [11, 12, 13, 14, 15, 16])
        self.assertEqual((found["pairings"], found["p_min"], found["below_alpha"]), (225, F(1, 10), 0))


class Artifact(unittest.TestCase):
    rule = dict(alpha="1/20", fraction="1/2", minimum_genes=2, floor=1.0)

    def test_verdict_rule(self):
        sep = lambda p, a: dict(P=p, C=True, A=a)
        self.assertEqual(aa.decide(dict(P=0.2, C=0.0, A=0.2), sep(True, True), 0.5)[:2], ("INDETERMINATE", "not_down"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-0.9, A=-0.1), sep(False, False), 0.5)[:2], ("INDETERMINATE", "not_down"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-0.2, A=-0.8), sep(True, True), 0.5)[:2], ("SURVIVES", "residual"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-0.9, A=-0.1), sep(True, False), 0.5)[:2], ("ARTIFACT", "explained"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-1.1, A=0.1), sep(True, False), 0.5)[:2], ("ARTIFACT", "explained"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-0.8, A=-0.2), sep(True, True), 0.5)[:2], ("INDETERMINATE", "partial"))
        self.assertEqual(aa.decide(dict(P=-1.0, C=-0.2, A=-0.8), sep(True, False), 0.5)[:2], ("INDETERMINATE", "unresolved"))
        self.assertEqual(aa.decide(dict(P=None, C=-0.2, A=None), sep(True, False), 0.5)[:2], ("INDETERMINATE", "infeasible"))

    def table(self, genes):
        columns = [f"s{i}" for i in range(6)]
        return dict(kind="array", totals=None, genes={g: dict(zip(columns, v)) for g, v in genes.items()}, note={}), \
            dict(control=columns[:3], case=columns[3:])

    def test_index_is_log2_of_the_mean_ratio(self):
        table, one = self.table(dict(m1=[2, 2, 2, 1, 1, 1], m2=[4, 4, 4, 2, 2, 2], o1=[1, 1, 1, 1, 1, 1], o2=[3, 3, 3, 3, 3, 3]))
        found = aa.read_contrast(table, one, dict(markers=["m1", "m2"], outcome=["o1", "o2"]), self.rule)
        self.assertAlmostEqual(found["R0_recorded"]["delta"]["C"], -1.0)
        self.assertAlmostEqual(found["R0_recorded"]["delta"]["P"], 0.0)
        self.assertAlmostEqual(found["R0_recorded"]["delta"]["A"], 1.0)
        self.assertEqual(found["smallest_p"], F(1, 10))

    def test_the_refit_can_differ_from_the_recorded_procedure(self):
        # The weight of a gene inside an index depends on who the controls are (comment 5114912073).
        table, one = self.table(dict(m1=[1, 1, 1, 1, 1, 1], m2=[1, 1, 1, 1, 1, 1],
                                     o1=[6, 9, 7, 9, 4, 5], o2=[19, 38, 57, 32, 55, 33]))
        found = aa.read_contrast(table, one, dict(markers=["m1", "m2"], outcome=["o1", "o2"]), self.rule)
        self.assertEqual((found["R0_recorded"]["p"]["P"], found["R1_refit"]["p"]["P"]), (F(4, 5), F(17, 20)))
        self.assertAlmostEqual(found["R0_recorded"]["delta"]["P"], found["R1_refit"]["delta"]["P"])
        self.assertEqual(found["R2_pooled"]["p"]["P"].denominator in (1, 2, 5, 10), True)   # permuting fixed indices is symmetric

    def test_floor_and_missing_genes(self):
        table, one = self.table(dict(m1=[2, 2, 2, 1, 1, 1], m2=[4, 4, 4, 2, 2, 2], o1=[0, 0, 0, 1, 1, 1], o2=[3, 3, 3, 3, 3, 3]))
        found = aa.read_contrast(table, one, dict(markers=["m1", "m2"], outcome=["o1", "o2", "absent"]), self.rule)
        self.assertEqual((found["states"]["o1"], found["states"]["absent"]), ("below_floor", "missing"))
        self.assertEqual(found["R0_recorded"]["basis"], "infeasible")

    def test_count_like_tables_add_rows_of_one_symbol(self):
        raw = "Genes\ta\tb\nG1\t1\t2\nG1\t3\t4\n__no_feature\t100\t100\nG2\tx\t5\n".encode()
        genes, totals, kind = aa.delimited(raw, dict(separator="\t", key="Genes", drop_prefix=["__"]), ["a", "b"])
        self.assertEqual((genes["G1"], totals, kind), ({"a": 4.0, "b": 6.0}, {"a": 4.0, "b": 11.0}, "count_like"))
        self.assertIsNone(genes["G2"]["a"])


class Compare(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(util.compare(-0.203437, -0.20343749), "MATCH")
        self.assertEqual(util.compare(-0.203437, -0.2034376), "MATCH_WITHIN_ROUNDING")
        self.assertEqual(util.compare(-0.203437, -0.2035), "MISMATCH")
        self.assertEqual(util.compare({"exact": "1/231", "value": 0.004329}, F(1, 231), "fraction"), "MATCH")
        self.assertEqual(util.compare("1/10", F(1, 20), "fraction"), "MISMATCH")
        self.assertEqual(util.compare(None, 1.0), "MISMATCH")
        self.assertEqual(util.compare(["a"], ["a"], "exact"), "MATCH")

    def test_stored_values(self):
        self.assertEqual(util.stored(F(1, 3)), dict(exact="1/3", value=0.333333))
        self.assertIsNone(util.stored(float("nan")))


if __name__ == "__main__":
    unittest.main()
