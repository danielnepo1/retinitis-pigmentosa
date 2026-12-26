"""Editorial priorities for follow-up designs and evidence-linked hypothesis drafts."""

from retina_matrix.validation import check
from retina_origins.registry import registry

from . import design, network


# Follow retina_lab.analysis.planner's ordinal weighted sum, with explicit evidence gaps.
WEIGHTS = dict(plausibility=1, evidence=1, uncertainty=1, originality=1, relevance=1,
               falsifiability=3, feasibility=1, translation=1, information=3, compute_economy=1)
OPTIONS = {
    "D02": ("Cell composition versus per-cell RNA", (2, 2, 3, 0, 3, 3, 0, 1, 3, 1)),
    "P1": ("Active pigment versus signaling and recovery", (2, 2, 2, 0, 3, 3, 0, 1, 2, 2)),
    "P2": ("Disc formation versus later breakdown", (2, 2, 3, 0, 2, 2, 0, 1, 3, 1)),
    "P3": ("Metabolic support versus oxygen and inflammation", (3, 2, 3, 0, 3, 2, 0, 2, 3, 0)),
    "P4": ("Glucose supply versus exchange and oxidation", (2, 2, 3, 0, 2, 3, 0, 1, 3, 1)),
    "P5": ("Shared injury threshold versus genotype-specific recovery", (2, 1, 3, 0, 3, 2, 0, 2, 3, 0)),
}


def rank():
    """Order the search for missing data. No study is authorized or started here."""
    records = registry()
    rows = []
    for key, (title, scores) in OPTIONS.items():
        factors = dict(zip(WEIGHTS, scores, strict=True))
        score = sum(value * WEIGHTS[name] for name, value in factors.items())
        if key == "D02":
            question = "Q08"
            action = design.analyze()["next"]
            reason = ("D01 failed direct transfer. Bulk RNA alone cannot distinguish the two "
                      "terms. New matched measurements in independent animals are missing.")
        else:
            protocol = records["protocols"][key]
            result = records["results"][key]
            question, action = protocol["qid"], protocol["proxima"]
            reason = f'Prior exploratory F2 analysis. {result["resultado"]} Still needed — {result["falta"]}'
        rows.append(dict(id=key, question=question, title=title, score=score, factors=factors,
                         rationale=reason, next=action, status="BLOCKED"))
    return sorted(rows, key=lambda row: (-row["score"], row["id"]))


def propose(edge_id):
    """Link a local hypothesis to the first curated question and its candidate measurements."""
    edge = next((e for e in network.build()["edges"] if e["id"] == edge_id), None)
    check(edge is not None, "Unknown relation")
    question = edge["questions"][0]
    observables = registry()["questions"][question]["medidas"]
    mechanism = f'{edge["process"]} ({edge["context"]}).'
    if edge["sign"] == "?":
        mechanism += " Direction unresolved."
    return dict(id=edge_id, question=question, mechanism=mechanism, observables=observables,
                status="DRAFT", **{k: edge[k] for k in
                                    ("alternative", "support", "against", "falsifier", "pmids")})
