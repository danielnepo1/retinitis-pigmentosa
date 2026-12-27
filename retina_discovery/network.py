"""A schematic index over Origins. Topic links are never causal dependencies."""

from collections import defaultdict
from graphlib import CycleError, TopologicalSorter

from retina_matrix.validation import check, text
from retina_origins.empirical import read_rows
from retina_origins.registry import registry

from . import DATA


def _confidence(edge):
    """Conservative reading of a proposed sign in this context, without probabilities."""
    if edge["sign"] == "?":
        return "unresolved"
    if edge["design"] in ("associative", "temporal") or edge["id"] == "E15":
        return "indirect"
    return "limited"


def _key(value):
    return " ".join(value.casefold().split())


def validate(graph, records=None):
    """Reject unsupported assertions or broken links. Return conflicts for inspection."""
    records = registry() if records is None else records
    sources = {p for e in records["relations"].values() for p in e["pmids"]}
    nodes = {n["id"] for n in graph["nodes"]}
    check(len(nodes) == len(graph["nodes"]), "Duplicate node")
    seen = set()
    signs = defaultdict(dict)
    dependencies = defaultdict(TopologicalSorter)
    conflicts = []
    for e in graph["edges"]:
        name = e["id"]
        check(text(name) and name not in seen, "Missing or duplicate relation")
        seen.add(name)
        check(e["source"] in nodes and e["target"] in nodes, f"{name} missing endpoint")
        check(all(text(e.get(k)) for k in ("process", "context", "support", "against",
                  "falsifier", "alternative", "limitations")), f"{name} incomplete evidence")
        for field, known in (("pmids", sources), ("questions", records["questions"])):
            ids = e.get(field)
            check(isinstance(ids, list) and ids and all(text(i) and i in known for i in ids)
                  and len(set(ids)) == len(ids), f"{name} invalid {field}")
        check(e["design"] in ("associative", "temporal", "experimental", "perturbational"),
              f"{name} unknown design")
        original = records["relations"].get(name)
        if original:
            check(e["pmids"] == original["pmids"] and e["design"] == original["desenho"],
                  f"{name} source or design differs from Origins")
        check(e.get("claim") == "hypothesis" and e["confidence"] == _confidence(e),
              f"{name} unjustified causal or confidence claim")
        check(type(e["delay"]) is int and e["delay"] in (0, 1)
              and e["sign"] in ("+", "−", "?"), f"{name} invalid orientation")
        context = _key(e["context"])
        if e["delay"] == 0:
            check(e["sign"] == "?", f"{name} signed effect without temporal order")
            dependencies[context].add(e["target"], e["source"])
        if e["sign"] != "?":
            key = (e["source"], e["target"], _key(e["process"]), context, e["delay"])
            prior = signs[key]
            opposite = "−" if e["sign"] == "+" else "+"
            if opposite in prior:
                conflicts.append(f"{prior[opposite]} and {name} propose opposite signs in {context}")
            prior[e["sign"]] = name
    for context, order in dependencies.items():
        try:
            order.prepare()
        except CycleError as exc:
            path = " → ".join(exc.args[1])
            conflicts.append(f"Zero-delay cycle in {context} ({path})")
    for node in graph["nodes"]:
        check(all(text(node.get(k)) for k in ("id", "label", "description"))
              and node["scale"] in ("anatomical", "cellular", "subcellular", "molecular")
              and node["representation"] == "schematic", "Invalid atlas entry")
        check(node["edges"] and set(node["edges"]) <= seen, f"{node['id']} invalid topic")
    return conflicts


def build():
    """Read the pinned Origins evidence and attach curated question and atlas links."""
    records = registry()
    annotations = read_rows(DATA / "links.csv")
    by_id = {row["id"]: row for row in annotations}
    check(len(annotations) == len(by_id) and by_id.keys() == records["relations"].keys(),
          "Incomplete or duplicate relation annotations")
    edges = []
    for key, row in records["relations"].items():
        link = by_id[key]
        edge = dict(id=key, source=row["de"], target=row["para"], sign=row["sinal"],
                    delay=int(row["atraso"]), process=row["processo"], context=row["contexto"],
                    design=row["desenho"], limitations=row["unidade_incerteza"],
                    support=row["favor"], against=row["contra"], falsifier=row["refutar"],
                    claim="hypothesis", pmids=row["pmids"], questions=link["questions"].split(),
                    alternative=link["alternative"])
        edge["confidence"] = _confidence(edge)
        edges.append(edge)

    nodes = read_rows(DATA / "atlas.csv")
    for n in nodes:
        links = set(n.pop("topics").split())
        links.update(e["id"] for e in edges if n["id"] in (e["source"], e["target"]))
        n["edges"] = sorted(links)
        n["questions"] = sorted({q for e in edges if e["id"] in links for q in e["questions"]})
        n["representation"] = "schematic"
    graph = dict(nodes=nodes, edges=edges)
    graph["conflicts"] = validate(graph, records)
    return graph


def query(graph, *, node=None, question=None):
    """Intersect an atlas topic and a question. Return direct registry rows only."""
    candidates = graph["edges"]
    if node is not None:
        links = next((n["edges"] for n in graph["nodes"] if n["id"] == node), None)
        check(links is not None, "Unknown node")
        candidates = [e for e in candidates if e["id"] in links]
    return [e for e in candidates if question is None or question in e["questions"]]
