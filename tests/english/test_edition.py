"""Invariants for presentation, audit and historical replay."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from retina_english import ROOT, PIN, ARCHIVE, source, english, extract
from retina_english.audit import compare, verify


class Edition(unittest.TestCase):
    def test_integrity_and_table_parity(self):
        verify()

    def test_corrupt_archive_rejected_before_unpack(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp) / "corrupt.zip"
            other.write_bytes(b"bad")
            with patch("retina_english.ARCHIVE", other), self.assertRaisesRegex(ValueError, "checksum"):
                extract(Path(tmp) / "out")
            self.assertFalse((Path(tmp) / "out").exists())
        self.assertEqual(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), PIN)

    def test_table_losses_are_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after = (Path(tmp) / name for name in ("before", "after"))
            rows = "id,name,value\nA,low,0.012\nB,high,-0.01\n"
            before.write_text(rows)
            for a, b in (("0.012", "0.12"), ("low", "high"), ("A,", "Z,"), ("B,high,-0.01\n", "")):
                with self.subTest(a=a), self.assertRaises(ValueError):
                    after.write_text(rows.replace(a, b))
                    compare(before, after)

    def test_unambiguous_decisions_and_fields(self):
        self.assertEqual(english("NÃO LIBERADO"), "NOT RELEASED")
        self.assertEqual(english("INDETERMINADO", schema=True), "INDETERMINATE")
        self.assertEqual(english({"id": "Bastonetes", "nome": "Bastonetes"}, schema=True),
                         {"id": "Bastonetes", "name": "Rods"})
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            english({"nome": 1, "name": 2}, schema=True)

    def test_legacy_export_preserves_bytes(self):
        path = ROOT / "manifests/matrix/rho.json"
        self.assertEqual(subprocess.check_output(
            [sys.executable, "-m", "retina_english", "export", str(path), "--schema", "legacy"],
            cwd=ROOT), path.read_bytes())

    def test_frozen_studies_and_reports(self):
        folder = Path("manifests/matrix")
        reports = json.loads((source() / folder / "release.json").read_bytes())["reports"]
        self.assertEqual(len(reports), 7)
        self.assertEqual(reports, json.loads((ROOT / folder / "release.json").read_bytes())["reports"])
        for name in reports:
            file = folder / (name + ".json")
            self.assertEqual((source() / file).read_bytes(), (ROOT / file).read_bytes())
        studies = source() / folder / "studies"
        self.assertEqual(len(list(studies.glob("*/preregistration.json"))), 4)
        for item in studies.rglob("*"):
            if item.is_file():
                self.assertEqual(item.read_bytes(), (ROOT / item.relative_to(source())).read_bytes())

    def test_origins_scope_and_negative_result(self):
        dashboard = json.loads((ROOT / "manifests/origins/dashboard.json").read_bytes())
        rows = dashboard["campaigns"]
        self.assertEqual([row["qid"] for row in rows], ["Q02", "Q05", "Q08", "Q10", "Q11"])
        self.assertIn("INDETERMINATE", rows[0]["result"])
        self.assertIn("negative transfer", rows[0]["result"])
        self.assertIn("S02", rows[0]["missing_evidence"])

    def test_language_of_entry_points(self):
        for name in ("retina_lab/dashboard/index.html", "retina_campaigns/web/index.html",
                     "retina_matrix/web/index.html", "Dashboard.html", "Dashboard-phase5.html"):
            self.assertRegex((ROOT / name).read_text()[:400], r'lang="en(?:-US)?"')

    def test_english_reading_copies(self):
        from scripts.english_reports import render
        render(check=True)
