"""A correction creates a new record and preserves the refuted test."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from retina_discovery.catalog import dossier
from retina_discovery.history import append, read_history
from retina_matrix.validation import digest, encode


class Notebook(TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(TemporaryDirectory()))
        self.events = dossier()["history"]

    def test_recorded_result_and_revision(self):
        self.assertEqual(dossier()["studies"]["D01"]["status"], "REFUTED")
        self.assertEqual(dossier()["studies"]["D02"]["status"], "PROPOSED")
        for event in self.events:
            append(self.path, event)
        self.assertEqual(read_history(self.path), self.events)
        with self.assertRaisesRegex(ValueError, "transition"):
            append(self.path, self.events[2] | dict(status="SUPPORTED_IN_COMPARISON"))
        for old in ("GSE169527", "GSE334684"):
            record = self.events[1] | dict(id="D02", revision="D01", targets=[old])
            with self.assertRaisesRegex(ValueError, "already exposed"):
                append(self.path, record)
        append(self.path, record | dict(targets=["GSE999999"]))
        self.assertEqual(read_history(self.path)[:4], self.events)

    def test_concurrent_studies_cannot_train_on_open_targets(self):
        proposal, freeze, close = self.events[:3]
        append(self.path, proposal)
        append(self.path, freeze)
        append(self.path, proposal | dict(id="D02"))
        second = freeze | dict(id="D02", inputs=freeze["targets"], targets=["GSE999999"])
        with self.assertRaisesRegex(ValueError, "reserved"):
            append(self.path, second)
        append(self.path, close)
        append(self.path, second)
        self.assertEqual(read_history(self.path)[-1]["inputs"], freeze["targets"])

    def test_series_ids_are_canonical_in_both_partitions(self):
        append(self.path, self.events[0])
        for field in ("inputs", "targets"):
            for alias in ("gse334684", "GSE0334684", "GSE334684.1", "GSE３３４６８４"):
                with self.subTest(field=field, alias=alias), self.assertRaisesRegex(
                        ValueError, "canonical GEO"):
                    append(self.path, self.events[1] | {field: [alias]})

    def test_pinned_head_detects_changed_or_removed_last_event(self):
        head = digest(self.events[-1])
        with self.assertRaisesRegex(ValueError, "head"):
            read_history(self.path, expected_head=head)
        for event in self.events:
            append(self.path, event)
        self.assertEqual(read_history(self.path, expected_head=head), self.events)
        last = self.path / "000004.json"
        last.unlink()
        with self.assertRaisesRegex(ValueError, "head"):
            read_history(self.path, expected_head=head)
        last.write_bytes(encode(self.events[-1] | dict(revision=None)))
        with self.assertRaisesRegex(ValueError, "head"):
            read_history(self.path, expected_head=head)

    def test_tampering_and_missing_events(self):
        for event in self.events:
            append(self.path, event)
        file = self.path / "000002.json"
        file.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            read_history(self.path)
        file.write_bytes(encode(self.events[1] | dict(note="different")))
        with self.assertRaisesRegex(ValueError, "chain"):
            read_history(self.path)
