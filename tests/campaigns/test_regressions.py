"""Regressões de integridade e concorrência em uma fila local descartável."""

from io import BytesIO
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from retina_campaigns import archive, research, store, worker


class RegressionTest(unittest.TestCase):
    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.lab = store.Store(home.name)
        self.plan = dict(mission="A", limit=4, replicas=4)

    def run_campaign(self, **changes):
        uid = self.lab.create(self.plan | changes)
        worker.loop(self.lab, once=True)
        result = self.lab.get(uid)
        self.assertEqual(result["state"], "done", result["reason"])
        return result

    def approve(self, uid, proposal):
        self.lab.review(uid, proposal, "technical", "Revisor A", "Teste local de revisão")
        self.lab.review(uid, proposal, "approved", "Revisor B", "Teste local de decisão")

    def test_review_and_adoption_are_version_bound(self):
        first = self.run_campaign()
        model = first["report"]["proposals"][0]
        uid = first["id"]
        with patch.object(store, "VERSION", "outra edição"):
            with self.assertRaises(ValueError):
                self.lab.review(uid, model["proposal"], "technical", "Revisor A", "Outra edição")
        self.assertEqual(self.lab.get(uid)["reviews"], [])
        self.approve(uid, model["proposal"])

        # D inclui A, mas usa uma identidade própria por reunir fontes de três linhas.
        for mission in ("A", "D"):
            with self.subTest(mission=mission):
                plan = self.plan | dict(mission=mission)
                compatible = self.lab.create(plan)
                self.assertEqual(self.lab.get(compatible)["approved"], [model])
                with patch.object(store, "VERSION", "outra edição"):
                    newer = self.lab.create(plan)
                self.assertEqual(self.lab.get(newer)["approved"], [])
                self.assertEqual(self.lab.get(compatible)["approved"], [model])

    def test_comparison_requires_distinct_ids(self):
        first = self.run_campaign(limit=1)
        fixed = self.run_campaign(limit=1, policy="fixed")
        self.assertEqual(len(research.compare([first, fixed])), 2)
        duplicate = self.lab.get(first["id"])
        with self.assertRaises(ValueError):
            research.compare([first, duplicate])
        with self.assertRaises(ValueError):
            research.compare([first, fixed, duplicate])

    def test_comparison_requires_same_approved_models(self):
        first = self.run_campaign()
        self.approve(first["id"], first["report"]["proposals"][0]["proposal"])
        fixed = self.run_campaign(policy="fixed")
        self.assertNotEqual(first["approved"], fixed["approved"])
        with self.assertRaises(ValueError):
            research.compare([first, fixed])
        adaptive = self.run_campaign()
        self.assertEqual(len(research.compare([fixed, adaptive])), 2)

    def test_pause_before_report_commit(self):
        uid = self.lab.create(self.plan | dict(limit=1))
        self.assertTrue(worker.step(self.lab))
        before = self.lab.get(uid)

        def pause_at_publication(*args):
            payload = research.finish(*args)
            self.lab.command(uid, "pause")
            return payload

        with (
            patch.object(worker, "finish", side_effect=pause_at_publication),
            patch.object(worker, "clock", side_effect=[1.0, 1.25]),
        ):
            self.assertTrue(worker.step(self.lab))
        paused = self.lab.get(uid)
        self.assertEqual(paused["state"], "paused")
        self.assertIsNone(paused["report"])
        self.assertIsNone(paused["checksum"])
        self.assertAlmostEqual(paused["cpu"] - before["cpu"], 0.25)
        self.assertEqual(paused["bytes"], before["bytes"])
        self.assertFalse(worker.step(self.lab))
        self.lab.command(uid, "resume")
        self.assertTrue(worker.step(self.lab))
        resumed = self.lab.get(uid)
        self.assertEqual(resumed["state"], "done")
        self.assertEqual(resumed["trials"], before["trials"])
        self.assertEqual(sum(e["action"] == "done" for e in resumed["events"]), 1)

    def test_archive_requires_explicit_defaults(self):
        first = self.run_campaign(limit=1)
        package = archive.package(self.lab, first["id"])
        self.assertEqual(archive.verify(BytesIO(package))["checksum"], first["checksum"])
        with ZipFile(BytesIO(package)) as z:
            files = {name: z.read(name) for name in z.namelist()}
        doc = json.loads(files["campaign.json"])
        self.assertEqual(doc["plan"].pop("seed"), 42)
        files["campaign.json"] = json.dumps(doc)
        altered = BytesIO()
        with ZipFile(altered, "w") as z:
            for name, data in files.items():
                z.writestr(name, data)
        with self.assertRaises(ValueError):
            archive.verify(altered)
