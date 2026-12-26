"""Private evaluation never uses personal data in these tests."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sqlite3
from unittest import TestCase
from unittest.mock import patch
from retina_matrix import validation as v


def example():
    common = dict(
        study="reserva-01",
        domain="bancada simulada",
        instrument="leitor de teste",
        endpoint="sinal",
        unit="u.a.",
    )
    plan = dict(
        **common,
        scope="synthetic",
        permission="dados sintéticos",
        model_hash="1" * 64,
        source_hash="2" * 64,
        protocol="v1",
        repeatability="erro de teste artificial",
        train=["A", "B"],
        calibration=["C", "D"],
        limits=dict(min_groups=5, gain=0.3, mae=0.2, width=0.4, coverage=0.05, abstain=0.05),
        predictions=[],
    )
    truth = dict(**common, observations=[])
    for i in range(7):
        for t in range(10):
            key = dict(sample=f"s{i}.{t}", group=f"u{i}")
            plan["predictions"].append(
                dict(**key, prediction=1, reference=0, low=0.9, high=1.1, reason="")
            )
            truth["observations"].append(dict(**key, value=1 if t else 1.15))
    plan["target_hash"] = v.target_digest(truth)
    return plan, truth


class GateTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "review.db"
        self.file = Path(tmp.name) / "target.json"
        self.plan, self.truth = example()
        self.file.write_text(json.dumps(self.truth))

    def test_hidden_target_and_weight(self):
        uid = v.freeze(self.db, self.plan)["id"]
        self.assertEqual(v.audit(self.db, uid)["status"], "SELADO")
        target = deepcopy(self.truth)
        target["observations"][0]["value"] = 1000
        self.assertNotEqual(
            v.evaluate(self.plan, target)["mae"], v.evaluate(self.plan, self.truth)["mae"]
        )
        self.assertEqual(uid, v.digest([v.VERSION, self.plan]))
        result = v.score(self.db, uid, self.file)
        self.assertEqual(result["groups"], 7)
        self.assertAlmostEqual(result["coverage"], 0.9)
        self.assertFalse(result["eligible"])
        with self.assertRaises(ValueError):
            v.score(self.db, uid, self.file)
        with self.assertRaises(ValueError):
            v.freeze(self.db, self.plan | dict(model_hash="3" * 64))

    def test_decisions(self):
        # External label only to exercise the flow in an ephemeral folder.
        with patch.object(v.os, "getuid", return_value=13):
            uid = v.freeze(self.db, self.plan | dict(scope="external"))["id"]
            self.assertTrue(v.score(self.db, uid, self.file)["eligible"])
            with self.assertRaises(ValueError):
                v.review(self.db, uid, "technical", "teste")
        with patch.object(v.os, "getuid", return_value=22):
            with self.assertRaises(ValueError):
                v.review(self.db, uid, "approve", "teste")
            v.review(self.db, uid, "technical", "teste")
            with self.assertRaises(ValueError):
                v.review(self.db, uid, "approve", "teste")
        with patch.object(v.os, "getuid", return_value=23):
            self.assertEqual(
                v.review(self.db, uid, "approve", "teste")["status"], "APROVADO NO DOMÍNIO"
            )
        with sqlite3.connect(self.db) as con:
            con.execute("UPDATE frozen SET score='{}'")
        with self.assertRaises(ValueError):
            v.audit(self.db, uid)

    def test_contract(self):
        for change in [
            dict(train=["u0"]),
            dict(train=["C"]),
            dict(endpoint=""),
            dict(unit=None),
            dict(outcome=42),
            dict(predictions=self.plan["predictions"] * 2),
        ]:
            with self.assertRaises(ValueError):
                v.validate(self.plan | change)
        for change in [
            dict(unit="V"),
            dict(domain="outro"),
            dict(observations=[]),
            dict(observations=self.truth["observations"] * 2),
        ]:
            with self.assertRaises(ValueError):
                v.evaluate(self.plan, self.truth | change)
        for vbad in (None, True, float("inf"), float("nan")):
            self.truth["observations"][0]["value"] = vbad
            with self.assertRaises(ValueError):
                v.evaluate(self.plan, self.truth)

    def test_abstention(self):
        for p in self.plan["predictions"][:10]:
            p.update(prediction=None, low=None, high=None, reason="Sem sinal")
        d = v.evaluate(self.plan, self.truth)
        self.assertEqual(d["groups"], 6)
        self.assertAlmostEqual(d["abstention"], 1 / 7)
        self.assertFalse(d["criteria"]["abstention"])

    def test_reserved_twice(self):
        uid = v.freeze(self.db, self.plan)["id"]
        for change in [
            dict(study="B"),
            dict(study="B", source_hash="4" * 64),
            dict(study="B", target_hash="5" * 64),
        ]:
            with self.assertRaises(ValueError):
                v.freeze(self.db, self.plan | change)
        self.truth["observations"][0]["value"] = 10
        self.file.write_text(json.dumps(self.truth))
        with self.assertRaises(ValueError):
            v.score(self.db, uid, self.file)
        with sqlite3.connect(self.db) as db:
            db.execute(
                "INSERT INTO opinions(id,step,actor,note) VALUES(?, 'approve', 1, 'inválido')", (uid,)
            )
        with self.assertRaises(ValueError):
            v.audit(self.db, uid)

    def test_partial_overlap_across_plans(self):
        original = v.freeze(self.db, self.plan)["id"]
        # Change all sample IDs, both file commitments and the study name.
        # The aliases of independent units alone reveal any overlap.
        second = deepcopy(self.plan)
        second.update(study="other", source_hash="3" * 64, target_hash="4" * 64)
        for p in second["predictions"]:
            p.update(sample="new-" + p["sample"], group="new-" + p["group"])
        for group in ("A", "D", "u6"):
            with self.subTest(old_unit_in_new_test=group):
                overlap = deepcopy(second) | dict(train=["F"], calibration=["G"])
                overlap["predictions"][0].update(group=group)
                v.validate(overlap)
                with self.assertRaisesRegex(ValueError, "held-out unit"):
                    v.freeze(self.db, overlap)
        v.score(self.db, original, self.file)
        for role in ("train", "calibration"):
            with self.subTest(old_test_in_new_partition=role):
                with self.assertRaisesRegex(ValueError, "held-out unit"):
                    v.freeze(self.db, second | {role: ["u0"]})
        # Shared development data are allowed with a fresh independent test.
        uid = v.freeze(self.db, second)["id"]
        self.assertEqual(v.audit(self.db, uid)["status"], "SELADO")
        self.assertEqual(v.audit(self.db, original)["score"]["groups"], 7)

    def test_abstention_does_not_release_unit(self):
        for prediction in self.plan["predictions"]:
            if prediction["group"] == "u1":
                prediction.update(prediction=None, low=None, high=None, reason="missing input")
        v.freeze(self.db, self.plan)
        second = deepcopy(self.plan)
        second.update(study="other", source_hash="3" * 64, target_hash="4" * 64)
        second["predictions"] = [p for p in second["predictions"] if p["group"] == "u1"]
        with self.assertRaisesRegex(ValueError, "held-out unit"):
            v.freeze(self.db, second)

    def test_strict_json_and_extremes(self):
        with self.assertRaises(ValueError):
            v.parse('{"samples":[{"value":1,"value":2}]}')
        with self.assertRaises(ValueError):
            v.target_digest(self.truth | dict(observations=self.truth["observations"] * 2))
        result = v.evaluate(self.plan, self.truth)
        self.assertAlmostEqual(result["worst_absolute"], 0.15)
        self.assertAlmostEqual(result["mean_group_p95"], 0.0825)
        self.assertEqual(result["abstained"], 0)
        npair = result["ci95"]["rmse"]
        self.assertEqual(npair, [v.math.sqrt(mse) for mse in result["ci95"]["mse"]])
