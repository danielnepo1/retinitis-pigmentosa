"""Agendamento em tempo real e invariância do tempo sintético."""

import tempfile
import unittest
from unittest.mock import patch

from retina_campaigns import worker
from retina_campaigns.store import Store


class SeriesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(folder.name)
        self.plan = {"mission": "C", "seed": 42, "limit": 1}

    def test_cadence_and_recovery(self):
        with patch("retina_campaigns.store.time.time", return_value=1000):
            first = self.store.create(self.plan, cycles=3, hours=2)
            worker.loop(self.store, once=True)

        def history():
            return sorted(self.store.listing(), key=lambda d: d["cycle"])

        self.assertEqual([r["plan"]["seed"] for r in history()], [42, 43, 44])
        self.assertEqual([r["state"] for r in history()], ["done", "scheduled", "scheduled"])
        self.store = Store(self.store.path)
        with patch("retina_campaigns.store.time.time", return_value=8199):
            self.assertFalse(worker.step(self.store))
        with patch("retina_campaigns.store.time.time", return_value=8200):
            worker.loop(self.store, once=True)
        self.assertEqual([r["state"] for r in history()], ["done", "done", "scheduled"])
        self.assertEqual(self.store.cancel_series(first), 1)
        self.assertEqual([r["state"] for r in history()], ["done", "done", "cancelled"])
        self.assertFalse(worker.step(self.store))
        self.assertNotEqual(history()[0]["checksum"], history()[1]["checksum"])

    def test_abort_and_interrupt(self):
        first = self.store.create(self.plan, cycles=4)
        self.store.command(first, "pause")
        self.assertFalse(worker.step(self.store))
        self.store.command(first, "cancel")
        worker.loop(self.store, once=True)
        self.assertEqual(sum(r["state"] == "blocked" for r in self.store.listing()), 3)
        self.assertTrue(all(r["count"] == 0 for r in self.store.listing()))

    def test_boundaries_and_atomicity(self):
        for cycles, hours in [(0, 0), (31, 0), (3, -1), (3, 169), (True, 0), (1, 4)]:
            with self.assertRaises(ValueError):
                self.store.create(self.plan, cycles=cycles, hours=hours)
        with self.assertRaises(ValueError):
            self.store.create(self.plan | {"seed": 2147483647}, cycles=2)
        self.assertFalse(self.store.listing())
