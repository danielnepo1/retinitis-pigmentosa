"""Locked gates, animal-level contrasts and verdicts for H1, H2 and H3."""

from hashlib import sha256
import math

import numpy as np
from scipy import stats

from . import PLAN, model

GATES, POOL = PLAN["gates"], PLAN["pool"]
H1, H2, H3 = (PLAN["hypotheses"][k] for k in ("H1", "H2", "H3"))
LEVEL = PLAN["statistics"]["confidence"]
ARMS = ("WT", "RP")


def one_sample(values):
    """Mean and t interval. Each value is one animal."""
    x = np.asarray(values, float)
    half = float(stats.t.ppf((1 + LEVEL) / 2, len(x) - 1) * x.std(ddof=1) / math.sqrt(len(x)))
    return dict(mean=float(x.mean()), low=float(x.mean()) - half, high=float(x.mean()) + half)


def welch(rp, wt):
    """RP minus WT with a Welch interval. Each value is one animal."""
    rp, wt = np.asarray(rp, float), np.asarray(wt, float)
    mean, a, b = float(rp.mean() - wt.mean()), rp.var(ddof=1) / len(rp), wt.var(ddof=1) / len(wt)
    if a + b == 0:
        return dict(mean=mean, low=mean, high=mean)
    df = (a + b) ** 2 / (a * a / (len(rp) - 1) + b * b / (len(wt) - 1))
    half = float(stats.t.ppf((1 + LEVEL) / 2, df) * math.sqrt(a + b))
    return dict(mean=mean, low=mean - half, high=mean + half)


def by_animal(keys, rows):
    """Sum library statistics within an animal. Libraries and cells are never replicates."""
    out = {}
    for key, row in zip(keys, rows):
        out[key] = {k: out[key][k] + v for k, v in row.items()} if key in out else dict(row)
    return out


def split(keys, values):
    return {arm: [v for (a, _), v in zip(keys, values) if a == arm] for arm in ARMS}


def contrast(pools, corrected):
    """S is Gnat2 against the geometric mean of Cnga3 and Pde6c. G is Gnat2 per UMI."""
    s, g = [], []
    for p in pools.values():
        counts = p["counts"] - p["ambient_counts"] if corrected else p["counts"]
        total = p["total"] - p["ambient"] if corrected else p["total"]
        model.require(min(counts) > 0 and total > 0, "OUTCOME_COVERAGE")
        x = np.log2(counts)
        s.append(float(x[0] - x[1:].mean()))
        g.append(float(x[0] - math.log2(total)))
    s, g = split(pools, s), split(pools, g)
    return dict(S=welch(s["RP"], s["WT"]), G=welch(g["RP"], g["WT"]))


def outcome_verdict(x):
    if x["S"]["high"] <= H3["S_max"] and x["G"]["high"] <= H3["G_max"]:
        return "PASS"
    return "REFUTED" if x["S"]["low"] > H3["S_max"] else "INDETERMINATE"


def recovery(keys, views, calls, disease_genes):
    """H1. Agreement of two disjoint half panels defines reference cones without outcome genes."""
    halves = [[c == model.IS_CONE for c in model.identify(views, [tuple(f) for f in part], disease_genes)[1]]
              for part in PLAN["panels"]["split"]]
    rows = by_animal(keys, [dict(a=int(a.sum()), b=int(b.sum()), both=int((a & b).sum()),
                                 m1=int((a & b & (c == model.IS_CONE)).sum()),
                                 veto=int((a & b & (v.total(model.VETO) == 0)).sum()))
                            for a, b, v, c in zip(*halves, views, calls)])
    model.require(min(r["both"] for r in rows.values()) >= H1["reference_min"], "TOO_FEW_REFERENCE_CONES",
                  model.Undecided)
    agreement = split(rows, [(r["both"] / r["a"] + r["both"] / r["b"]) / 2 for r in rows.values()])
    gain = one_sample(split(rows, [(r["m1"] - r["veto"]) / r["both"] for r in rows.values()])["WT"])
    share = {arm: one_sample(agreement[arm]) for arm in ARMS}
    shift = welch(agreement["RP"], agreement["WT"])
    valid = (min(x["low"] for x in share.values()) >= GATES["agreement_min"]
             and max(-shift["low"], shift["high"]) <= GATES["agreement_shift_max"])
    verdict = "INDETERMINATE"
    if valid and gain["low"] >= H1["gain_min"]:
        verdict = "PASS"
    elif valid and gain["high"] < H1["gain_min"]:
        verdict = "REFUTED"
    return dict(verdict=verdict, agreement=share, agreement_shift=shift, gain_wt=gain), valid


def mechanism(keys, views, calls):
    """H2. Rod marker RNA in cones against the load measured in the other cells of the same library."""
    rows = by_animal(keys, [dict(seen=float(v.total(model.VETO)[c == model.IS_CONE].sum()),
                                 expected=v.load * v.frequency(model.VETO) * int((c == model.IS_CONE).sum()))
                            for v, c in zip(views, calls)])
    if min(min(r.values()) for r in rows.values()) <= 0:
        return dict(verdict="INDETERMINATE", reason="NO_ROD_AMBIENT")
    ratio = split(rows, [math.log2(r["seen"] / r["expected"]) for r in rows.values()])
    x, limit = {arm: one_sample(ratio[arm]) for arm in ARMS}, H2["log2_ratio_max"]
    verdict = "INDETERMINATE"
    if all(-limit <= i["low"] and i["high"] <= limit for i in x.values()):
        verdict = "PASS"
    elif any(i["low"] > limit or i["high"] < -limit for i in x.values()):
        verdict = "REFUTED"
    return dict(verdict=verdict, log2_seen_over_expected=x)


def diagnostics(keys, views, calls, leak):
    """Contamination by animal. Doublets with non-rod partners are inferred from the visible ones."""
    rows = by_animal(keys, [
        {name: int((c == i).sum()) for i, name in enumerate(model.CALLS)}
        | dict(barcodes=len(c), failed_qc=int((~v.qc).sum()), load=v.load * len(c),
               cone_depth=float(v.depth[c == model.IS_CONE].sum()),
               cone_load=v.load * int((c == model.IS_CONE).sum()),
               veto_survival=math.exp(-v.load * v.frequency(model.VETO)) * len(c))
        for v, c in zip(views, calls)])
    out = {}
    for (arm, animal), r in rows.items():
        pairs = r["mixed"] / (1 - leak)
        # Failed barcodes carry the code "other", so they leave the partner pool here.
        partner = (r["other"] - r["failed_qc"]) / max(r["rod"], 1)
        out[animal] = dict(
            arm=arm, barcodes=r["barcodes"], failed_qc=r["failed_qc"],
            **{k: r[k] for k in ("rod", "mixed", "cone")}, ambient_umi_per_droplet=r["load"] / r["barcodes"],
            ambient_fraction_of_cones=r["cone_load"] / r["cone_depth"] if r["cone"] else None,
            predicted_veto_survival=r["veto_survival"] / r["barcodes"],
            estimated_doublet_fraction=pairs * (leak + partner) / r["cone"] if r["cone"] else None)
    return out


def _digest(calls):
    return sha256(b"".join(c.astype("u1").tobytes() for c in calls)).hexdigest()


def _without(raw, i, disease_genes):
    """Calls without cone feature ``i``. ``None`` if the method cannot identify cells without it."""
    try:
        return model.identify(raw, [f for j, f in enumerate(model.CONE) if j != i], disease_genes)[1]
    except model.Blocked:
        return None


def evaluate(libraries, disease_genes=()):
    """Run the locked order. Every set of calls is hashed before any outcome count is read."""
    out = dict(protocol=PLAN["id"], H1=None, H2=None, H3=None)
    keys = [(x.arm, x.animal) for x in libraries]
    try:
        model.require(all(arm in ARMS for arm, _ in keys), "ARM")
        model.require(len({animal for _, animal in keys}) == len(set(keys)), "ANIMAL_IN_TWO_ARMS")
        count = {arm: len({k for k in keys if k[0] == arm}) for arm in ARMS}
        model.require(min(count.values()) >= GATES["animals_min"], "TOO_FEW_ANIMALS")
        raw = [model.read(x) for x in libraries]
        views, calls, fit = model.identify(raw, None, disease_genes)
        out["calibration"] = vars(fit)
        out["calls_sha256"] = {"all": _digest(calls)}
        out["animals"] = diagnostics(keys, views, calls, fit.doublet_leak)
        out["H1"], valid = recovery(keys, views, calls, disease_genes)
        out["H2"] = mechanism(keys, views, calls)
    except model.Undecided as error:
        return out | dict(status="INDETERMINATE", reasons=[str(error)])
    except model.Blocked as error:
        return out | dict(status="BLOCKED", reasons=[str(error)])

    animals = out["animals"].values()
    failed = [code for code, bad in (
        ("CALIBRATION_FAILED", fit.seed_retention < GATES["seed_retention_min"]
         or fit.doublet_leak > GATES["doublet_leak_max"]),
        *((flag, any(flag in v.flags for v in views)) for flag in ("AMBIENT_OVERLOAD", "LOW_ROD_AMBIENT")),
        ("IDENTIFICATION_UNSTABLE", not valid),
        ("AMBIENT_MODEL_REFUTED", out["H2"]["verdict"] == "REFUTED"),
        ("CONE_COVERAGE", min(a["cone"] for a in animals) < POOL["cells_min"]),
        ("DOUBLETS", any(a["cone"] and a["estimated_doublet_fraction"] > GATES["doublet_fraction_max"]
                         for a in animals)),
    ) if bad]
    if failed:  # Outcomes stay unread. A failed method cannot be judged by what it finds.
        return out | dict(status="INDETERMINATE", reasons=failed)

    without = {"/".join(f): _without(raw, i, disease_genes) for i, f in enumerate(model.CONE)}
    out["calls_sha256"] |= {k: c and _digest(c) for k, c in without.items()}

    def pools(groups):
        return by_animal(keys, [model.pool(x, v, c == model.IS_CONE)
                                for x, v, c in zip(libraries, views, groups)])

    def covered(groups):
        out = pools(groups)
        model.require(all(p["total"] >= POOL["umi_min"] and min(p["counts"]) >= POOL["outcome_umi_min"]
                          for p in out.values()), "OUTCOME_COVERAGE")
        return out

    try:
        main = covered(calls)
        results = {name: contrast(main, name == "corrected") for name in ("raw", "corrected")}
    except model.Blocked as error:
        return out | dict(status="INDETERMINATE", reasons=[str(error)])

    def shift(groups):
        try:
            return contrast(covered(groups), True)["S"]["mean"]
        except model.Blocked:
            return None

    kept = {name: groups and shift(groups) for name, groups in without.items()}
    verdicts = {outcome_verdict(x) for x in results.values()}
    verdict = verdicts.pop() if len(verdicts) == 1 else "INDETERMINATE"
    if verdict == "PASS" and any(s is None or s > H3["S_max"] for s in kept.values()):
        verdict = "INDETERMINATE"  # A missing or weaker result without one marker can only block PASS.
    out["H3"] = dict(verdict=verdict, **results, S_without_marker=kept)
    return out | dict(status=verdict, reasons=[])
