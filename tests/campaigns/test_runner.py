"""Real campaigns in disposable storage, no connections or production records."""

from copy import deepcopy
import fcntl
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from retina_campaigns import archive, design, research, worker
from retina_campaigns.store import Store


class PowerLoss(BaseException):
    """Abort without going through the executioner's normal failure log."""


class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = Store(self.root / "primary")
        self.plan = dict(mission="A", limit=4, replicas=4)

    def finish(self, uid, store=None):
        store = store or self.store
        worker.loop(store, once=True)
        campaign = store.get(uid)
        self.assertEqual(campaign["state"], "done", campaign["reason"])
        return campaign

    def test_crash_after_checkpoint_before_commit(self):
        # Abort after the INSERT of assay and before COMMIT. The drawing was already frozen.
        uid = self.store.create(self.plan)
        write_event = self.store.event

        def interrupt(conn, campaign, action, *args):
            if action == "measured":
                raise PowerLoss
            write_event(conn, campaign, action, *args)

        with patch.object(self.store, "event", side_effect=interrupt), self.assertRaises(PowerLoss):
            worker.step(self.store)

        restarted = Store(self.store.path)
        pending = restarted.get(uid)
        self.assertEqual(pending["state"], "running")
        self.assertIsNotNone(pending["planned"])
        self.assertEqual((pending["count"], pending["cpu"], pending["bytes"]), (0, 0, 0))
        (path,) = (restarted.path / "checkpoints").glob("*.json")
        raw = path.read_bytes()
        self.assertTrue(json.loads(raw)["completed"])
        with patch.object(worker.scheduler, "tick", side_effect=AssertionError("repeated intervention")):
            self.assertTrue(worker.step(restarted))
        self.assertEqual(path.read_bytes(), raw)
        first = restarted.get(uid)
        self.assertEqual(first["trials"][0]["design"], pending["planned"])
        self.assertEqual(first["trials"][0]["run_id"], path.stem)
        self.assertIsNone(first["planned"])
        recovered = self.finish(uid, restarted)
        other = Store(self.root / "clean")
        fresh = self.finish(other.create(self.plan), other)
        for k in ("seal", "checksum", "count", "bytes", "trials", "report"):
            self.assertEqual(recovered[k], fresh[k], k)
        for event in ("design", "measured"):
            self.assertEqual(sum(e["action"] == event for e in recovered["events"]), fresh["count"])
        self.assertEqual(len({t["run_id"] for t in fresh["trials"]}), fresh["count"])

    def test_pause_cancel_and_single_executor(self):
        uid = self.store.create(self.plan)
        with (self.store.path / "worker.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertFalse(worker.step(self.store))
        self.assertEqual(self.store.get(uid)["count"], 0)
        self.assertTrue(worker.step(self.store))
        self.store.command(uid, "pause")
        self.assertFalse(worker.step(self.store))
        self.assertEqual(self.store.get(uid)["state"], "paused")
        self.assertEqual(self.store.get(uid)["count"], 1)
        self.store.command(uid, "resume")
        self.assertTrue(worker.step(self.store))
        self.store.command(uid, "cancel")
        self.assertFalse(worker.step(self.store))
        self.assertEqual(self.store.get(uid)["state"], "cancelled")
        self.assertEqual(self.store.get(uid)["count"], 2)
        with self.assertRaises(ValueError):
            self.store.command(uid, "resume")
        with self.assertRaises(ValueError):
            archive.package(self.store, uid)

    def test_budget_and_free_space(self):
        def exhausted(uid):
            self.assertTrue(worker.step(self.store))
            row = self.store.get(uid)
            self.assertEqual(row["state"], "exhausted")
            self.assertEqual(row["count"], 0)
            self.assertIsNone(row["report"])

        # Estimated booking for 32 replicas exceeds 1 MiB.
        with patch.object(worker.scheduler, "run", side_effect=AssertionError("reserve ignored")):
            exhausted(self.store.create(self.plan | dict(disk_mb=1, replicas=32)))
            with patch.object(worker.shutil, "disk_usage") as usage:
                usage.return_value.free = 0
                exhausted(self.store.create(self.plan))
        with patch.object(worker, "clock", side_effect=[0.0, 1.1]):
            exhausted(self.store.create(self.plan | dict(cpu=1)))
        for change in (dict(cpu=0), dict(disk_mb=0), dict(memory_mb=64), dict(limit=101)):
            with self.assertRaises(ValueError):
                self.store.create(self.plan | change)

    def test_freeze_corruption_and_recovery(self):
        uid = self.store.create(self.plan)
        self.assertTrue(worker.step(self.store))
        backup = self.root / "backup"
        backup.mkdir()
        self.store.backup(backup / "campaigns.db")
        restored = Store(backup)
        self.assertEqual(restored.get(uid)["chain"], self.store.get(uid)["chain"])
        with patch.object(worker, "identity", return_value={"version": "divergente"}):
            self.assertTrue(worker.step(restored))
        self.assertEqual(restored.get(uid)["state"], "blocked")
        with self.store.session(True) as db:
            db.execute("UPDATE trials SET checksum='alterado' WHERE campaign=?", (uid,))
        with self.assertRaises(ValueError):
            self.store.get(uid)
        with restored.session(True) as db:
            db.execute("UPDATE campaigns SET seal='alterado' WHERE id=?", (uid,))
        with self.assertRaises(ValueError):
            restored.get(uid)

    def test_replay_export_and_tamper(self):
        first = self.finish(self.store.create(self.plan))
        with self.assertRaises(ValueError):
            self.store.create(first["plan"] | {"seed": 97}, parent=first["id"])
        uid = self.store.create(first["plan"], parent=first["id"])
        with patch.object(worker.scheduler, "replay", wraps=worker.scheduler.replay) as replay:
            second = self.finish(uid)
            self.assertEqual(replay.call_count, first["count"])
        self.assertEqual(second["checksum"], first["checksum"])
        content = archive.package(self.store, first["id"])
        self.assertEqual(archive.verify(BytesIO(content))["checksum"], first["checksum"])
        with ZipFile(BytesIO(content)) as z:
            self.assertIsNone(z.testzip())
            doc = json.loads(z.read("campaign.json"))
        self.assertNotIn("states", doc["trials"][0])
        self.assertNotIn("readings", doc["trials"][0])
        doc["trials"][0]["analysis"]["decision"] = "resultado alterado"
        tampered = BytesIO()
        with ZipFile(tampered, "w") as z:
            z.writestr("campaign.json", json.dumps(doc))
        with self.assertRaises(ValueError):
            archive.verify(tampered)
        with self.store.session(True) as db:
            db.execute("UPDATE campaigns SET report='{}' WHERE id=?", (uid,))
        with self.assertRaises(ValueError):
            self.store.get(uid)

    def test_independent_approval_and_frozen_registry(self):
        first = self.finish(self.store.create(self.plan))
        promoted, refuted = first["report"]["proposals"]
        uid = first["id"]
        model = promoted["proposal"]
        before = self.store.create(self.plan)
        self.store.command(before, "pause")

        def review(stage, actor, proposal=model):
            self.store.review(uid, proposal, stage, actor, "Exercício automatizado em base temporária")

        with self.assertRaises(ValueError):
            review("approved", "Pessoa B")
        with self.assertRaises(ValueError):
            review("technical", "Pessoa A", refuted["proposal"])
        review("technical", "Pessoa A")
        with self.assertRaises(ValueError):
            review("approved", " pessoa a ")
        review("approved", "Pessoa B")
        with self.assertRaises(ValueError):
            review("rejected", "Pessoa C")
        review("rejected", "Pessoa C", refuted["proposal"])
        self.assertFalse(self.store.get(before)["approved"])
        self.assertFalse(self.store.get(uid)["approved"])
        post = self.finish(self.store.create(self.plan))
        self.assertEqual(post["approved"], [promoted])
        self.assertEqual(post["report"]["prior_comparison"][0]["model"], promoted["id"])
        replay = self.finish(self.store.create(self.plan, parent=uid))
        self.assertEqual(first["checksum"], replay["checksum"])
        self.assertFalse(replay["approved"])

    def test_policy_comparison(self):
        plan = self.plan | dict(limit=2)
        primary = self.finish(self.store.create(plan))
        fixed = self.finish(self.store.create(plan | dict(policy="fixed")))
        self.assertEqual(len(research.compare([primary, fixed])), 2)
        for change in (
            dict(count=99),
            dict(identity={}),
            dict(report=None),
            dict(plan=primary["plan"] | dict(seed=83)),
        ):
            with self.assertRaises(ValueError):
                research.compare([primary, fixed | change])

    def test_level_32_not_used_in_design_or_fit(self):
        first = self.finish(self.store.create(self.plan | dict(limit=7)))
        history = first["trials"]
        self.assertEqual(history[0]["design"]["index"], 32)
        self.assertEqual(sum(t["design"]["index"] == 32 for t in history), 1)
        changed = deepcopy(history)
        for point in changed[0]["analysis"]["series"]:
            point["mean"] = 1 - point["mean"]
        for i in range(1, len(history) + 1):
            self.assertEqual(
                design.next_design(first["plan"], history[:i]),
                design.next_design(first["plan"], changed[:i]),
            )
        proposed, _, _ = research.diagnose(first["plan"], changed, [])
        for original, altered in zip(first["report"]["proposals"], proposed, strict=True):
            self.assertEqual(original["held_out"], [0.5])
            self.assertEqual(original["id"], altered["id"])
            self.assertEqual(original["dsl"], altered["dsl"])
            self.assertNotEqual(original["mae"], altered["mae"])

        # Total loss of the reserved observations cannot move the holdout.
        changed[0]["analysis"]["series"] = []
        missing, _, _ = research.diagnose(first["plan"], changed, [])
        for original, unscored in zip(first["report"]["proposals"], missing, strict=True):
            self.assertEqual(original["id"], unscored["id"])
            self.assertEqual(unscored["held_out"], [0.5])
            self.assertEqual(unscored["test_times"], [])
            self.assertTrue(unscored["blocked"])
            self.assertIsNone(unscored["mae"])

    def test_corrupt_pending_design_or_checkpoint(self):
        # Even disk error cannot be solved by deleting the record and repeating the step.
        for change in ("planned", "checkpoint"):
            with self.subTest(change=change):
                store = Store(self.root / change)
                uid = store.create(self.plan)
                with (
                    patch.object(worker, "observed", side_effect=PowerLoss),
                    self.assertRaises(PowerLoss),
                ):
                    worker.step(store)
                (checkpoint,) = (store.path / "checkpoints").glob("*.json")
                if change == "planned":
                    with store.session(True) as db:
                        db.execute("UPDATE campaigns SET planned=? WHERE id=?", ('{"index":99}', uid))
                else:
                    job = json.loads(checkpoint.read_bytes())
                    job["sha256"] = "alterado"
                    checkpoint.write_text(json.dumps(job))
                before = checkpoint.read_bytes()
                self.assertTrue(worker.step(store))
                row = store.get(uid)
                self.assertEqual(row["state"], "blocked")
                self.assertEqual(row["count"], 0)
                self.assertEqual(checkpoint.read_bytes(), before)
                self.assertFalse(worker.step(store))
