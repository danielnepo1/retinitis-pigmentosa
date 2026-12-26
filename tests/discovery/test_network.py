"""Protect context, evidence boundaries and unresolved temporal order."""

import unittest

from retina_discovery.network import build, query, validate
from retina_origins.registry import registry


class Network(unittest.TestCase):
    def setUp(self):
        self.graph = build()
        self.edges = {e["id"]: e for e in self.graph["edges"]}

    def test_preserve_sources_and_evidence(self):
        records = registry()
        self.assertEqual(self.edges.keys(), records["relations"].keys())
        linked = {q for e in self.edges.values() for q in e["questions"]}
        self.assertEqual(linked, records["questions"].keys())
        for name, row in records["relations"].items():
            edge = self.edges[name]
            for field, key in (("source", "de"), ("target", "para"), ("sign", "sinal"),
                               ("pmids", "pmids"), ("process", "processo"), ("support", "favor"),
                               ("against", "contra"), ("falsifier", "refutar"), ("context", "contexto")):
                self.assertEqual(edge[field], row[key])
            self.assertEqual(edge["delay"], int(row["atraso"]))
            self.assertEqual(edge["claim"], "hypothesis")

    def test_search_from_each_scale(self):
        seen = set()
        for node in self.graph["nodes"]:
            seen.add(node["scale"])
            self.assertEqual(node["representation"], "schematic")
            edges = query(self.graph, node=node["id"])
            self.assertEqual({q for e in edges for q in e["questions"]}, set(node["questions"]))
            self.assertTrue(edges)
        self.assertEqual(seen, {"anatomical", "cellular", "subcellular", "molecular"})
        self.assertEqual([e["id"] for e in query(self.graph, node="cilium", question="Q05")],
                         ["E03"])
        self.assertFalse(query(self.graph, node="cilium", question="Q12"))
        with self.assertRaisesRegex(ValueError, "Unknown node"):
            query(self.graph, node="unknown")

    def test_opposite_signs_require_matching_process_context_and_endpoints(self):
        microglia = query(self.graph, node="G", question="Q12")
        self.assertEqual({e["sign"] for e in microglia}, {"+", "−"})
        self.assertEqual(self.graph["conflicts"], [])
        injury = self.edges["E12"]
        other = dict(injury, id="trial", sign="+", context="Different window")
        self.graph["edges"].append(other)
        self.assertEqual(validate(self.graph), [])
        other["context"] = injury["context"].upper()
        other["process"] = "  ".join(injury["process"].split())
        conflict, = validate(self.graph)
        self.assertIn("E12", conflict)
        self.assertIn("trial", conflict)

    def test_zero_delay_cycles_and_delayed_feedback(self):
        entry = self.edges["E02"]
        reverse = dict(entry, id="reverse", source=entry["target"], target=entry["source"])
        self.graph["edges"].append(reverse)
        self.assertIn("Zero-delay cycle", validate(self.graph)[0])
        reverse["delay"] = 1
        self.assertEqual(validate(self.graph), [])
        reverse.update(delay=0, context="Another preparation")
        self.assertEqual(validate(self.graph), [])
        reverse["target"] = reverse["source"]
        self.assertIn("Zero-delay cycle", validate(self.graph)[0])

    def test_no_claim_upgrade_or_sign_without_order(self):
        original = self.edges["E01"]
        self.assertEqual(original["confidence"], "indirect")
        for replacement in (dict(claim="causal"), dict(confidence="established"),
                            dict(design="experimental", confidence="limited"), dict(delay=0)):
            with self.subTest(replacement), self.assertRaises(ValueError):
                self.graph["edges"][0] = original | replacement
                validate(self.graph)

    def test_broken_links_and_missing_counterevidence(self):
        for replacement in (dict(id="E02"), dict(questions=["Q99"]), dict(pmids=[]),
                            dict(pmids=self.edges["E02"]["pmids"]), dict(source="missing"),
                            dict(against=""), dict(alternative=""), dict(delay=True)):
            with self.subTest(replacement), self.assertRaises(ValueError):
                self.graph["edges"][0] = self.edges["E01"] | replacement
                validate(self.graph)
        self.graph["edges"][0] = self.edges["E01"]
        self.graph["nodes"][0]["edges"].append("E99")
        with self.assertRaisesRegex(ValueError, "invalid topic"):
            validate(self.graph)
