import unittest
from unittest.mock import patch

from retina_discovery import revision


class Revision(unittest.TestCase):
    def test_protected_files_cannot_be_replaced(self):
        current = revision.updates()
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
