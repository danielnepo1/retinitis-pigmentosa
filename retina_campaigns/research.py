"""Planning and synthesis. They receive only observations and the plan stated."""

from collections import Counter
from statistics import fmean

from . import candidates
from .design import LIMITS, OBS, MODELS, NAMES, candidate_rows, findings, keys, by_level, fingerprint
from .evidence import assess, library


def policy_metrics(history):
    # Descriptive exploration metrics, without electing a mechanism.
    challenges = [r["test"] for r in history if r["test"] and r["test"]["gain"] is not None]
    return dict(
        designs=len(set(r["design"]["design_id"] for r in history)),
        readings=sum(r["n"] for r in history),
        usable=sum(r["qc"].get("ok", 0) + r["qc"].get("zero", 0) for r in history),
        challenges=len(challenges),
        separated=sum(abs(t["gain"]) > 0.021 for t in challenges),
    )


def compare(campaigns):
    if len(campaigns) < 2 or any(not c.get("report") for c in campaigns):
        raise ValueError("Select finished campaigns.")
    if len({c["id"] for c in campaigns}) != len(campaigns):
        raise ValueError("Select distinct campaigns.")

    def budget(c):
        return (
            {k: v for k, v in c["plan"].items() if k != "policy"},
            c["identity"],
            c["approved"],
            c["count"],
        )

    if any(budget(c) != budget(campaigns[0]) for c in campaigns):
        raise ValueError("Compare on the same mission, seed, version, budget, comparators and size.")

    # Compare the same linear family in identical reserved observations.
    def test_mae(c):
        return {
            (x["line"], x["mechanism"], x["test_sha256"]): x["mae"]
            for x in c["report"]["proposals"]
            if not x["blocked"] and x["parent"] is None
        }

    scores = [test_mae(c) for c in campaigns]
    shared = sorted(set.intersection(*(set(s) for s in scores)))
    return [
        dict(
            id=c["id"],
            policy=c["plan"]["policy"],
            **c["report"]["metrics"],
            matched=len(shared),
            linear_mae=fmean(s[i] for i in shared) if shared else None,
        )
        for c, s in zip(campaigns, scores, strict=True)
    ]


def diagnose(p, history, approved):
    models = []
    predicted = []
    intervals = []
    for (k, m), rows in sorted(candidate_rows(history).items()):
        for prior in approved:
            if (prior["line"], prior["mechanism"]) != (k, m):
                continue
            predicted_values = candidates.predict(
                prior, [dict(strength=r["strength"], time=r["time"]) for r in rows]
            )
            errors = [abs(r["value"] - v) for r, v in zip(rows, predicted_values, strict=True)]
            predicted.append(
                dict(
                    model=prior["id"],
                    line=k,
                    mechanism=m,
                    mae=fmean(errors),
                    scope="Comparação sintética, possível sobreposição com o ajuste.",
                )
            )
        # The design reserves the top level even if none of its readings survive QC.
        if len({r["strength"] for r in rows} - {LIMITS[k]}) < 2:
            continue
        for model in candidates.propose(k, rows, p["seed"], reserved=LIMITS[k]):
            item = {**model, "line": k, "mechanism": m, "observable": OBS[k]}
            item["proposal"] = fingerprint(item)
            models.append(item)
        # Sensitivity of observation between extremes, never from the hidden state.
        end = [r for r in rows if r["time"] == 4]
        if end:
            lo = min(end, key=lambda r: r["strength"])
            hi = max(end, key=lambda r: r["strength"])
            if hi["strength"] > lo["strength"]:
                intervals.append(
                    dict(
                        key=k,
                        mechanism=m,
                        observable=NAMES[OBS[k]],
                        slope=(hi["value"] - lo["value"]) / (hi["strength"] - lo["strength"]),
                        low=lo["strength"],
                        high=hi["strength"],
                    )
                )
    return models, predicted, intervals


def finish(p, history, approved):
    evidence = assess(p["mission"])
    models, predicted, slopes = diagnose(p, history, approved)
    notes = findings(history)
    if p["mission"] == "D":
        notes.append(
            "Trajetórias independentes de A, B e C. Não há transformação validada entre os domínios."
        )
    tasks = []
    for k in keys(p["mission"]):
        grid = by_level(history, k)
        complete = sum(len(v) == len(MODELS[k]) for v in grid.values())
        if complete < 3:
            tasks.append(f"{k} · Completar pelo menos três níveis antes do ajuste exploratório.")
        else:
            tasks.append(
                {
                    "A": "A · Validar a tabela S02 final antes de testar Light.",
                    "B": "B · Procurar ATP, redox e função medidos na mesma unidade de cones.",
                    "C": "C · Separar destino celular de preservação com medidas conjuntas independentes.",
                }[k]
            )
    query = {
        "A": "rodopsina trafficking",
        "B": "cones metabolism",
        "C": "muller regeneration",
        "D": "retina metabolism",
    }[p["mission"]]
    readings = {"query": query, "papers": library(query)[:3]}
    counts = Counter(m["status"] for m in models)
    return dict(
        metrics=policy_metrics(history),
        synthetic=notes,
        evidence=evidence,
        proposals=models,
        candidate_counts=dict(counts),
        prior_comparison=predicted,
        sensitivity=slopes,
        next=tasks,
        reading=readings,
        caution="F1 · Cenários e candidatos sintéticos. O ajuste às simulações não demonstra eficácia nem causalidade biológica.",
    )
