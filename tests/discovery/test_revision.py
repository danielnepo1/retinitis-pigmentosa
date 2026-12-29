import unittest
from unittest.mock import patch

from retina_discovery import revision


class Revision(unittest.TestCase):
    def test_protected_files_cannot_be_replaced(self):
        current = revision.parse_updates((revision.DATA / "release.sha256").read_text().splitlines())
        lines = [digest + "  " + name for name, digest in current.items()]
        for path in ("manifests/matrix/release.json", "migration/edition.sha256",
                     "manifests/discovery/../matrix/rho.json", "data/publications.csv",
                     "/docs/discovery/RESULT.md", "retina_lab/core/identity.py", "README.md"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                revision.parse_updates(lines + ["0"*64 + "  " + path])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            revision.parse_updates([])
        with self.assertRaisesRegex(ValueError, "historical inventory"):
            with patch.dict(revision.BASE, {"migration/edition.sha256": "0"*64}):
                revision.updates()

    def test_cycle_two_cannot_override_a_frozen_artifact(self):
        first = revision.parse_updates((revision.DATA / "release.sha256").read_text().splitlines())
        lines = (revision.DATA / "cycle2.sha256").read_text().splitlines()
        latest = revision.extend(first, lines)
        self.assertEqual(latest, revision.cycle_two())
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            revision.extend(first, lines[:-1])
        for name in ("manifests/discovery/result.json", "manifests/discovery/history/000004.json",
                     "retina_discovery/transfer.py", "docs/discovery/PROTOCOL.md",
                     "manifests/discovery/release.sha256", "data/foreign.tsv", "README.md"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Invalid cycle two"):
                revision.extend(first, lines + ["0"*64 + "  " + name])
        self.assertEqual(latest["manifests/discovery/result.json"], first["manifests/discovery/result.json"])

    def test_historical_verifier_tampering_fails_before_execution(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from retina_discovery.lab_release import historical_copy

        with TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "Changed historical Lab"):
                historical_copy(root, {"retina_lab/verify.py": "0"*64})
            self.assertFalse((root / "retina_lab/verify.py").exists())

    def test_active_trajectory_drift_fails_even_when_history_passes(self):
        from retina_discovery import lab_release

        with patch.object(lab_release, "trajectories", return_value={"A": "changed"}):
            with self.assertRaisesRegex(ValueError, "trajectories or reanalysis"):
                lab_release.verify()

    def test_guides_cannot_change_research_records(self):
        current = revision.edition_one()
        lines = [current[path] + "  " + path for path in sorted(revision.CONSULTATION)]
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            revision.consultation(lines[1:])
        for target in ("data/evidence.csv", "retina_matrix/web/discovery.js",
                       "retina_discovery/catalog.py", "manifests/discovery/cycle2.sha256",
                       "retina_matrix/web/../release.py", "retina_matrix/web/learn.js"):
            with self.subTest(name=target), self.assertRaisesRegex(ValueError, "Invalid"):
                revision.consultation(lines + ["0"*64 + "  " + target])
        for path, value in revision.cycle_two().items():
            if path not in revision.CONSULTATION:
                self.assertEqual(current[path], value)
