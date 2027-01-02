"""F1 bench. Seeded synthetic retinas with known cell identities. No biological sample."""

from concurrent.futures import ProcessPoolExecutor
import os

import numpy as np
from scipy import sparse

from . import PLAN, model
from .confirm import by_animal, contrast, evaluate, outcome_verdict

BENCH = PLAN["bench"]
FILLER = 400
# UMIs per 10,000 cell-derived UMIs. Invented round numbers, not estimates from a retina.
PROFILE = {
    "rod": dict(Rho=500, Gngt1=80, Nrl=5, Nr2e3=4, Cngb1=4, Slc24a1=3, Gnat1=40, Cnga1=8, Pde6a=8),
    "cone_m": dict(Arr3=35, Opn1mw=60, Opn1sw=15, Gngt2=45, Pde6h=50, Rxrg=2, Cngb3=2,
                   Gnat2=20, Cnga3=6, Pde6c=9),
    "cone_s": dict(Arr3=35, Opn1mw=4, Opn1sw=140, Gngt2=45, Pde6h=50, Rxrg=2, Cngb3=2,
                   Gnat2=20, Cnga3=6, Pde6c=9),
    "inner": dict(Rxrg=0.3, Gngt2=0.5, Pde6h=0.3, Cngb3=0.1),
    "glia": dict(),
}
GENES = tuple(sorted({g for p in PROFILE.values() for g in p})) + ("mt-Co1", "mt-Nd1") + tuple(
    f"Filler{i:03d}" for i in range(FILLER))
TYPES = tuple(PROFILE)


def _profiles(changes):
    """Rows are types and columns are genes. ``changes`` maps type to gene to a factor."""
    rows = []
    for k, kind in enumerate(TYPES):
        x = np.zeros(len(GENES))
        for g, value in PROFILE[kind].items():
            x[GENES.index(g)] = value * changes.get(kind, {}).get(g, 1)
        x[GENES.index("mt-Co1")] = x[GENES.index("mt-Nd1")] = 150
        rest = 1 / (1 + (np.arange(FILLER) * (2 * k + 3) % FILLER) / 40)
        x[-FILLER:] = rest / rest.sum() * (10000 - x.sum())
        rows.append(x / 10000)
    return np.array(rows)


def simulate(rng, animal, arm, s):
    """One library. ``s`` holds the scenario values of this arm."""
    cone = {g: 2.0 ** e for g, e in s.get("cone_log2", {}).items()}
    noise = 2.0 ** rng.normal(0, s.get("animal_sd", 0.1), 3)
    for g, x in zip(PLAN["outcomes"]["cone"], noise):
        cone[g] = cone.get(g, 1) * x
    changes = dict(cone_m=cone, cone_s=cone)
    changes["rod"] = {g: 2.0 ** e for g, e in s.get("rod_log2", {}).items()}
    changes["inner"] = {g: s.get("inner_cone", 1) for g in PROFILE["inner"]}
    base = _profiles(changes)
    for kind in ("cone_m", "cone_s"):  # Intrinsic rod RNA in cones, if the scenario has it.
        base[TYPES.index(kind)] += s.get("rod_in_cone", 0) * base[0]
    base /= base.sum(axis=1, keepdims=True)

    n = s.get("cells", 2500)
    share = np.array([s["rods"], s["cones"] / 2, s["cones"] / 2, 0, 0], dtype=float)
    share[3:] = (1 - share.sum()) * np.array([0.65, 0.35])
    kinds = rng.choice(5, n, p=share)
    size = np.exp(rng.normal(np.log(np.array([1500, 3000, 3000, 3000, 2500])[kinds] * s.get("depth", 1)), 0.4))
    second = np.where(rng.random(n) < s.get("doublets", 0.06), rng.choice(5, n, p=share), -1)
    extra = np.exp(rng.normal(np.log(np.array([1500, 3000, 3000, 3000, 2500])[second] * s.get("depth", 1)), 0.4))
    mean = base[kinds] * size[:, None]
    mean += np.where(second >= 0, extra, 0)[:, None] * base[np.maximum(second, 0)]

    released = share * np.array([s.get("rod_lysis", 3), 1, 1, 1, 1])
    soup = released @ base / released.sum()
    efficiency = np.exp(rng.normal(0, s.get("soup_sd", 0.3), n))
    load = s["load"] * efficiency
    if s.get("soup_by_depth"):
        load = load * mean.sum(axis=1) / mean.sum(axis=1).mean()
    counts = rng.poisson(mean + load[:, None] * soup)
    empty = rng.poisson(rng.uniform(10, 100, 1500)[:, None] * soup)
    partner = np.isin(second, (1, 2))
    is_cone = np.isin(kinds, (1, 2))
    truth = dict(cone=is_cone & (second < 0),            # Clean cone singlets measure recall.
                 any=is_cone | partner,                   # Without any cone, the call is false.
                 pure=is_cone & ((second < 0) | partner))  # Otherwise it is a mixed doublet.
    return model.Library(animal, arm, GENES, sparse.csc_matrix(counts.T), sparse.csc_matrix(empty.T)), truth


def settings(name, seed, entropy):
    """Scenario values by arm. Nuisance values move in every replicate within locked limits."""
    spec, rng = BENCH["scenarios"][name], np.random.default_rng([entropy, seed, 7])
    out = {}
    for arm in ("WT", "RP"):
        s = BENCH["base"][arm] | spec.get("both", {}) | spec.get(arm, {})
        for key, width in sorted(BENCH["jitter_log2"].items()):
            s[key] = s[key] * 2.0 ** rng.uniform(-width, width)
        out[arm] = s
    return out


def trial(task):
    """One simulated cohort, scored against the known identities. ``evaluate`` never sees them."""
    name, seed, entropy = task
    spec, arm_settings = BENCH["scenarios"][name], settings(name, seed, entropy)
    libraries, truths = [], []
    for a, arm in enumerate(("WT", "RP")):
        for i in range(BENCH["animals"]):
            rng = np.random.default_rng([entropy, BENCH["order"].index(name), seed, a, i])
            lib, truth = simulate(rng, f"{arm}{i + 1}", arm, arm_settings[arm])
            libraries.append(lib)
            truths.append(truth)
    drop = tuple(spec.get("disease_genes", ()))
    result = evaluate(libraries, drop)
    out = dict(scenario=name, seed=seed, status=result["status"], reasons=result["reasons"],
               **{h: result[h] and result[h]["verdict"] for h in ("H1", "H2", "H3")})
    if result["H1"] is None:
        return out
    views, calls, fit = model.identify([model.read(x) for x in libraries], None, drop)
    arms, keys = np.array([x.arm for x in libraries]), [(x.arm, x.animal) for x in libraries]

    def by_arm(x):
        return {arm: float(np.mean(np.asarray(x, float)[arms == arm])) for arm in ("WT", "RP")}

    shift = [arm_settings["RP"]["cone_log2"].get(g, 0) - arm_settings["WT"]["cone_log2"].get(g, 0)
             for g in PLAN["outcomes"]["cone"]]
    s_true = shift[0] - (shift[1] + shift[2]) / 2
    selected = dict(M1=[c == model.IS_CONE for c in calls], votes=[model.legacy(v, False) for v in views],
                    veto=[model.legacy(v) for v in views])
    animals = result["animals"]
    out |= dict(
        S_true=s_true, seed_retention=fit.seed_retention, doublet_leak=fit.doublet_leak,
        load_over_truth=by_arm([v.load / arm_settings[v.arm]["load"] for v in views]),
        agreement={arm: x["mean"] for arm, x in result["H1"]["agreement"].items()},
        predicted_veto_survival=by_arm([animals[a]["predicted_veto_survival"] for _, a in keys]),
        estimated_doublets=by_arm([animals[a]["estimated_doublet_fraction"] or 0 for _, a in keys]), methods={})
    for method, chosen in selected.items():
        recall = by_arm([(m & t["cone"] & v.qc).sum() / max(1, (t["cone"] & v.qc).sum())
                         for m, t, v in zip(chosen, truths, views)])
        size = [int(m.sum()) for m in chosen]
        row = dict(recall=recall, cones=by_arm(size), covered=min(size) >= PLAN["pool"]["cells_min"],
                   false=by_arm([(m & ~t["any"]).sum() / max(1, m.sum()) for m, t in zip(chosen, truths)]),
                   doublet=by_arm([(m & t["any"] & ~t["pure"]).sum() / max(1, m.sum())
                                   for m, t in zip(chosen, truths)]),
                   count_bias=float(np.log2(recall["RP"] / recall["WT"])) if min(recall.values()) > 0 else None)
        if row["covered"]:
            pools = by_animal(keys, [model.pool(x, v, m) for x, v, m in zip(libraries, views, chosen)])
            try:
                est = contrast(pools, corrected=True)
                row |= dict(S_error=est["S"]["mean"] - s_true, G_error=est["G"]["mean"] - shift[0],
                            verdict=outcome_verdict(est))
            except model.Blocked:
                row["covered"] = False
        out["methods"][method] = row
    return out


def run(entropy=None, replicates=None, workers=None):
    entropy = BENCH["entropy"] if entropy is None else entropy
    tasks = [(name, seed, entropy) for name in BENCH["order"] for seed in range(replicates or BENCH["replicates"])]
    with ProcessPoolExecutor(workers or os.cpu_count()) as executor:
        return list(executor.map(trial, tasks))


def _rounded(x):
    if isinstance(x, dict):
        return {k: _rounded(v) for k, v in x.items()}
    return round(x, 6) if isinstance(x, float) else x


def record():
    """The sealed run: every trial, the summary and the verdict of each criterion."""
    trials = [_rounded(t) for t in run()]
    return summary(trials) | dict(trials=trials)


def _mean(values):
    values = [x for x in values if x is not None]
    return round(float(np.mean(values)), 4) if values else None


def summary(trials):
    """Means over replicates and the verdict of every locked acceptance criterion."""
    scenarios = {}
    for name in BENCH["order"]:
        rows = [t for t in trials if t["scenario"] == name]
        done = [t for t in rows if "methods" in t]
        out = dict(replicates=len(rows), status=_tally(t["status"] for t in rows),
                   reasons=_tally(r for t in rows for r in t["reasons"]),
                   **{h: _tally(t[h] for t in rows if t[h]) for h in ("H1", "H2", "H3")})
        for key in ("seed_retention", "doublet_leak"):
            out[key] = _mean(t[key] for t in done)
        for key in ("load_over_truth", "agreement", "predicted_veto_survival", "estimated_doublets"):
            out[key] = {arm: _mean(t[key][arm] for t in done) for arm in ("WT", "RP")}
        out["methods"] = {}
        for method in ("veto", "votes", "M1"):
            runs = [t["methods"][method] for t in done]
            out["methods"][method] = {
                **{k: {arm: _mean(r[k][arm] for r in runs) for arm in ("WT", "RP")}
                   for k in ("recall", "false", "doublet", "cones")},
                "count_bias": _mean(r["count_bias"] for r in runs),
                "count_bias_size": _mean(abs(r["count_bias"]) for r in runs if r["count_bias"] is not None),
                "count_bias_defined": sum(r["count_bias"] is not None for r in runs),
                "covered": sum(r["covered"] for r in runs),
                "S_error": _mean(r.get("S_error") for r in runs), "G_error": _mean(r.get("G_error") for r in runs),
                "verdict": _tally(r["verdict"] for r in runs if "verdict" in r)}
        scenarios[name] = out
    return dict(protocol=PLAN["id"], evidence="F1", clinical_n=0, entropy=BENCH["entropy"],
                scenarios=scenarios, acceptance=accept(scenarios))


def _tally(values):
    out = {}
    for v in sorted(values):
        out[v] = out.get(v, 0) + 1
    return out


def accept(scenarios):
    """The locked F1 criteria. Each one is reported, passed or failed."""
    a = BENCH["acceptance"]
    core = [scenarios[k]["methods"]["M1"] for k in a["core"]]

    def share(name, hypothesis, verdict):
        return scenarios[name][hypothesis].get(verdict, 0) / scenarios[name]["replicates"] >= a["share_min"]

    def bias(name, method):
        x = scenarios[name]["methods"][method]["count_bias_size"]
        return np.inf if x is None else x

    out = dict(
        complete=all(scenarios[k]["replicates"] - scenarios[k]["methods"]["M1"]["covered"] <= a["missing_max"]
                     for k in a["core"]),
        recall=min(min(x["recall"].values()) for x in core) >= a["recall_min"],
        false_cones=max(max(x["false"].values()) for x in core) <= a["false_max"],
        mixed_doublets=max(max(x["doublet"].values()) for x in core) <= a["doublet_max"],
        count_bias=max(bias(k, "M1") for k in a["core"]) <= a["count_bias_max"],
        S_error=max(np.inf if x["S_error"] is None else abs(x["S_error"]) for x in core) <= a["S_error_max"],
        less_count_bias_than_legacy=all(bias(k, "M1") < min(bias(k, "votes"), bias(k, "veto"))
                                        for k in a["less_count_bias_than_legacy_in"]),
        no_false_pass=not any(scenarios[k]["status"].get("PASS") for k in a["no_pass_in"]),
        H2_pass=share(a["H2_pass_in"], "H2", "PASS"), H3_pass=share(a["H3_pass_in"], "H3", "PASS"),
        H2_refuted=share(a["H2_refuted_in"], "H2", "REFUTED"))
    return {k: "PASS" if v else "FAILED" for k, v in out.items()}


def same(a, b):
    """Equal structure and tokens. Numbers may differ in the fourth decimal between platforms."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= 2e-4
    return a == b


def tables(out):
    """Markdown tables of the report. A test compares them with the published text."""
    def pair(x, digits=2):
        return " / ".join("none" if x[arm] is None else f"{x[arm]:.{digits}f}" for arm in ("WT", "RP"))

    def number(x):
        return "none" if x is None else f"{x:+.2f}".replace("-", "−")

    def tally(x):
        return ", ".join(f"{k} {v}" for k, v in x.items()) or "none"

    methods = ["| Scenario | Method | Recall WT / RP | False cones WT / RP | Mixed doublets WT / RP | Count bias | "
               "Cohorts with coverage | Error of S |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    verdicts = ["| Scenario | Protocol verdict | Reasons | H1 | H2 | Estimated doublets WT / RP |",
                "|---|---|---|---|---|---:|"]
    for name in BENCH["order"]:
        s = out["scenarios"][name]
        for method in ("veto", "votes", "M1"):
            m = s["methods"][method]
            methods.append(f"| `{name}` | {method} | {pair(m['recall'])} | {pair(m['false'])} | {pair(m['doublet'])} | "
                           f"{number(m['count_bias'])} | {m['covered']} of {s['replicates']} | {number(m['S_error'])} |")
        verdicts.append(f"| `{name}` | {tally(s['status'])} | {tally(s['reasons'])} | {tally(s['H1'])} | "
                        f"{tally(s['H2'])} | {pair(s['estimated_doublets'])} |")
    criteria = ["| Locked criterion | Result |", "|---|---|"] + [
        f"| `{k}` | {out['acceptance'][k]} |" for k in accept(out["scenarios"])]
    return ["\n".join(x) for x in (methods, verdicts, criteria)]
