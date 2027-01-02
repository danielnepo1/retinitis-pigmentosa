"""C6-PANEL/1. The change from the main to the identity-only reading of C5-ARTIFACT/1, one step at a time.

Exploratory, post hoc, F2. Path: the reference first (A to B), the outcome panel second (B to C).
The other path would put a gene in the numerator and in the denominator and is not computed.
"""

from fractions import Fraction
from itertools import combinations
from math import comb

from . import RESULTS, artifact_audit as aa, custody, exact
from .util import write_csv, write_json

OUT, TABLE = RESULTS / "C6-PANEL-1.json", RESULTS / "panel_sensitivity.csv"
STEPS = ("reference_step", "panel_step")
COLUMNS = ["dataset", "contrast", "n_case", "n_control", "status", "delta_A", "delta_B", "delta_C", "reference_step", "panel_step",
           "total", "sum_check", "token", "p_reference_refit", "p_panel_refit", "p_reference_holm", "p_panel_holm",
           "smallest_p_refit", "reading_A", "reading_B", "reading_C", "genes_reference_A", "genes_reference_B", "genes_outcome_B",
           "genes_outcome_C", "genes_not_usable"]


def readings(spec):
    genes = spec["genes"]
    extra = [g for g in genes["cone_markers"] if g not in genes["identity_markers"]]
    return dict(A=dict(markers=genes["cone_markers"], outcome=genes["cone_outcome"]),
                B=dict(markers=genes["identity_markers"], outcome=genes["cone_outcome"]),
                C=dict(markers=genes["identity_markers"], outcome=genes["cone_outcome"] + extra))


def token(reference, panel):
    """The reading tokens of the plan, from the two steps."""
    if abs(reference) >= 2 * abs(panel):
        name = "REFERENCE_DOMINANT"
    elif abs(panel) >= 2 * abs(reference):
        name = "PANEL_DOMINANT"
    else:
        name = "BOTH"
    return name + ("+OPPOSED" if reference * panel < 0 else "")


def steps(level, sets, case, control, rule, scaled):
    """Adjusted contrast of A, B and C and the two steps, for one assignment. None where a reading cannot be computed."""
    found = {name: aa._three(level, one, case, control, rule, scaled) for name, one in sets.items()}
    delta = {name: found[name][0]["A"] for name in sets}
    if any(v is None for v in delta.values()):
        return None, found
    return dict(delta, reference_step=delta["B"] - delta["A"], panel_step=delta["C"] - delta["B"], total=delta["C"] - delta["A"]), found


def decompose(table, one, sets, rule):
    columns = one["control"] + one["case"]
    control, case = list(range(len(one["control"]))), list(range(len(one["control"]), len(columns)))
    level = aa.levels(table, sorted({g for pair in sets.values() for genes in pair.values() for g in genes}), columns)
    scaled, n, k = table["kind"] == "count_like", len(columns), len(case)
    observed, found = steps(level, sets, case, control, rule, scaled)
    states = found["A"][2] | found["C"][2]
    used = {f"{part}_{name}": [g for g in sets[name][part] if states[g] == "used"] for name in sets for part in ("markers", "outcome")}
    out = dict(n=dict(case=k, control=len(control)), assignments=comb(n, k), samples=columns, gene_states=states, genes_used=used,
               genes_not_usable={g: s for g, s in states.items() if s != "used"},
               denominators={g: sum(level[g][i] for i in control) / len(control) for g in level if isinstance(level[g], list)})
    if observed is None:
        return dict(out, status="BLOCKED_INPUT_INCOMPLETE",
                    why="A reading cannot be computed on the common support: " + ", ".join(f"{g} is {s}" for g, s in out["genes_not_usable"].items()))
    if abs(observed["reference_step"] + observed["panel_step"] - observed["total"]) > 1e-12:
        raise ValueError("the two steps do not add up to the whole change")
    index = {name: found[name][1]["A"] for name in sets}
    per_sample = dict(reference_step=[b - a for a, b in zip(index["A"], index["B"])], panel_step=[c - b for b, c in zip(index["B"], index["C"])])
    frozen, refit, undefined = {s: [] for s in STEPS}, {s: [] for s in STEPS}, 0
    for chosen in combinations(range(n), k):
        rest = [i for i in range(n) if i not in chosen]
        again, _ = steps(level, sets, list(chosen), rest, rule, scaled)
        undefined += again is None
        for step in STEPS:
            frozen[step].append(aa._delta(per_sample[step], chosen, rest))
            refit[step].append(None if again is None else again[step])
    out.update(status="COMPUTED", delta={name: observed[name] for name in sets}, total=observed["total"],
               sum_check=abs(observed["reference_step"] + observed["panel_step"] - observed["total"]),
               token=token(observed["reference_step"], observed["panel_step"]), assignments_not_computable=undefined,
               smallest_p_refit=Fraction(1, comb(n, k)), smallest_p_recorded_procedure=Fraction(2 if k == len(control) else 1, comb(n, k)))
    for step in STEPS:
        interval = exact.shift_set([per_sample[step][i] for i in case], [per_sample[step][i] for i in control])
        out[step] = dict(value=observed[step], per_sample=dict(zip(columns, per_sample[step])),
                         sign_by_sample_group=dict(case=[(v > 0) - (v < 0) for v in (per_sample[step][i] for i in case)],
                                                   control=[(v > 0) - (v < 0) for v in (per_sample[step][i] for i in control)]),
                         p_refit=aa._share(refit[step], observed[step])[0], p_recorded_procedure=aa._share(frozen[step], observed[step])[0],
                         interval_1_20=dict(attainable=interval["finite"], low=interval["low"], high=interval["high"]) if interval["finite"]
                         else dict(attainable=False, low=None, high=None))
    out["readings"] = {}
    for name, pair in sets.items():
        read = aa.read_contrast(table, one, pair, rule)
        out["readings"][name] = {proc: dict(verdict=read[proc]["verdict"], basis=read[proc]["basis"], delta=read[proc]["delta"], p=read[proc]["p"])
                                 for proc in ("R0_recorded", "R1_refit")}
    return out


def run(folder, scale="all_rows"):
    spec, reg, rows = aa.plan(), custody.register(), []
    sets = readings(spec)
    for dataset in spec["datasets"]:
        if dataset["held"] or (scale != "all_rows" and dataset["format"]["kind"] != "series_matrix"):
            continue
        table = aa.load(folder, dataset, reg, scale)
        for one in dataset["contrasts"]:
            rows.append(dict(dataset=dataset["id"], contrast=one["name"], kind=table["kind"], **decompose(table, one, sets, spec["rule"])))
    return rows


def panel(folder):
    spec = aa.plan()
    rows = run(folder)
    computed = [r for r in rows if r["status"] == "COMPUTED"]
    family = [(r, step) for r in computed for step in STEPS]
    for (r, step), adjusted in zip(family, exact.holm([r[step]["p_refit"] for r, step in family])):
        r[step]["p_refit_holm_of_family"] = adjusted
    counts = {name: {proc: {v: sum(r["readings"][name][proc]["verdict"] == v for r in computed) for v in ("ARTIFACT", "SURVIVES", "INDETERMINATE")}
                     for proc in ("R0_recorded", "R1_refit")} for name in "ABC"}
    tokens = {}
    for r in computed:
        tokens[r["token"]] = tokens.get(r["token"], 0) + 1
    out = dict(id="C6-PANEL/1", grade="F2", status="exploratory, post hoc", verdict="none: the verdicts of C5-ARTIFACT/1 stay as recorded",
               path="reference first (A to B), outcome panel second (B to C); the other path is not a valid reading and is not computed",
               readings={k: v for k, v in readings(spec).items()}, family_size=len(family), contrasts_computed=len(computed),
               contrasts_blocked=[dict(dataset=r["dataset"], contrast=r["contrast"], why=r["why"]) for r in rows if r["status"] != "COMPUTED"],
               reading_counts=counts, tokens=tokens,
               smallest_holm_p=min((r[step]["p_refit_holm_of_family"] for r, step in family), default=None),
               any_step_below_1_20_after_holm=any(r[step]["p_refit_holm_of_family"] < Fraction(1, 20) for r, step in family),
               held=[d["id"] for d in spec["datasets"] if d["held"]], contrasts=rows,
               array_scale_sensitivity=[dict(dataset=r["dataset"], contrast=r["contrast"], status=r["status"],
                                             **({k: r[k] for k in ("delta", "total", "token")} if r["status"] == "COMPUTED" else {}),
                                             **({s: r[s]["value"] for s in STEPS} if r["status"] == "COMPUTED" else {}))
                                        for r in run(folder, "listed")],
               reading="Sizes and signs are the result. With three against three no adjusted p of this family can be below 1/20: no step "
                       "is called significant and none is called absent. An arithmetic decomposition along one path is not a causal one.",
               clinical_n=0)
    write_json(OUT, out)
    flat = []
    for r in rows:
        base = dict(dataset=r["dataset"], contrast=r["contrast"], n_case=r["n"]["case"], n_control=r["n"]["control"], status=r["status"],
                    genes_not_usable="; ".join(f"{g}: {s}" for g, s in r["genes_not_usable"].items()),
                    genes_reference_A=" ".join(r["genes_used"]["markers_A"]), genes_reference_B=" ".join(r["genes_used"]["markers_B"]),
                    genes_outcome_B=" ".join(r["genes_used"]["outcome_B"]), genes_outcome_C=" ".join(r["genes_used"]["outcome_C"]))
        if r["status"] == "COMPUTED":
            base.update(delta_A=r["delta"]["A"], delta_B=r["delta"]["B"], delta_C=r["delta"]["C"], reference_step=r["reference_step"]["value"],
                        panel_step=r["panel_step"]["value"], total=r["total"], sum_check=r["sum_check"], token=r["token"],
                        p_reference_refit=r["reference_step"]["p_refit"], p_panel_refit=r["panel_step"]["p_refit"],
                        p_reference_holm=r["reference_step"]["p_refit_holm_of_family"], p_panel_holm=r["panel_step"]["p_refit_holm_of_family"],
                        smallest_p_refit=r["smallest_p_refit"],
                        **{f"reading_{n}": f"{r['readings'][n]['R1_refit']['verdict']} ({r['readings'][n]['R1_refit']['basis']})" for n in "ABC"})
        flat.append({k: round(v, 6) if isinstance(v, float) else v for k, v in base.items()})
    write_csv(TABLE, flat, COLUMNS)
    return out
