"""C5-ARTIFACT/1 after the run: the result in the repository, the notes and the page.

The plan, the analysis code and its tests were committed before any outcome was read and are not changed here.
"""

import json
import math
import re
import unittest
from fractions import Fraction
from hashlib import sha256

from retina_cycle5 import artifact, artifact_page as page, artifact_screen as screen

try:
    import test_artifact as toy
except ImportError:
    from tests.cycle5 import test_artifact as toy

FALL = dict(cone=(0.4,) * 3, outcome=(0.4,) * 3)
LABELS = ("unknown", "reported before", "not found in the records read")


def toy_plan():
    return toy.Analyze().plan()


def toy_reference():
    return toy.Analyze().reference()


class Overview(unittest.TestCase):
    def test_the_overview_is_counted_from_the_result(self):
        plan = toy_plan()
        plan["datasets"].append(dict(id="D3", held=False, contrasts=[dict(toy.SPEC, age="P30", stage_source="KAR-06")]))
        result = artifact.analyze(plan, toy_reference(), dict(D1=toy.table(**FALL), D3=toy.table()))
        text = page.markdown(plan, result)
        self.assertIn("## Overview", text)
        self.assertIn("- Down and separated before adjustment (1 of 2 contrasts): D1, model vs wild type.", text)
        self.assertIn("- Not down (1): D3, model vs wild type (Δ P +0.000).", text)
        self.assertIn("- The identity-only markers give another verdict than the main reading in: none.", text)
        # Each sample is a share of its own total, so the factor 0.4 meets a total that is smaller in the model.
        self.assertIn(f"Arr3 {math.log2(0.4 * 56520 / 55848):+.3f}, Rxrg", text)

    def test_the_overview_adds_to_the_pre_registered_page_and_removes_nothing(self):
        plan = toy_plan()
        result = artifact.analyze(plan, toy_reference(), dict(D1=toy.table(**FALL)))
        before, after = artifact.markdown(plan, result), page.markdown(plan, result)
        extra = "\n".join(page.overview(result)) + "\n"
        self.assertEqual(after.replace(extra, "", 1), before)
        self.assertLess(after.index("## Overview"), after.index("## What each verdict means"))

    def test_a_value_that_rounds_to_zero_has_no_minus_sign(self):
        self.assertEqual(page.cell(-0.0004), "+0.000")
        self.assertEqual(page.cell(-0.0006), "-0.001")


class Notes(unittest.TestCase):
    def notes(self, **changes):
        return dict(dict(
            deviations=[], after_the_run=[dict(about="D1", text="A note on the scale.")], reading=["One careful sentence."],
            novelty=dict(labels=[dict(claim="The adjustment as such.", label="reported before"),
                                 dict(claim="This form of it.", label="unknown")],
                         why="Three searches cannot show absence.", records="2 unique records read.",
                         searches=[dict(query="cone AND bulk", matched=2, returned=2)],
                         closest=[dict(pmid="1", doi="10.1/x", citation="Author 2020", says="It says so.")]),
            not_checked=["The other inventories."]), **changes)

    def setUp(self):
        self.plan = toy_plan()
        self.result = artifact.analyze(self.plan, toy_reference(), dict(D1=toy.table(**FALL)))

    def test_notes_written_after_the_run_are_shown_apart_from_the_result(self):
        text = page.markdown(self.plan, self.result, self.notes())
        for part in ("## After the run", "Deviations from the plan: none.", "**D1.** A note on the scale.", "- One careful sentence.",
                     "## Novelty", "- **reported before**: The adjustment as such.", "- **unknown**: This form of it.",
                     "Three searches cannot show absence.", "`cone AND bulk`: 2 matched, 2 returned", "2 unique records read.",
                     "Author 2020 (PMID 1, [doi:10.1/x](https://doi.org/10.1/x)): It says so.",
                     "## Not checked", "- The other inventories."):
            self.assertIn(part, text)
        self.assertLess(text.index("## Overview"), text.index("## After the run"))
        self.assertLess(text.index("## Not checked"), text.index("## What each verdict means"))

    def test_a_page_without_notes_has_no_section_for_them(self):
        self.assertNotIn("## After the run", page.markdown(self.plan, self.result))

    def test_a_deviation_is_listed_and_not_called_none(self):
        text = page.markdown(self.plan, self.result, self.notes(deviations=["The loader was repaired."]))
        self.assertIn("Deviations from the plan:\n- The loader was repaired.", text)
        self.assertNotIn("Deviations from the plan: none.", text)


class Result(unittest.TestCase):
    """The run that is in the repository."""

    @classmethod
    def setUpClass(cls):
        cls.plan = artifact.plan()
        cls.result = json.loads(artifact.RESULT.read_text(encoding="utf-8"))
        cls.notes = json.loads(page.NOTES.read_text(encoding="utf-8"))
        cls.done = {d["id"]: d for d in cls.result["datasets"]}

    def test_the_result_names_the_plan_the_reference_and_the_pinned_tables(self):
        self.assertEqual(self.result["plan_sha256"], sha256(artifact.PLAN.read_bytes()).hexdigest())
        self.assertEqual(self.result["reference_sha256"], sha256(artifact.REFERENCE.read_bytes()).hexdigest())
        pins = {d["id"]: d["table"]["sha256"] for d in self.plan["datasets"]}
        self.assertEqual(self.result["tables"], {name: pins[name] for name in self.result["tables"]})
        self.assertEqual((self.result["id"], self.result["grade"]), (artifact.ID, "F2, exploratory"))

    def test_every_dataset_of_the_plan_is_run_or_held_and_no_held_one_is_read_without_a_release(self):
        released = json.loads(artifact.RELEASE.read_text(encoding="utf-8"))["released"] if artifact.RELEASE.exists() else []
        self.assertEqual(list(self.done), [d["id"] for d in self.plan["datasets"]])
        for dataset in self.plan["datasets"]:
            done = self.done[dataset["id"]]
            if dataset["held"] and dataset["id"] not in released:
                self.assertEqual(done["status"], "HELD")
                self.assertNotIn(dataset["id"], self.result["tables"])
                continue
            self.assertEqual(done["status"], "RUN")
            self.assertEqual([c["name"] for c in done["contrasts"]], [c["name"] for c in dataset["contrasts"]])
            for one, fixed in zip(done["contrasts"], dataset["contrasts"]):
                self.assertEqual([a["column"] for a in one["per_animal"]], fixed["control"] + fixed["case"])

    def test_each_verdict_follows_from_the_stored_numbers_by_the_rule(self):
        fraction = float(Fraction(self.plan["rule"]["fraction"]))
        for dataset in self.done.values():
            for one in dataset.get("contrasts", []):
                self.assertIn(one["verdict"], artifact.VERDICTS)
                if one["basis"] == "infeasible":
                    self.assertTrue(one["why"])
                    continue
                again = artifact.verdict(one["delta"]["P"], one["separated"]["P"], one["delta"]["A"], one["separated"]["A"], fraction)
                self.assertEqual((one["verdict"], one["basis"]), again[:2], one["name"])
                self.assertEqual(one["separated"]["A"], Fraction(one["p"]["A"]) <= Fraction(one["threshold"]))

    def test_the_counts_of_the_summary_are_the_counts_of_the_contrasts(self):
        verdicts = [one["verdict"] for dataset in self.done.values() for one in dataset.get("contrasts", [])]
        held = sum(dataset["status"] == "HELD" for dataset in self.done.values())
        self.assertEqual(self.result["summary"], dict({v: verdicts.count(v) for v in artifact.VERDICTS}, held=held))
        self.assertEqual(self.result["by_dataset"], {name: d.get("verdict", d["status"]) for name, d in self.done.items()})

    def test_the_page_is_the_rendering_of_the_result_and_of_the_notes(self):
        self.assertEqual(artifact.PAGE.read_text(encoding="utf-8"), page.markdown(self.plan, self.result, self.notes))

    def test_the_notes_keep_to_three_searches_and_cite_every_closest_record(self):
        found = self.notes["novelty"]
        self.assertLessEqual(len(found["searches"]), 3)
        self.assertTrue(found["labels"])
        for one in found["labels"]:
            self.assertIn(one["label"], LABELS, one)
        for record in found["closest"]:
            self.assertTrue(record["pmid"].isdigit() and record["doi"].startswith("10."), record)
        self.assertEqual(self.notes["deviations"], [])
        self.assertEqual(self.notes["id"], artifact.ID)

    def test_every_signed_number_of_the_notes_is_a_number_of_the_result(self):
        signed = re.compile(r"(?<![\w.])[+-]\d+\.\d{3}(?!\d)")
        shown = set(signed.findall(artifact.markdown(self.plan, self.result)))
        quoted = [number for text in self.notes["reading"] for number in signed.findall(text)]
        self.assertGreaterEqual(len(quoted), 4)
        self.assertEqual([number for number in quoted if number not in shown], [])
        self.assertEqual([number for number in signed.findall("A of -9.999") if number not in shown], ["-9.999"])

    def test_the_inventory_lists_what_was_added_after_the_run(self):
        listed = (screen.DATA / "artifact/artifact.sha256").read_text(encoding="utf-8")
        for path in ("manifests/cycle5/artifact/result.json", "manifests/cycle5/artifact/notes.json", "docs/cycle5/ARTIFACT.md",
                     "retina_cycle5/artifact_page.py", "tests/cycle5/test_artifact_result.py"):
            self.assertIn("  " + path, listed)


if __name__ == "__main__":
    unittest.main()
