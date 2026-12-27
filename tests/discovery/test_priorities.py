import unittest

from retina_discovery import design, network, priorities
from retina_origins.registry import registry


class Priorities(unittest.TestCase):
    def test_ordinal_scores_and_blockers(self):
        rows = priorities.rank()
        self.assertEqual(rows, sorted(rows, key=lambda r: (-r["score"], r["id"])))
        self.assertEqual(rows[0]["id"], "D02")
        self.assertEqual(rows[0]["next"], design.analyze()["next"])
        self.assertEqual(rows[0]["question"], "Q08")
        self.assertEqual(len(rows), 6)
        self.assertEqual({r["id"] for r in rows}, {"P1", "P2", "P3", "P4", "P5", "D02"})
        records = registry()
        for row in rows:
            self.assertEqual(row["status"], "BLOCKED")
            scores = row["factors"]
            self.assertEqual(len(scores), 10)
            self.assertTrue(all(type(s) is int and 0 <= s <= 3 for s in scores.values()))
            self.assertEqual(scores["feasibility"], 0)
            self.assertEqual(row["score"], sum(scores.values()) +
                             2 * (scores["falsifiability"] + scores["information"]))
            if row["id"] != "D02":
                plan = records["protocols"][row["id"]]
                self.assertEqual((row["question"], row["next"]), (plan["qid"], plan["proxima"]))
                self.assertIn(records["results"][row["id"]]["falta"], row["rationale"])

    def test_drafts_keep_their_counterevidence_and_context(self):
        questions = registry()["questions"]
        for edge in network.build()["edges"]:
            draft = priorities.propose(edge["id"])
            self.assertEqual(draft["status"], "DRAFT")
            self.assertEqual(draft["question"], edge["questions"][0])
            self.assertEqual(draft["observables"], questions[draft["question"]]["medidas"])
            for field in ("id", "alternative", "pmids", "support", "against", "falsifier"):
                self.assertEqual(draft[field], edge[field])
            self.assertIn(edge["process"], draft["mechanism"])
            self.assertIn(edge["context"], draft["mechanism"])
            self.assertEqual("Direction unresolved" in draft["mechanism"], edge["sign"] == "?")
        with self.assertRaisesRegex(ValueError, "Unknown relation"):
            priorities.propose("E99")
