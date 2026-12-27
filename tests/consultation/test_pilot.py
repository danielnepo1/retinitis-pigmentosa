"""Synthetic counts exercise the checker. They are not participant results."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.consultation_pilot import main


class PilotChecker(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(TemporaryDirectory())) / "totals.csv"
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["--template"]), 0)
        self.template = out.getvalue()
        self.complete = self.template.replace(",,,", ",10,8,0")

    def check(self, csv_text, status, message):
        self.path.write_text(csv_text, encoding="utf-8")
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["--check", str(self.path)]), status)
        self.assertIn(message, out.getvalue())
        self.assertIn("cannot establish clinical validity", out.getvalue())

    def test_blank_and_partial_groups_cannot_pass(self):
        self.check(self.template, 1, "INCOMPLETE")
        self.check(self.complete.replace(",10,8,0", ",9,9,0", 1), 1, "INCOMPLETE")

    def test_worksheet_matches_the_three_prompts_and_rubrics(self):
        docs = Path(__file__).resolve().parents[2] / "docs/consultation"
        sheet = (docs / "Facilitator.html").read_text(encoding="utf-8")
        protocol = (docs / "PILOT.md").read_text(encoding="utf-8")
        tasks = [row.split(" | ") for row in protocol.splitlines() if " | “" in row]
        self.assertEqual(len(tasks), 3)
        for _, prompt, rubric in tasks:
            self.assertIn(prompt, sheet)
            self.assertIn(rubric.removesuffix(" |"), sheet)

    def test_no_pooling_across_groups(self):
        self.check(self.complete, 0, "target met in each group")
        high = self.complete.replace(",10,8,0", ",10,10,0")
        self.check(high.replace(",10,10,0", ",10,7,0", 1), 1, "REVIEW")

    def test_one_critical_error_stops_even_with_high_or_incomplete_totals(self):
        self.check(self.complete.replace(",10,8,0", ",10,9,1", 1), 1, "STOP")
        self.check(self.template.replace(",,,", ",1,0,1", 1), 1, "STOP")

    def test_reject_invalid_rows_and_counts_without_echoing_fields(self):
        for bad in (
            self.complete.replace("group", "group,extra"),
            self.complete.replace("families", "untrusted"),
            self.complete.replace("families", "clinicians"),
            self.complete.rsplit("specialists", 1)[0],
            self.complete + "untrusted,10,8,0\n",
            *(self.complete.replace(",10,8,0", value, 1) for value in (
                ",10,8,0,untrusted", ",10,8", ",10,8,", ",10,-1,0", ",10,8.1,0",
                ",10,10,1", ",11,10,0", ",4,5,0", ",10,untrusted,0",
            )),
        ):
            with self.subTest(bad=bad), redirect_stderr(StringIO()) as err:
                self.path.write_text(bad, encoding="utf-8")
                with self.assertRaises(SystemExit) as error:
                    main(["--check", str(self.path)])
                self.assertEqual(error.exception.code, 2)
                self.assertNotIn("untrusted", err.getvalue())
