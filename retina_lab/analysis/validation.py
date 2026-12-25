"""Estimativas empíricas por par virtual. Sem inferência populacional."""

from collections import defaultdict
from statistics import fmean


def interval(values):
    if not values:
        return dict(mean=None, low=None, high=None, n=0)
    ordered = sorted(values)

    def quantile(p):
        i = p * (len(values) - 1)
        j = int(i)
        return ordered[j] + (ordered[min(j + 1, len(values) - 1)] - ordered[j]) * (i - j)

    return dict(mean=fmean(values), low=quantile(0.025), high=quantile(0.975), n=len(values))


def summarize(p, readings):
    series = defaultdict(dict)
    for r in readings:
        if r["value"] is not None:
            series[r["observable"], r["group"], r["time"]][r["replica"]] = r["value"]
    endpoint = p["primary_endpoint"]
    rows = [
        dict(observable=k, group=g, time=t, **interval(list(samples.values())))
        for (k, g, t), samples in sorted(series.items())
    ]
    results = {}
    for obs in sorted({r["observable"] for r in readings}):
        a = series[obs, "cenario", 4]
        b = series[obs, "rival" if p["model_id"] == "C" else "controle", 4]
        pairs = sorted(a.keys() & b.keys())
        results[obs] = interval([a[i] - b[i] for i in pairs])
    value = results[endpoint]["mean"]
    decision = "Inconclusivo por censura ou dados ausentes."
    if results[endpoint]["n"] == p["resource_budget"]["replicas"]:
        if p["model_id"] == "A":
            if results["trafego"]["n"] == p["resource_budget"]["replicas"]:
                decision = (
                    "Tráfego e sinal discordam."
                    if results["trafego"]["mean"] > 0.04 and abs(value) <= 0.04
                    else "Discordância não demonstrada."
                )
        elif p["model_id"] == "B":
            decision = (
                "Ganho de ATP acima do limiar."
                if value > 0.04
                else "Ganho acima do limiar não demonstrado."
            )
        else:
            decision = (
                "O marcador não distingue os cenários."
                if abs(value) <= 0.04
                else "Diferença entre cenários acima do limiar."
            )
    return dict(
        series=rows,
        contrasts=results,
        endpoint=endpoint,
        decision=decision,
        baseline=0,
        interpretation="Cenário sintético sem inferência biológica.",
    )
