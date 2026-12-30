"""Closed inventory, deterministic bytes and status locks."""

from hashlib import sha256
from unittest import TestCase
from unittest.mock import patch

from retina_discovery import catalog, read, revision
from retina_discovery import c4_prereg_bench as bench
from retina_discovery.c4_common import G4, G6, LOCKS, locked


class Receipt(TestCase):
    def test_overlay_preserves_cycle_three_and_only_covers_reviewed_paths(self):
        previous, current = revision.cycle_three_edition(), revision.cycle_four_edition()
        self.assertEqual(current.keys() - previous.keys(), revision.C4_ADD)
        self.assertEqual({name for name in previous if current[name] != previous[name]}, revision.C4_REPLACE)
        active = revision.updates()
        for name in revision.C4_ADD | revision.C4_REPLACE:
            expected = active[name] if name in revision.OBS_REPLACE else current[name]
            self.assertEqual(sha256((revision.ROOT / name).read_bytes()).hexdigest(), expected)
        lines = (revision.DATA / "cycle4.sha256").read_text().splitlines()
        for invalid in (lines[:-1], lines+lines[:1], ["x"+lines[0][1:], *lines[1:]]):
            with self.assertRaises(ValueError):
                revision.cycle_four(previous, invalid)
        for path in ("LICENSE", "manifests/discovery/cycle3/cohorts.json", "manifests/discovery/release.sha256",
                     "manifests/discovery/cycle4/extra.json", "../escape", "retina_discovery/single_cell.py"):
            with self.assertRaisesRegex(ValueError, "Invalid cycle four"):
                revision.cycle_four(previous, lines + ["0"*64+"  "+path])

    def test_input_contracts_pinned_separately(self):
        for key in LOCKS:
            with self.assertRaisesRegex(ValueError, "Changed Cycle 4"):
                locked(f"cycle4/{key}.json", "0"*64)
        self.assertEqual(G4["base"], G6["base"])
        self.assertEqual(G4["gate"], "BLOCKED")
        self.assertEqual(G6["gate"], "BLOCKED")

    def test_status_changes_or_grade_promotions_are_rejected(self):
        actual = catalog.preregistration()
        self.assertEqual(actual["clinical_n"], 0)
        self.assertEqual(actual["CALIBRADO"], 0)
        self.assertEqual(actual["history"], {"screened": 16, "eligible": 0, "class": "BLOCKED"})
        for key in ("ledger", "scenarios"):
            changed = read("cycle4/prereg_bench")
            changed[key][0]["class"] = "F3"
            with patch.object(catalog, "read", return_value=changed), self.assertRaises(ValueError):
                catalog.preregistration()

    def test_byte_replay_and_synthetic_scope(self):
        replay = bench.run()
        self.assertEqual(bench.encode(replay), bench.REPORT.read_bytes())
        scenarios = {(row["gate"], row["scenario"]): row for row in replay["scenarios"]}
        self.assertEqual(len(scenarios), 19)
        for row in scenarios.values():
            self.assertEqual(row["class"], "F1")
            self.assertEqual(row["source"], "F1 synthetic")
            self.assertEqual(row["observed"], row["expected"])
        for gate in ("G4", "G6"):
            self.assertEqual(scenarios[gate, "composition"]["observed"], "INDETERMINATE_NONIDENTIFIABLE")
        self.assertEqual(scenarios["G4", "rod_bleed"]["primary"]["raw"]["S"], 0)
        self.assertLess(scenarios["G4", "comparator_bleed"]["primary"]["raw"]["S"], -0.9)
        self.assertEqual(scenarios["G4", "selective"]["worst"]["false_removal"], 0)
        self.assertEqual(scenarios["G6", "selective"]["S"], -1)
