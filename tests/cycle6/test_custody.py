"""T: the reserve guard works before any access, on every route."""

from pathlib import Path
import json
import tempfile
import unittest

from retina_cycle6 import ROOT, custody


class Custody(unittest.TestCase):
    reg = custody.register()

    def test_register_is_built_from_the_frozen_records(self):
        self.assertEqual(custody.REGISTER.read_text(encoding="utf-8"), json.dumps(custody.build(), indent=1, sort_keys=True) + "\n")
        self.assertEqual(self.reg["ambiguous_tokens"], [])

    def test_reserved_identifiers_and_aliases_are_refused_on_every_route(self):
        for text in ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE281nnn/GSE281959/suppl/GSE281959_rsem_count.txt.gz",
                     "/cache/geo/gse281959_rsem_count.txt.gz", "PRJNA1186154", "esearch.fcgi?term=PRJNA1565336", "GSE355465",
                     "SRP758127", "/tmp/work/prjna707351/cells.h5", "E-MTAB-16122", "PRJNA1192307"):
            with self.assertRaises(custody.Refused, msg=text):
                custody.check(text, reg=self.reg)

    def test_the_held_table_of_the_artifact_plan_has_no_pin(self):
        plan = json.loads((ROOT / "manifests/cycle5/artifact/plan.json").read_text(encoding="utf-8"))
        held = [d for d in plan["datasets"] if d["held"]]
        self.assertEqual([d["id"] for d in held], ["GSE281959"])
        with self.assertRaises(custody.Refused):
            custody.pin_of(held[0]["table"]["url"], self.reg)
        with self.assertRaises(custody.Refused):
            custody.fetch(held[0]["table"]["url"], tempfile.gettempdir(), self.reg, offline=True)

    def test_an_unknown_table_is_not_available(self):
        with self.assertRaises(custody.Refused):
            custody.pin_of("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE999nnn/GSE999999/suppl/new_counts.txt.gz", self.reg)

    def test_exposed_tables_are_the_24_of_cycle_5_and_the_matrix_of_d03(self):
        pins = {e["id"]: len(e["pins"]) for e in self.reg["entries"] if e["cls"] in custody.EXPOSED_CLASSES}
        self.assertEqual(pins, {"GSE3249": 1, "GSE94534": 1, "GSE156533": 1, "GSE200621": 1, "GSE238216": 1,
                                "GSE161622": 10, "GSE168503": 9, "GSE183206": 2})

    def test_inputs_stay_outside_the_repository(self):
        with self.assertRaises(custody.Refused):
            custody.outside(ROOT / "data")
        self.assertEqual(custody.outside(tempfile.gettempdir()), Path(tempfile.gettempdir()).resolve())

    def test_a_cached_copy_must_match_its_pin(self):
        entry = next(e for e in self.reg["entries"] if e["id"] == "GSE94534")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / entry["pins"][0]["name"]
            path.write_bytes(b"not the table")
            with self.assertRaises(ValueError):
                custody.open_pinned(path, entry["pins"][0]["url"], self.reg)
            with self.assertRaises(FileNotFoundError):   # the wrong copy is removed and nothing is fetched offline
                custody.fetch(entry["pins"][0]["url"], folder, self.reg, offline=True)
            self.assertFalse(path.exists())

    def test_no_reserved_identifier_is_exposed(self):
        self.assertFalse(set(self.reg["reserved_tokens"]) & set(self.reg["exposed_tokens"]))
        for token in ("GSE281959", "PRJNA1565336", "PRJNA707351"):
            self.assertIn(token, self.reg["reserved_tokens"])


if __name__ == "__main__":
    unittest.main()
