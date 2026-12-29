"""G6 metadata, custodial ordering, animal-level replication and abstention."""

from copy import deepcopy
import json
import math
import unittest
from unittest.mock import Mock

from retina_discovery import c4_g6_external as g6
from retina_discovery.c4_prereg_bench import checksum, cohort, encode


def execute(meta, rows):
    raw = encode(rows)
    register = encode([dict(meta, counts_sha256=checksum(raw))])
    return g6.run(register, checksum(register), lambda _: raw)


class Eligibility(unittest.TestCase):
    def test_all_cycle_three_sources_and_aliases_are_ineligible(self):
        candidates = g6.HISTORY["candidates"]
        self.assertEqual(len(candidates), 16)
        self.assertEqual(sum(g6.eligibility(c)["eligible"] for c in candidates), 0)
        meta, _ = cohort()
        # Supply otherwise eligible metadata so absence of later fields cannot explain rejection.
        for old in candidates:
            for change in ({"id": old["id"]}, {"project": old["project"]},
                           {"aliases": [old["id"]]}, {"aliases": [old["project"]]}):
                self.assertEqual(g6.eligibility(meta | change)["reason"], "CYCLE3_OR_EXPOSED")
        for old in ["GSE169527", "GSE334684", "GSE238218", "GSE132229"]:
            self.assertFalse(g6.eligibility(dict(meta, aliases=[old]))["eligible"])
        load = Mock()
        register = encode(candidates)
        self.assertEqual(g6.run(register, checksum(register), load)["reason"], "NO_ELIGIBLE_COHORT")
        load.assert_not_called()

    def test_stage_custody_and_identifier_constraints(self):
        meta, _ = cohort()
        self.assertEqual(g6.eligibility(meta), {"eligible": True, "pairs": 6})
        for field, value in (("age", "P18"), ("stage", "development"), ("tissue", "regional"),
                             ("genotypes", ["rd1", "WT"]), ("intervention", "treated")):
            self.assertFalse(g6.eligibility(dict(meta, design=meta["design"] | {field: value}))["eligible"])
        for attestation in meta["attestations"]:
            incomplete = [a for a in meta["attestations"] if a != attestation]
            self.assertEqual(g6.eligibility(dict(meta, attestations=incomplete))["reason"], "CUSTODY_OR_BIAS")
        for change in ({"email": "forbidden"}, {"id": "arbitrary"}, {"aliases": ["invalid"]},
                       {"counts_sha256": "0"*63}):
            self.assertFalse(g6.eligibility(meta | change)["eligible"])

    def test_nonindependent_or_biased_design_blocks(self):
        meta, _ = cohort()
        for key, value, code in [
            ("litter", "L0001", "NONINDEPENDENT"), ("animal", "A0001", "NONINDEPENDENT"),
            ("sex", "F", "UNMATCHED"), ("batch", "B0002", "UNMATCHED"),
            ("genotype", "rd10", "PAIRING"), ("litter", "free text", "OPAQUE_KEY"),
            ("contact", "forbidden", "ANIMAL_FIELDS"), ("qc", 50, "QC_RETENTION"),
            ("qc", True, "QC_RETENTION"), ("false_removal_ppm", 100001, "CONTROL_FAILURE"),
            ("blank_residual_ppm", 50001, "CONTROL_FAILURE"), ("bias_millilog2", 101, "BIAS_BOUND")
        ]:
            with self.subTest(field=key):
                change = deepcopy(meta)
                change["animals"][0][key] = value
                self.assertEqual(g6.eligibility(change)["reason"], code)
        meta["animals"].pop()
        self.assertEqual(g6.eligibility(meta)["reason"], "UNMATCHED")

    def test_first_eligible_only_no_replacement_even_on_failure(self):
        bad, _ = cohort("sex")
        first, raw = cohort("null")
        second, secret = cohort("selective")
        second.update(id="F1-03", project="F1-04")
        register = encode([bad, first, second])
        for payload, status in [(raw, "REFUTED_MINIMUM"), (secret, "BLOCKED_INPUT_INCOMPLETE")]:
            load = Mock(return_value=payload)
            result = g6.run(register, checksum(register), load)
            self.assertEqual(result["status"], status)
            load.assert_called_once_with(first["counts_sha256"])
        load = Mock()
        self.assertEqual(g6.run(register, "0"*64, load)["reason"], "CHECKSUM")
        load.assert_not_called()

    def test_duplicate_json_keys_are_not_silently_overwritten(self):
        meta, _ = cohort()
        raw = encode([meta]).replace(b'"id":', b'"id":"GSE183206","id":')
        load = Mock()
        self.assertEqual(g6.run(raw, checksum(raw), load)["status"], "BLOCKED_INPUT_INCOMPLETE")
        load.assert_not_called()


class Contrasts(unittest.TestCase):
    def setUp(self):
        self.meta, raw = cohort()
        self.rows = json.loads(raw)

    def test_equivalent_cells_and_strata_give_identical_animal_scores(self):
        expected = execute(self.meta, self.rows)
        as_cells = []
        for r in self.rows:
            outcomes = {g: v//40 for g, v in r["outcomes"].items()}
            as_cells.extend([dict(r, cells=1, outcomes=outcomes, other_umi=1000)]*40)
        self.assertEqual(execute(dict(self.meta, resolution="cell"), as_cells), expected)
        self.assertEqual(expected["n_per_group"], 6)
        for rule in ("primary", "alternate", "agreement"):
            row = expected["rules"][rule]
            self.assertEqual(row["S"], -1)
            self.assertAlmostEqual(row["D"], 1/3 - math.log2(42400/42000))
            self.assertEqual(row["median_bounds"]["S"], [-1.1, -0.9])
        self.assertEqual(execute(self.meta, self.rows*2)["reason"], "INCOMPLETE_COUNTS")
        self.assertEqual(execute(self.meta, self.rows[:-1])["reason"], "INCOMPLETE_COUNTS")

    def test_secondary_order_can_disagree_without_rescuing_or_vetoing_S(self):
        extra = []
        for r in self.rows:
            if r["identity"] == "rod" and int(r["animal"][1:]) % 2:
                r.update(cells=20, other_umi=20000, outcomes={g: v//2 for g, v in r["outcomes"].items()})
                extra.append(dict(r, detected=["Nrl", "Gngt1"], outcomes=dict.fromkeys(r["outcomes"], 0)))
        result = execute(self.meta, self.rows + extra)
        self.assertFalse(result["ordering_agrees"])
        self.assertEqual(result["status"], "REPLICATED_SELECTIVITY")
        self.assertEqual(result["rules"]["primary"]["ordering"], "rod_lower")
        self.assertEqual(result["rules"]["agreement"]["ordering"], "cone_lower")

    def test_comparator_increase_alone_cannot_pass(self):
        for r in self.rows:
            if r["identity"] == "cone" and int(r["animal"][1:]) % 2:
                r["outcomes"].update(Gnat2=800, Cnga3=1600, Pde6c=1600)
        result = execute(self.meta, self.rows)
        self.assertEqual(result["rules"]["primary"]["S"], -1)
        self.assertEqual(result["status"], "INDETERMINATE_NONIDENTIFIABLE")

    def test_bad_counts_and_leaked_assignments(self):
        for changes, reason in [
            ({"identity": "cone"}, "LABEL_CONFLICT"), ({"identity": "doublet"}, "DOUBLET_EXCESS"),
            ({"detected": ["Nrl", "Gnat1"]}, "CIRCULAR_OR_UNKNOWN_MARKER"),
            ({"other_umi": -1}, "COUNT_RANGE"), ({"cells": True}, "COUNT_KEY"),
            ({"outcomes": {}}, "FEATURES"), ({"outcomes": dict.fromkeys(self.rows[0]["outcomes"], 0)},
                                            "CLASS_COVERAGE"),
            ({"animal": "A9999"}, "COUNT_KEY"), ({"donor": "forbidden"}, "COUNT_FIELDS"),
        ]:
            with self.subTest(changes=changes):
                rows = [self.rows[0] | changes, *self.rows[1:]]
                self.assertEqual(execute(self.meta, rows)["reason"], reason)

    def test_interval_precision_and_composition_abstentions_are_distinct(self):
        self.assertEqual(g6.interval(range(6)), [-0.1, 5.1])
        # Two tails through one success give 22/1024. Through two give 112/1024.
        self.assertEqual(g6.interval(range(10)), [0.9, 8.1])
        for scenario in ["heterogeneous", "composition"]:
            meta, raw = cohort(scenario)
            result = execute(meta, json.loads(raw))
            self.assertEqual(result["status"], "INDETERMINATE_NONIDENTIFIABLE")
            self.assertEqual(result["precision_passed"], scenario == "composition")
            self.assertEqual(result["composition_rival"], scenario == "composition")
