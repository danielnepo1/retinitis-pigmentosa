"""C5-SORTED/1. Tests written with the plan, before any count of the public files was read.

The files used here are made in memory. No value of GSE161622 or GSE168503 enters a test.
"""

import copy
import gzip
import hashlib
import json
import math
import re
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from retina_cycle5 import ROOT, permutation as perm, sorted_cones as sc

SETS = dict(
    cone_phototransduction=dict(Gnat2="ENSMUSG00000009108", Cnga3="ENSMUSG00000026114", Pde6c="ENSMUSG00000024992",
                                Opn1mw="ENSMUSG00000031394", Opn1sw="ENSMUSG00000058831", Guca1b="ENSMUSG00000023979"),
    cone_identity=dict(Arr3="ENSMUSG00000060890", Rxrg="ENSMUSG00000015843"),
    rod=dict(Rho="ENSMUSG00000030324", Gnat1="ENSMUSG00000034837", Pde6b="ENSMUSG00000029491",
             Nrl="ENSMUSG00000040632"),
)
GENE = {symbol: identifier for members in SETS.values() for symbol, identifier in members.items()}
FILLER = "ENSMUSG00000099999"
FIRST = '# Program:featureCounts v1.6.2; Command:"featureCounts" "-p" "-o" "toy.txt" "toy.bam" '
COLUMNS = "Geneid\tChr\tStart\tEnd\tStrand\tLength\ttoy.bam"
RULES = dict(minimum_assigned_counts=500_000, minimum_identity_count=10, maximum_rod_minus_identity=1.0)


def raw(counts, total=1_000_000, first=FIRST, columns=COLUMNS, extra=()):
    """A count file. The listed genes get the given counts and one filler gene holds the rest of the total.

    With a total of one million, a count is its own value in counts per million.
    """
    rows = [(GENE[symbol], count) for symbol, count in counts.items()]
    rows.append((FILLER, total - sum(counts.values())))
    lines = [first, columns, *(f"{identifier}\t1\t1\t100\t+\t100\t{count}" for identifier, count in rows), *extra]
    return gzip.compress(("\n".join(lines) + "\n").encode("ascii"), mtime=0)


def planned(outcome=1023, identity=255, rod=15, **single):
    """Counts of the twelve planned genes. 1023, 255 and 15 per million are levels 10, 8 and 4."""
    counts = {symbol: outcome for symbol in SETS["cone_phototransduction"]}
    counts.update({symbol: identity for symbol in SETS["cone_identity"]})
    counts.update({symbol: rod for symbol in SETS["rod"]})
    counts.update(single)
    return counts


def retina(total=1_000_000, **levels):
    return sc.table(raw(planned(**levels), total), list(GENE.values()))


class Table(unittest.TestCase):
    def test_counts_are_read_by_identifier_and_the_total_is_every_row(self):
        got = sc.table(raw(dict(Gnat2=1023, Arr3=255)), [GENE["Gnat2"], GENE["Arr3"]])
        self.assertEqual(got["total"], 1_000_000)
        self.assertEqual(got["counts"], {GENE["Gnat2"]: 1023, GENE["Arr3"]: 255})
        self.assertEqual((got["rows"], got["detected"]), (3, 3))

    def test_a_gene_with_no_count_is_not_detected(self):
        got = sc.table(raw(dict(Gnat2=0, Arr3=255)), [GENE["Gnat2"]])
        self.assertEqual((got["rows"], got["detected"]), (3, 2))

    def test_a_file_without_a_planned_gene_is_refused(self):
        with self.assertRaisesRegex(ValueError, "ENSMUSG00000030324"):
            sc.table(raw(dict(Gnat2=1)), [GENE["Gnat2"], GENE["Rho"]])

    def test_a_repeated_identifier_is_refused(self):
        again = f"{GENE['Gnat2']}\t1\t1\t100\t+\t100\t7"
        with self.assertRaisesRegex(ValueError, "more than once"):
            sc.table(raw(dict(Gnat2=1), extra=[again]), [GENE["Gnat2"]])

    def test_a_file_that_is_not_a_featurecounts_table_is_refused(self):
        with self.assertRaisesRegex(ValueError, "featureCounts"):
            sc.table(raw(dict(Gnat2=1), first="# something else"), [GENE["Gnat2"]])
        with self.assertRaisesRegex(ValueError, "columns"):
            sc.table(raw(dict(Gnat2=1), columns="Geneid\tLength\ttoy.bam"), [GENE["Gnat2"]])

    def test_a_count_that_is_not_a_whole_number_is_refused(self):
        bad = "ENSMUSG00000000001\t1\t1\t100\t+\t100\t2.5"
        with self.assertRaisesRegex(ValueError, "whole number"):
            sc.table(raw(dict(Gnat2=1), extra=[bad]), [GENE["Gnat2"]])


class Levels(unittest.TestCase):
    def test_a_level_is_log2_of_counts_per_million_plus_one(self):
        self.assertEqual(sc.level(1023, 1_000_000), 10.0)
        self.assertEqual(sc.level(0, 1_000_000), 0.0)
        self.assertAlmostEqual(sc.level(5, 2_000_000), math.log2(3.5), places=12)

    def test_scores_are_means_of_levels(self):
        got = sc.scores(retina(), SETS)
        self.assertEqual((got["primary"], got["identity"], got["rod"]), (10.0, 8.0, 4.0))

    def test_the_co_primary_scale_is_the_primary_score_minus_the_identity_score(self):
        got = sc.scores(retina(outcome=255, identity=1023), SETS)
        self.assertEqual(got["co_primary"], -2.0)
        self.assertEqual(got["rod_minus_identity"], -6.0)

    def test_a_score_is_the_mean_of_logs_and_not_the_log_of_the_mean(self):
        got = sc.scores(retina(Gnat2=3, Cnga3=3, Pde6c=3), SETS)
        self.assertEqual(got["primary"], (3 * 2.0 + 3 * 10.0) / 6)

    def test_each_gene_keeps_its_count_and_its_level(self):
        got = sc.scores(retina(Opn1sw=63), SETS)
        self.assertEqual(got["genes"]["Opn1sw"], dict(set="cone_phototransduction", count=63, cpm=63.0, level=6.0))
        self.assertEqual(len(got["genes"]), 12)


class Quality(unittest.TestCase):
    def reasons(self, **changes):
        sample = retina(**changes)
        return sc.excluded(sample, sc.scores(sample, SETS), RULES)

    def test_a_clean_retina_is_kept(self):
        self.assertEqual(self.reasons(), [])

    def test_a_library_below_the_minimum_is_excluded(self):
        self.assertEqual(self.reasons(total=499_999), ["LIBRARY_BELOW_MINIMUM"])
        self.assertEqual(self.reasons(total=500_000), [])

    def test_an_identity_gene_below_ten_counts_is_excluded(self):
        self.assertEqual(self.reasons(Rxrg=9), ["CONE_IDENTITY_NOT_DETECTED"])
        self.assertEqual(self.reasons(Rxrg=10), [])
        self.assertEqual(self.reasons(Arr3=0), ["CONE_IDENTITY_NOT_DETECTED"])

    def test_rod_markers_more_than_one_unit_above_the_identity_genes_exclude(self):
        self.assertEqual(self.reasons(rod=1023), ["ROD_ABOVE_CONE_IDENTITY"])  # 10 against 8
        self.assertEqual(self.reasons(rod=511), [])  # 9 against 8: one unit is still kept

    def test_every_broken_rule_is_named(self):
        self.assertEqual(self.reasons(total=400_000, identity=4, rod=40_000),
                         ["LIBRARY_BELOW_MINIMUM", "CONE_IDENTITY_NOT_DETECTED", "ROD_ABOVE_CONE_IDENTITY"])


def group(prefix, values):
    return {f"{prefix}{number}": float(value) for number, value in enumerate(values, 1)}


LOW, HIGH = group("r", [1, 2, 3, 4, 5, 6]), group("w", [7, 8, 9, 10, 11, 12])
ALPHA = F(1, 20)


class Compare(unittest.TestCase):
    def test_the_difference_is_the_case_mean_minus_the_control_mean(self):
        got = sc.compare(LOW, HIGH)
        self.assertEqual(got["means"], dict(case=3.5, control=9.5))
        self.assertEqual((got["difference"], got["lower"]), (-6.0, True))
        self.assertFalse(sc.compare(HIGH, LOW)["lower"])

    def test_complete_separation_of_six_and_six_is_two_assignments_in_924(self):
        got = sc.compare(LOW, HIGH)
        self.assertEqual((got["assignments"], got["p"], got["smallest_p"]), (924, F(1, 462), F(1, 462)))
        self.assertEqual((got["p_lower"], got["p_upper"]), (F(1, 924), F(1)))

    def test_the_two_sided_p_doubles_the_smaller_tail(self):
        got = sc.compare(group("r", [1, 2, 3]), group("w", [4, 5, 6, 7]))
        self.assertEqual((got["assignments"], got["p"], got["smallest_p"]), (35, F(2, 35), F(2, 35)))

    def test_a_p_is_never_above_one(self):
        same = sc.compare(group("r", [1, 2, 3, 4, 5, 6]), group("w", [1, 2, 3, 4, 5, 6]))
        self.assertEqual((same["difference"], same["lower"], same["p"]), (0.0, False, F(1)))

    def test_a_design_that_cannot_reach_alpha_or_has_a_group_under_three_is_not_feasible(self):
        wide = group("w", range(4, 14))
        self.assertTrue(sc.compare(LOW, HIGH)["feasible"])
        self.assertTrue(sc.compare(group("r", [1, 2, 3]), group("w", [4, 5, 6, 7, 8]))["feasible"])  # 2/56
        self.assertFalse(sc.compare(group("r", [1, 2, 3]), group("w", [4, 5, 6, 7]))["feasible"])  # 2/35
        self.assertFalse(sc.compare(group("r", [1, 2]), wide)["feasible"])  # 2/66, but two retinas

    def test_the_interval_keeps_exactly_the_shifts_that_the_test_does_not_reject(self):
        case, control = group("r", [1.0, 2.5, 3.1, 4.7, 5.2, 6.9]), group("w", [6.0, 7.3, 8.8, 9.1, 10.4, 12.0])
        got = sc.compare(case, control)
        low, high = got["interval"]["low"], got["interval"]["high"]
        self.assertTrue(got["interval"]["finite"])
        self.assertLess(low, got["difference"])
        self.assertLess(got["difference"], high)
        for shift, rejected in ((low - 1e-6, True), (low + 1e-6, False), (high - 1e-6, False), (high + 1e-6, True)):
            moved = {name: value - shift for name, value in case.items()}
            self.assertEqual(sc.compare(moved, control)["p"] < ALPHA, rejected, shift)

    def test_no_interval_is_invented_when_the_design_cannot_reject(self):
        got = sc.compare(group("r", [1, 2, 3]), group("w", [4, 5, 6, 7]))
        self.assertEqual((got["interval"]["finite"], got["interval"]["low"], got["interval"]["high"]),
                         (False, None, None))

    def test_leave_one_out_gives_one_estimate_for_each_retina(self):
        got = sc.compare(LOW, HIGH)
        self.assertEqual(len(got["leave_one_out"]), 12)
        self.assertEqual(got["leave_one_out"][0], dict(left_out="r1", group="case", difference=-5.5))
        self.assertEqual(got["leave_one_out"][-1], dict(left_out="w6", group="control", difference=-5.5))
        self.assertTrue(got["leave_one_out_all_lower"])

    def test_leave_one_out_notices_a_change_of_sign(self):
        got = sc.compare(group("r", [5, 5, 5, 5, 5, -1]), group("w", [4.5] * 6))
        self.assertEqual((got["difference"], got["lower"]), (-0.5, True))
        self.assertEqual(got["leave_one_out"][5], dict(left_out="r6", group="case", difference=0.5))
        self.assertFalse(got["leave_one_out_all_lower"])


class Verdict(unittest.TestCase):
    def lower(self, **changes):
        return dict(sc.compare(LOW, HIGH), **changes)

    def test_lower_when_every_condition_holds(self):
        self.assertEqual(sc.verdict(self.lower(), self.lower()), dict(verdict="LOWER", reasons=[]))

    def test_not_lower_when_the_case_mean_is_not_lower_whatever_the_p(self):
        higher = sc.compare(HIGH, LOW)
        self.assertEqual(higher["p"], F(1, 462))
        self.assertEqual(sc.verdict(higher, self.lower()), dict(verdict="NOT_LOWER", reasons=[]))

    def test_equal_means_are_not_lower(self):
        same = sc.compare(group("r", [1, 2, 3, 4, 5, 6]), group("w", [1, 2, 3, 4, 5, 6]))
        self.assertEqual(sc.verdict(same, self.lower())["verdict"], "NOT_LOWER")

    def test_indeterminate_when_p_is_not_below_alpha(self):
        self.assertEqual(sc.verdict(self.lower(p=ALPHA), self.lower()),
                         dict(verdict="INDETERMINATE", reasons=["P_NOT_BELOW_ALPHA"]))

    def test_indeterminate_when_one_retina_carries_the_sign(self):
        self.assertEqual(sc.verdict(self.lower(leave_one_out_all_lower=False), self.lower()),
                         dict(verdict="INDETERMINATE", reasons=["LEAVE_ONE_OUT_CHANGES_SIGN"]))

    def test_indeterminate_when_the_other_scale_is_not_lower(self):
        self.assertEqual(sc.verdict(self.lower(), sc.compare(HIGH, LOW)),
                         dict(verdict="INDETERMINATE", reasons=["OTHER_SCALE_NOT_LOWER"]))

    def test_every_failed_condition_is_named(self):
        own = self.lower(p=F(1, 2), leave_one_out_all_lower=False)
        self.assertEqual(sc.verdict(own, sc.compare(HIGH, LOW))["reasons"],
                         ["P_NOT_BELOW_ALPHA", "LEAVE_ONE_OUT_CHANGES_SIGN", "OTHER_SCALE_NOT_LOWER"])

    def test_indeterminate_when_the_design_is_not_feasible(self):
        small = sc.compare(group("r", [1, 2, 3]), group("w", [4, 5, 6, 7]))
        self.assertTrue(small["lower"])
        self.assertEqual(sc.verdict(small, small), dict(verdict="INDETERMINATE", reasons=["INFEASIBLE"]))
        up = sc.compare(group("r", [4, 5, 6]), group("w", [1, 2, 3, 3.5]))
        self.assertEqual(sc.verdict(up, up), dict(verdict="INDETERMINATE", reasons=["INFEASIBLE"]))


class Pairing(unittest.TestCase):
    def test_six_retinas_make_three_pairs_in_fifteen_ways(self):
        ways = list(sc.pairings("abcdef"))
        self.assertEqual(len(ways), 15)
        self.assertEqual(len({frozenset(frozenset(pair) for pair in way) for way in ways}), 15)
        for way in ways:
            self.assertEqual(sorted(name for pair in way for name in pair), list("abcdef"))

    def test_complete_separation_stays_at_the_smallest_p_of_three_against_six(self):
        got = sc.paired(LOW, HIGH, "case")
        self.assertEqual((got["animals"], got["pairings"], got["assignments"]), (3, 15, 84))
        self.assertEqual((got["p_min"], got["p_max"], got["below_alpha"]), (F(1, 42), F(1, 42), 15))

    def test_the_p_depends_on_which_retinas_share_a_mouse(self):
        # 6.5 and 9.5 in one mouse give a mean of 8, above the lowest control. Three of the fifteen pairings
        # do that, and then three of the 84 assignments are as low as the observed one: p = 6/84.
        got = sc.paired(group("r", [1, 2, 3, 4, 6.5, 9.5]), HIGH, "case")
        self.assertEqual((got["p_min"], got["p_max"], got["below_alpha"]), (F(1, 42), F(1, 14), 12))

    def test_the_control_group_can_be_paired_instead(self):
        got = sc.paired(LOW, HIGH, "control")
        self.assertEqual((got["side"], got["animals"], got["assignments"], got["p_max"]), ("control", 3, 84, F(1, 42)))

    def test_a_group_with_an_odd_number_of_retinas_is_not_paired(self):
        self.assertIsNone(sc.paired(group("r", [1, 2, 3, 4, 5]), HIGH, "case"))


PLAN = sc.plan()
CASE, CONTROL = "rd1_P21", "BALBc_P21"
MAIN, SIDE = "rd1_P21_vs_BALBc_P21", "RhoKO_P90_vs_C57BL6J_P35"
FALL = {CASE: dict(outcome=255)}  # the outcome genes at level 8 in rd1 and 10 in wild type
OWNERS = dict(cone_phototransduction=["Gnat2", "Cnga3", "Pde6c", "Opn1mw", "Opn1sw", "Guca1b"],
              cone_identity=["Arr3", "Rxrg"], rod=["Rho", "Gnat1", "Pde6b", "Nrl"])


class Study:
    """Made-up count files for the samples of the plan, in a folder of their own, and the plan with their pins.

    `groups` gives the counts of a whole group and `single` those of one sample. A sample may also be
    given a `total` or its `raw` bytes.
    """

    def __init__(self, groups=None, single=None):
        self.temporary = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary.name)
        self.spec = copy.deepcopy(PLAN)
        for sample in self.spec["samples"]:
            settings = dict((groups or {}).get(sample["group"], {}), **(single or {}).get(sample["gsm"], {}))
            total = settings.pop("total", 1_000_000)
            self.write(sample, settings.pop("raw", None) or raw(planned(**settings), total))

    def write(self, sample, content, pin=True):
        path = self.folder / sample["series"] / sample["file"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        if pin:
            sample.update(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())

    def members(self, group):
        return [sample["gsm"] for sample in self.spec["samples"] if sample["group"] == group]

    def result(self):
        return sc.stored(sc.analyse(self.spec, sc.read(self.folder, self.spec)))

    def close(self):
        self.temporary.cleanup()


def study(test, groups=None, single=None):
    made = Study(groups, single)
    test.addCleanup(made.close)
    return made


class Plan(unittest.TestCase):
    def group(self, name):
        return [sample for sample in PLAN["samples"] if sample["group"] == name]

    def test_the_verdict_contrast_is_six_rd1_against_six_balbc_control_retinas(self):
        judged = [one for one in PLAN["contrasts"] if one["kind"] == "verdict"]
        self.assertEqual([(one["name"], one["case"], one["control"]) for one in judged], [(MAIN, CASE, CONTROL)])
        self.assertEqual([s["title"] for s in self.group(CASE)], [f"P21 rd1 control cones {n}" for n in range(1, 7)])
        self.assertEqual([s["title"] for s in self.group(CONTROL)],
                         [f"P21 BALB/c control cones {n}" for n in range(1, 7)])
        self.assertEqual({s["series"] for s in self.group(CASE)}, {"GSE161622"})
        self.assertEqual({s["series"] for s in self.group(CONTROL)}, {"GSE168503"})
        for sample in self.group(CASE):
            self.assertIn("strain/genotype: rd1 (FVB)", sample["characteristics"])

    def test_every_sample_is_a_control_and_no_txnip_sample_is_planned(self):
        self.assertEqual(len(PLAN["samples"]), 19)
        for sample in PLAN["samples"]:
            self.assertIn("control cones", sample["title"])
            self.assertIn("treatment: Control", sample["characteristics"])
        left = PLAN["excluded_by_design"]["samples"]
        self.assertEqual(len(left), 16)
        self.assertTrue(all("Txnip" in one["title"] for one in left))
        self.assertFalse({one["gsm"] for one in left} & {sample["gsm"] for sample in PLAN["samples"]})

    def test_every_file_is_pinned_by_size_and_sha256(self):
        for sample in PLAN["samples"]:
            self.assertTrue(sample["file"].startswith(sample["gsm"] + "_featureCounts_"), sample["file"])
            self.assertGreater(sample["bytes"], 1_000_000)
            self.assertRegex(sample["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(len({sample["sha256"] for sample in PLAN["samples"]}), 19)

    def test_the_gene_lists_are_the_owner_s_with_one_ensembl_identifier_each(self):
        sets = PLAN["genes"]["sets"]
        self.assertEqual({name: list(members) for name, members in sets.items()}, OWNERS)
        identifiers = [identifier for members in sets.values() for identifier in members.values()]
        self.assertEqual(len(set(identifiers)), 12)
        for identifier in identifiers:
            self.assertRegex(identifier, r"^ENSMUSG\d{11}$")
        self.assertEqual(sets, SETS)

    def test_the_rule_the_tokens_and_the_label_are_the_ones_of_the_code(self):
        self.assertEqual((PLAN["id"], PLAN["label"], PLAN["grade"]), (sc.ID, sc.LABEL, "F2"))
        self.assertEqual(sc.LABEL, "strain-confounded F2")
        self.assertEqual(tuple(PLAN["verdict"]["tokens"]), sc.VERDICTS)
        self.assertEqual(F(PLAN["test"]["alpha"]), sc.ALPHA)
        self.assertEqual(PLAN["qc"]["rules"], RULES)
        self.assertEqual(sorted(PLAN["qc"]["tokens"]),
                         ["CONE_IDENTITY_NOT_DETECTED", "LIBRARY_BELOW_MINIMUM", "ROD_ABOVE_CONE_IDENTITY"])
        self.assertIn("A non-significant result is not evidence of no difference.",
                      PLAN["verdict"]["not_evidence_of_absence"])

    def test_the_five_limits_named_by_the_owner_are_written(self):
        limits = {one["id"]: one["text"] for one in PLAN["limits"]}
        for key, words in dict(strain=("FVB", "BALB/c"), model=("rd10", "P23H"), stage=("under way", "P21"),
                               batch=("batch between series",), purity=("FACS purity",)).items():
            for word in words:
                self.assertIn(word, limits[key])

    def test_the_arithmetic_of_the_designs_is_right(self):
        for name, design in PLAN["test"]["designs"].items():
            first, second = (int(part) for part in name.split(" against "))
            self.assertEqual(design["assignments"], math.comb(first + second, first), name)
            self.assertEqual(F(design["smallest_p"]), perm.minimum_two_sided(design["assignments"]), name)
        for one in PLAN["contrasts"]:
            self.assertEqual(F(one["smallest_p"]), perm.minimum_two_sided(one["assignments"]))

    def test_the_descriptive_contrast_cannot_reach_alpha(self):
        one = next(one for one in PLAN["contrasts"] if one["kind"] == "descriptive")
        self.assertEqual((len(self.group(one["case"])), len(self.group(one["control"]))), (4, 3))
        self.assertGreater(F(one["smallest_p"]), sc.ALPHA)

    def test_what_is_held_for_the_owner_is_not_a_source(self):
        held = PLAN["held_for_the_owner"]["accessions"]
        self.assertEqual(held, ["GSE281959", "PRJNA1565336"])
        source = json.dumps([PLAN["source"]["series"], PLAN["samples"], PLAN["excluded_by_design"]])
        for accession in held:
            self.assertNotIn(accession, source)


class Read(unittest.TestCase):
    def test_every_file_is_checked_against_its_pin_before_any_file_is_parsed(self):
        made = study(self)
        first, later = made.spec["samples"][0], made.spec["samples"][5]
        made.write(first, b"not a gzip file, but pinned as it is")
        made.write(later, raw(planned(outcome=7)), pin=False)
        with self.assertRaisesRegex(ValueError, re.escape(later["file"])):
            sc.read(made.folder, made.spec)

    def test_a_file_of_the_pinned_size_with_other_bytes_is_refused(self):
        made = study(self)
        sample = made.spec["samples"][3]
        content = bytearray((made.folder / sample["series"] / sample["file"]).read_bytes())
        content[-1] ^= 1
        made.write(sample, bytes(content), pin=False)
        self.assertEqual(len(content), sample["bytes"])
        with self.assertRaisesRegex(ValueError, "not the pinned file"):
            sc.read(made.folder, made.spec)

    def test_the_tables_are_keyed_by_sample(self):
        made = study(self)
        tables = sc.read(made.folder, made.spec)
        self.assertEqual(sorted(tables), sorted(sample["gsm"] for sample in made.spec["samples"]))
        self.assertEqual(tables["GSM4911295"]["total"], 1_000_000)


class Analyse(unittest.TestCase):
    def test_lower_on_both_scales_is_lower(self):
        got = study(self, FALL).result()
        self.assertEqual((got["id"], got["label"], got["contrast"]), ("C5-SORTED/1", "strain-confounded F2", MAIN))
        self.assertEqual((got["verdict"], got["reasons"]), ("LOWER", []))
        self.assertEqual(got["by_scale"], dict(primary=dict(verdict="LOWER", reasons=[]),
                                               co_primary=dict(verdict="LOWER", reasons=[])))
        primary = got["contrasts"][MAIN]["scales"]["primary"]
        self.assertEqual((primary["difference"], primary["assignments"]), (-2.0, 924))
        self.assertEqual(primary["p"], dict(exact="1/462", value=0.002165))

    def test_not_lower_when_the_outcome_genes_are_higher_in_rd1(self):
        got = study(self, {CONTROL: dict(outcome=255)}).result()
        self.assertEqual((got["verdict"], got["by_scale"]["co_primary"]["verdict"]), ("NOT_LOWER", "NOT_LOWER"))

    def test_a_fall_shared_with_the_identity_genes_is_not_called_lower(self):
        got = study(self, {CASE: dict(outcome=255, identity=63)}).result()  # levels 8 and 6 against 10 and 8
        scales = got["contrasts"][MAIN]["scales"]
        self.assertEqual((scales["primary"]["difference"], scales["co_primary"]["difference"]), (-2.0, 0.0))
        self.assertEqual((got["verdict"], got["reasons"]), ("INDETERMINATE", ["OTHER_SCALE_NOT_LOWER"]))
        self.assertEqual(got["by_scale"]["co_primary"], dict(verdict="NOT_LOWER", reasons=[]))

    def test_an_excluded_retina_is_reported_and_left_out_of_the_test(self):
        made = study(self, FALL, {"GSM5144838": dict(rod=1023)})
        one = made.result()["contrasts"][MAIN]
        flagged = {retina["gsm"]: retina["excluded"] for retina in one["retinas"] if retina["excluded"]}
        self.assertEqual(flagged, {"GSM5144838": ["ROD_ABOVE_CONE_IDENTITY"]})
        self.assertEqual(len(one["retinas"]), 12)
        self.assertNotIn("GSM5144838", one["kept"]["control"])
        self.assertEqual((one["scales"]["primary"]["n"], one["scales"]["primary"]["assignments"]),
                         (dict(case=6, control=5), 462))
        self.assertEqual(one["sensitivity"]["all_retinas"]["primary"]["assignments"], 924)

    def test_exclusions_that_leave_two_retinas_make_the_contrast_infeasible(self):
        made = study(self, FALL)
        small = {gsm: dict(outcome=1023, total=400_000) for gsm in made.members(CONTROL)[:4]}
        got = study(self, FALL, small).result()
        self.assertEqual(got["contrasts"][MAIN]["scales"]["primary"]["n"], dict(case=6, control=2))
        self.assertEqual((got["verdict"], got["reasons"]), ("INDETERMINATE", ["INFEASIBLE"]))

    def test_nothing_is_estimated_with_one_retina_in_a_group(self):
        made = study(self, FALL)
        small = {gsm: dict(total=400_000) for gsm in made.members(CONTROL)[:5]}
        got = study(self, FALL, small).result()
        one = got["contrasts"][MAIN]
        self.assertEqual((one["estimated"], one["scales"]), (False, None))
        self.assertEqual(got["by_scale"]["co_primary"], dict(verdict="INDETERMINATE", reasons=["INFEASIBLE"]))

    def test_the_descriptive_contrast_gets_numbers_and_no_verdict(self):
        one = study(self, {"RhoKO_P90": dict(outcome=255)}).result()["contrasts"][SIDE]
        primary = one["scales"]["primary"]
        self.assertEqual((one["kind"], primary["n"], primary["assignments"]), ("descriptive", dict(case=4, control=3), 35))
        self.assertEqual((primary["difference"], primary["p"]["exact"], primary["smallest_p"]["exact"]),
                         (-2.0, "2/35", "2/35"))
        self.assertEqual((primary["verdict"], primary["reasons"], primary["feasible"]), (None, [], False))
        self.assertEqual(primary["interval"]["finite"], False)

    def test_each_retina_carries_its_counts_levels_scores_and_labels(self):
        one = study(self, FALL, {"GSM4911295": dict(Opn1sw=63)}).result()["contrasts"][MAIN]
        first = one["retinas"][0]
        self.assertEqual((first["gsm"], first["group"], first["side"], first["label"], first["well"]),
                         ("GSM4911295", CASE, "case", "A2-1", "F04"))
        self.assertEqual((first["assigned_counts"], first["genes_detected"]), (1_000_000, 13))
        self.assertEqual(first["genes"]["Opn1sw"], dict(set="cone_phototransduction", count=63, cpm=63.0, level=6.0))
        self.assertEqual((first["identity"], first["rod"], first["rod_minus_identity"]), (8.0, 4.0, -4.0))
        self.assertEqual(first["primary"], round((5 * 8.0 + 6.0) / 6, 6))

    def test_leaving_out_the_one_gene_that_fell_removes_the_difference(self):
        one = study(self, {CASE: dict(Guca1b=255)}).result()["contrasts"][MAIN]
        self.assertEqual(one["scales"]["primary"]["difference"], round(-2.0 / 6, 6))
        rows = {row["left_out"]: row for row in one["sensitivity"]["leave_one_gene_out"]}
        self.assertEqual(list(rows), OWNERS["cone_phototransduction"])
        self.assertEqual((rows["Guca1b"]["primary"]["difference"], rows["Guca1b"]["co_primary"]["difference"]), (0.0, 0.0))
        self.assertEqual(rows["Gnat2"]["primary"]["difference"], -0.4)

    def test_each_of_the_twelve_genes_is_compared(self):
        one = study(self, FALL).result()["contrasts"][MAIN]
        rows = {row["gene"]: row for row in one["sensitivity"]["per_gene"]}
        self.assertEqual(list(rows), [gene for members in OWNERS.values() for gene in members])
        self.assertEqual((rows["Gnat2"]["difference"], rows["Gnat2"]["p"]["exact"]), (-2.0, "1/462"))
        self.assertEqual((rows["Arr3"]["difference"], rows["Arr3"]["p"]["exact"], rows["Rho"]["set"]), (0.0, "1", "rod"))

    def test_the_quality_scores_are_compared_between_the_groups(self):
        one = study(self, {CONTROL: dict(rod=63)}).result()["contrasts"][MAIN]
        self.assertEqual(one["quality"]["rod"]["difference"], -2.0)  # 4 in rd1 against 6 in wild type
        self.assertEqual((one["quality"]["identity"]["difference"], one["quality"]["rod_minus_identity"]["difference"]),
                         (0.0, -2.0))

    def test_the_pairing_reading_covers_both_groups_and_both_scales(self):
        pairing = study(self, FALL).result()["contrasts"][MAIN]["sensitivity"]["pairing"]
        for side in ("case", "control"):
            for scale in ("primary", "co_primary"):
                got = pairing[side][scale]
                self.assertEqual((got["pairings"], got["animals"], got["assignments"]), (15, 3, 84))
                self.assertEqual((got["p_min"]["exact"], got["p_max"]["exact"], got["below_alpha"]), ("1/42", "1/42", 15))
        self.assertIsNone(study(self).result()["contrasts"][SIDE]["sensitivity"]["pairing"]["control"]["primary"])


class Run(unittest.TestCase):
    def paths(self, made):
        return made.folder / "result.json", made.folder / "page.md", made.folder / "notes.json"

    def test_a_run_writes_the_result_with_the_hashes_it_stands_on_and_the_page(self):
        made = study(self, FALL)
        result, page, notes = self.paths(made)
        got = sc.run(made.folder, made.spec, "f" * 64, result, page, notes)
        self.assertEqual(json.loads(result.read_text(encoding="utf-8")), got)
        self.assertEqual(got["plan_sha256"], "f" * 64)
        self.assertEqual(got["files"], {sample["gsm"]: sample["sha256"] for sample in made.spec["samples"]})
        self.assertEqual(page.read_text(encoding="utf-8"), sc.markdown(made.spec, got))

    def test_a_second_run_gives_the_same_bytes(self):
        made = study(self, FALL)
        result, page, notes = self.paths(made)
        sc.run(made.folder, made.spec, "f" * 64, result, page, notes)
        first = result.read_bytes(), page.read_bytes()
        sc.run(made.folder, made.spec, "f" * 64, result, page, notes)
        self.assertEqual((result.read_bytes(), page.read_bytes()), first)

    def test_a_run_that_does_not_reproduce_a_stored_result_changes_nothing(self):
        made, other = study(self, FALL), study(self)
        result, page, notes = self.paths(made)
        sc.run(made.folder, made.spec, "f" * 64, result, page, notes)
        before = result.read_bytes()
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            sc.run(other.folder, other.spec, "f" * 64, result, page, notes)
        self.assertEqual(result.read_bytes(), before)

    def test_a_file_that_is_not_the_pinned_one_stops_the_run_before_anything_is_written(self):
        made = study(self, FALL)
        made.write(made.spec["samples"][7], raw(planned(outcome=3)), pin=False)
        result, page, notes = self.paths(made)
        with self.assertRaises(ValueError):
            sc.run(made.folder, made.spec, "f" * 64, result, page, notes)
        self.assertFalse(result.exists() or page.exists())


NOTES = dict(
    id="C5-SORTED/1", written="2027-01-01", deviations=[],
    after_the_run=[dict(about="Depth", text="A note written after the run.")],
    novelty=dict(
        labels=[dict(claim="Sorted cones of an RP model compared with wild type.", label="reported before"),
                dict(claim="This contrast of these two series.", label="unknown")],
        why="Two searches cannot show that nothing was published.",
        searches=[dict(source="PubMed", query="sorted cones retinitis pigmentosa transcriptome", date="2027-01-01",
                       status="run", matched=12, returned=12),
                  dict(source="GEO", query="sorted cones", date="2027-01-01", status="blocked",
                       note="The search host is refused by the proxy.")],
        records_read="Titles and abstracts of 12 records.",
        closest=[dict(pmid="00000000", doi="10.0000/example", citation="A made-up record.", says="It says so.")]),
    not_checked=["The full texts."])


class Page(unittest.TestCase):
    def page(self, groups=FALL, single=None, notes=None):
        made = study(self, groups, single)
        return sc.markdown(made.spec, made.result(), notes)

    def test_the_page_opens_with_the_label_and_the_verdict_of_each_scale(self):
        text = self.page()
        self.assertIn("Label: **strain-confounded F2**, whatever the verdict.", text)
        self.assertIn("Verdict of the study, by the rule fixed before any count was read: **LOWER**.", text)
        self.assertIn("The same rule on the co-primary scale gives: **LOWER**.", text)
        self.assertIn("A non-significant result is not evidence of no difference.", text)
        self.assertLess(text.index("strain-confounded F2"), text.index("## Verdict"))

    def test_failed_conditions_are_named_beside_the_verdict(self):
        text = self.page({CASE: dict(outcome=255, identity=63)})
        self.assertIn("**INDETERMINATE** (OTHER_SCALE_NOT_LOWER).", text)
        self.assertIn("The same rule on the co-primary scale gives: **NOT_LOWER**.", text)

    def test_every_limit_of_the_plan_is_printed(self):
        text = self.page()
        for limit in PLAN["limits"]:
            self.assertIn(limit["text"], text)

    def test_each_retina_has_a_row_with_its_scores(self):
        text = self.page()
        for sample in PLAN["samples"]:
            self.assertIn(f"| {sample['gsm']} |", text)
        self.assertIn("| GSM4911295 | rd1_P21 | A2-1, F04 | 1000000 | 13 | 8.000 | 8.000 | +0.000 | 4.000 | -4.000 | no |", text)

    def test_the_numbers_of_the_test_are_printed_for_both_scales(self):
        text = self.page()
        self.assertIn("| Primary | 8.000 | 10.000 | -2.000 | 1/462 (0.0022) | 924 |", text)
        self.assertIn("| Co-primary | +0.000 | +2.000 | -2.000 | 1/462 (0.0022) | 924 |", text)

    def test_an_excluded_retina_is_named_with_its_rule(self):
        text = self.page(single={"GSM5144838": dict(rod=1023)})
        self.assertIn("Excluded by the rules fixed in the plan: GSM5144838 (ROD_ABOVE_CONE_IDENTITY).", text)
        self.assertIn("Retinas kept: 6 of 6 rd1 and 5 of 6 wild type.", text)

    def test_the_descriptive_contrast_is_printed_without_a_verdict(self):
        text = self.page()
        part = text[text.index("## Descriptive contrast"):]
        self.assertIn("No verdict is given.", part)
        self.assertIn("2/35", part)
        self.assertNotIn("**LOWER**", part.split("## ")[1])

    def test_without_notes_the_page_says_that_no_search_is_recorded(self):
        text = self.page()
        self.assertIn("## Novelty", text)
        self.assertIn("No search is recorded yet. No claim of novelty is made.", text)

    def test_notes_are_printed_under_their_own_headings(self):
        text = self.page(notes=NOTES)
        self.assertIn("Deviations from the plan: none.", text)
        self.assertIn("**Depth.** A note written after the run.", text)
        self.assertIn("- Sorted cones of an RP model compared with wild type. Label: **reported before**.", text)
        self.assertIn("| PubMed | `sorted cones retinitis pigmentosa transcriptome` | 2027-01-01 | run | 12 | 12 |", text)
        self.assertIn("| GEO | `sorted cones` | 2027-01-01 | blocked | not available | not available |", text)
        self.assertIn("- A made-up record. PMID 00000000, [doi:10.0000/example](https://doi.org/10.0000/example). It says so.", text)
        self.assertIn("- The full texts.", text)
        self.assertNotIn("No search is recorded yet", text)

    def test_a_deviation_is_printed_with_its_own_identifier(self):
        notes = dict(NOTES, deviations=[dict(id="C5-SORTED/1-D1", text="One thing was done otherwise.")])
        self.assertIn("- `C5-SORTED/1-D1`: One thing was done otherwise.", self.page(notes=notes))

    def test_the_word_novel_is_never_written_as_a_claim(self):
        self.assertIsNone(re.search(r"\bnovel\b", self.page(notes=NOTES), re.I))


class Notes(unittest.TestCase):
    def changed(self, **novelty):
        return dict(NOTES, novelty=dict(NOTES["novelty"], **novelty))

    def test_good_notes_pass(self):
        self.assertIs(sc.checked(NOTES), NOTES)

    def test_a_label_of_novelty_is_reported_before_or_unknown(self):
        with self.assertRaisesRegex(ValueError, "label"):
            sc.checked(self.changed(labels=[dict(claim="This contrast.", label="novel")]))

    def test_the_word_novel_is_refused_anywhere_in_the_notes(self):
        with self.assertRaisesRegex(ValueError, "novel"):
            sc.checked(dict(NOTES, not_checked=["Whether this novel result holds."]))

    def test_a_search_states_its_source_query_date_and_status(self):
        with self.assertRaisesRegex(ValueError, "search"):
            sc.checked(self.changed(searches=[dict(source="PubMed", query="cones", status="run")]))
        with self.assertRaisesRegex(ValueError, "search"):
            sc.checked(self.changed(searches=[]))

    def test_a_search_that_ran_states_its_counts_and_a_blocked_one_says_why(self):
        ran = dict(source="PubMed", query="cones", date="2027-01-01", status="run")
        with self.assertRaisesRegex(ValueError, "count"):
            sc.checked(self.changed(searches=[ran]))
        with self.assertRaisesRegex(ValueError, "blocked"):
            sc.checked(self.changed(searches=[dict(ran, status="blocked")]))

    def test_a_close_record_carries_a_pmid_or_a_doi(self):
        with self.assertRaisesRegex(ValueError, "PMID or a DOI"):
            sc.checked(self.changed(closest=[dict(citation="A record.", says="Something.")]))

    def test_a_deviation_carries_a_new_identifier(self):
        with self.assertRaisesRegex(ValueError, "identifier"):
            sc.checked(dict(NOTES, deviations=[dict(id="C5-SORTED/1", text="Changed.")]))


INVENTORY = sc.PLAN.parent / "sorted.sha256"
FIXED = ("manifests/cycle5/sorted/plan.json", "retina_cycle5/sorted_cones.py", "tests/cycle5/test_sorted_cones.py")


class Custody(unittest.TestCase):
    def test_the_inventory_lists_the_plan_the_code_and_these_tests_with_their_hashes(self):
        listed = dict(reversed(line.split("  ", 1)) for line in INVENTORY.read_text(encoding="utf-8").splitlines())
        for name in FIXED:
            self.assertEqual(listed[name], hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), name)

    def test_a_result_and_its_page_are_stored_together(self):
        self.assertEqual(sc.RESULT.exists(), sc.PAGE.exists())

    def stored_result(self):
        if not sc.RESULT.exists():
            self.skipTest("the plan has not been run yet")
        return json.loads(sc.RESULT.read_text(encoding="utf-8"))

    def test_the_stored_result_stands_on_the_plan_and_the_pinned_files(self):
        result = self.stored_result()
        self.assertEqual(result["plan_sha256"], hashlib.sha256(sc.PLAN.read_bytes()).hexdigest())
        self.assertEqual(result["files"], {sample["gsm"]: sample["sha256"] for sample in PLAN["samples"]})
        listed = INVENTORY.read_text(encoding="utf-8")
        self.assertIn(hashlib.sha256(sc.RESULT.read_bytes()).hexdigest() + "  manifests/cycle5/sorted/result.json", listed)

    def test_the_stored_verdict_follows_from_the_stored_numbers(self):
        result = self.stored_result()
        one = result["contrasts"][MAIN]
        self.assertEqual(sorted(retina["gsm"] for retina in one["retinas"]),
                         sorted(sample["gsm"] for sample in PLAN["samples"] if sample["group"] in (CASE, CONTROL)))
        self.assertIn(result["verdict"], sc.VERDICTS)
        if not one["estimated"]:
            self.assertEqual((result["verdict"], result["reasons"]), ("INDETERMINATE", ["INFEASIBLE"]))
            return
        scales = {name: dict(scale, p=F(scale["p"]["exact"])) for name, scale in one["scales"].items()}
        for own, other in (("primary", "co_primary"), ("co_primary", "primary")):
            self.assertEqual(sc.verdict(scales[own], scales[other]), result["by_scale"][own], own)
            estimates = [item["difference"] for item in scales[own]["leave_one_out"]]
            if min(abs(value) for value in [scales[own]["difference"], *estimates]) > 1e-5:  # stored to six decimals
                self.assertEqual(scales[own]["lower"], scales[own]["difference"] < 0)
                self.assertEqual(scales[own]["leave_one_out_all_lower"], all(value < 0 for value in estimates))
        self.assertEqual((result["verdict"], result["reasons"]),
                         (result["by_scale"]["primary"]["verdict"], result["by_scale"]["primary"]["reasons"]))
        self.assertIsNone(result["contrasts"][SIDE]["scales"]["primary"]["verdict"])

    def test_the_stored_page_is_the_stored_result_as_the_code_prints_it(self):
        result = self.stored_result()
        notes = json.loads(sc.NOTES.read_text(encoding="utf-8")) if sc.NOTES.exists() else None
        self.assertEqual(sc.PAGE.read_text(encoding="utf-8"), sc.markdown(PLAN, result, notes))


if __name__ == "__main__":
    unittest.main()
