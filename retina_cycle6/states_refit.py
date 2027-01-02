"""C6-REFIT/1, part B. The selection-bound test of the stress battery with its references fitted again per assignment.

F1: simulated cohorts only, development seeds 11 and 12 only. The sealed seed is refused.

This is a correction and not a second implementation. The simulator, the fitting functions
(likelihood, npmle, selection_bound) and the scoring of the battery are the recorded ones of
retina_cycle5 and are called as they are. What is written here is the permutation: the recorded
test fitted its wild-type references once, on the observed labels, and permuted the resulting bounds;
here every assignment of the animals to the two arms fits its own references before its statistic.
"""

from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import copy
import json
import os
import tempfile

import numpy as np

from retina_cycle5 import battery, methods, simulate as sim, states

from . import RESULTS, ROOT, custody
from .util import write_json

SEEDS = (11, 12)
RECORDED = ROOT / "manifests/cycle5/stress/development"
OUT = RESULTS / "C6-REFIT-1B.json"
PARTS = Path(os.environ.get("RETINA_C6_WORK") or tempfile.gettempdir()) / "C6-REFIT-1B.parts"  # outside the repository


def refit(animals, recorded_test):
    """The recorded result, with p_upper and the verdict recomputed over refitted assignments."""
    base = recorded_test(animals)
    if base["verdict"] == "INSUFFICIENT":
        return base
    usable = []
    for a in animals:  # the preparation of the recorded test, unchanged
        keep = np.asarray(a["m"]) >= states.TOTAL_MIN
        if keep.sum() >= states.CELLS_MIN:
            usable.append(dict(animal=a["animal"], arm=a["arm"], cells=int(keep.sum()),
                               x=np.asarray(a["x"])[keep], m=np.asarray(a["m"])[keep]))
    size = min(a["cells"] for a in usable)
    for a in usable:
        chosen = np.sort(np.random.default_rng(states.SUBSAMPLE_SEED).permutation(a["cells"])[:size])
        x, m = a["x"][chosen], a["m"][chosen]
        a["table"] = states.likelihood(x, m)
        a["share"] = float(states.npmle(a["table"])[0] @ states.GRID)
        a["error"] = float(np.std(x / m, ddof=1) / np.sqrt(size))
    order = [a for a in usable if a["arm"] == "WT"] + [a for a in usable if a["arm"] != "WT"]
    n_wild = sum(a["arm"] == "WT" for a in order)
    fitted, scored = {}, {}

    def statistic(wild_positions):
        wild = [order[i] for i in wild_positions]
        case = [order[i] for i in range(len(order)) if i not in set(wild_positions)]
        bounds = {}
        for group in (wild, case):
            for i, a in enumerate(group):
                skip = wild[i % len(wild)]["animal"]
                key = tuple(w["animal"] for w in wild if w["animal"] != skip)
                if key not in fitted:
                    fitted[key] = (states.npmle(np.vstack([w["table"] for w in wild if w["animal"] != skip]))[0], size * len(key))
                if (a["animal"], key) not in scored:
                    scored[a["animal"], key] = Fraction(round(states.selection_bound(
                        a["share"], *fitted[key], error=a["error"])["lower"], 6)).limit_denominator(10 ** 6)
                bounds[a["animal"]] = scored[a["animal"], key]
        return (sum(bounds[a["animal"]] for a in case) / len(case) - sum(bounds[a["animal"]] for a in wild) / len(wild)), bounds

    observed, bounds = statistic(tuple(range(n_wild)))
    hits = total = 0
    for wild_positions in combinations(range(len(order)), n_wild):
        total += 1
        hits += statistic(wild_positions)[0] >= observed
    p = Fraction(hits, total)
    same = all(abs(float(bounds[r["animal"]]) - r["bound"]) <= 1e-6 for r in base["animals"])
    shown = p <= states.ALPHA and base["bound"]["RP"] - base["bound"]["WT"] >= states.EFFECT_MIN
    verdict = "NO_BOUND" if not shown else "SELECTION_NEEDS_MOST_CONES" if base["bound"]["RP"] >= states.MOST else "SELECTION_BOUND"
    return dict(base, verdict=verdict, p_upper=p, p_upper_recorded_procedure=base["p_upper"],
                verdict_recorded_procedure=base["verdict"], observed_bounds_reproduced=same, reference_fits=len(fitted))


def task(args):
    """One simulated cohort: the recorded procedure run again, then the same with refitted references."""
    seed, name, index = args
    if seed == battery.SEED or seed not in SEEDS:
        raise custody.Refused("only the development seeds 11 and 12 are run: the sealed seed is not")
    part = PARTS / f"{seed}_{name}_{index}.json"
    if part.is_file():
        return json.loads(part.read_text(encoding="utf-8"))
    scenario = sim.SCENARIOS[name]
    again = battery.replicate(scenario, battery.stream(seed, name, index), index, None)
    cohort, calls, recorded_test = sim.generate(scenario, battery.stream(seed, name, index)), [], states.cohort_test

    def patched(animals):
        out = refit(animals, recorded_test)
        if out["verdict"] != "INSUFFICIENT":
            calls.append(dict(p_recorded_procedure=str(out["p_upper_recorded_procedure"]), p_refit=str(out["p_upper"]),
                              verdict_recorded_procedure=out["verdict_recorded_procedure"], verdict_refit=out["verdict"],
                              observed_bounds_reproduced=out["observed_bounds_reproduced"], assignments=out["assignments"],
                              reference_fits=out["reference_fits"]))
        return out
    states.cohort_test = patched
    try:
        new, by_rule = {}, {}
        for rule in battery.RULES:
            before = len(calls)
            new[rule] = battery._brief(methods.pooled(cohort, rule))
            by_rule[rule] = calls[before:]
    finally:
        states.cohort_test = recorded_test
    out = json.loads(json.dumps(dict(seed=seed, scenario=name, index=index, reproduced=again, refit=new, tests=by_rule), default=str))
    PARTS.mkdir(parents=True, exist_ok=True)
    part.write_text(json.dumps(out), encoding="utf-8")
    return out


def snapshot():
    """What is finished so far, in the recorded order and up to the first cohort that is not: never a chosen subset."""
    done = []
    for seed in SEEDS:
        for name in sim.SCENARIOS:
            for index in range(battery.REPLICATES):
                part = PARTS / f"{seed}_{name}_{index}.json"
                if not part.is_file():
                    return collect(done, False)
                done.append(json.loads(part.read_text(encoding="utf-8")))
    return collect(done, True)


def run(workers=4, limit=None):
    """Every scenario and replicate of the two development seeds, in the recorded order."""
    tasks = [(seed, name, index) for seed in SEEDS for name in sim.SCENARIOS for index in range(battery.REPLICATES)]
    tasks = tasks[:limit] if limit else tasks
    with ProcessPoolExecutor(max_workers=workers) as pool:
        done = list(pool.map(task, tasks))
    return collect(done, len(tasks) == len(SEEDS) * len(sim.SCENARIOS) * battery.REPLICATES)


def _comparable(value):
    return json.loads(json.dumps(value, default=str))


def collect(done, complete):
    recorded = {seed: json.loads((RECORDED / f"seed_{seed}/results.json").read_text(encoding="utf-8")) for seed in SEEDS}
    rows, changed, tests = [], [], []
    rebuilt = {seed: copy.deepcopy(recorded[seed]) for seed in SEEDS}
    for one in done:
        seed, name, index = one["seed"], one["scenario"], one["index"]
        old = recorded[seed]["scenarios"][name]["replicates"][index]
        for rule in battery.RULES:
            same = _comparable(one["reproduced"][rule]) == _comparable(old[rule])
            strip = lambda r: {k: v for k, v in r.items() if k != "state"}
            row = dict(seed=seed, scenario=name, replicate=index, family=rule, recorded_reading=old[rule]["reading"],
                       reproduced_reading=one["reproduced"][rule]["reading"], recorded_row_reproduced_exactly=same,
                       refit_reading=one["refit"][rule]["reading"],
                       reading_changes=one["refit"][rule]["reading"] != old[rule]["reading"],
                       other_fields_equal=_comparable(strip(one["refit"][rule])) == _comparable(strip(old[rule])) or None,
                       tests=one["tests"][rule])
            rows.append(row)
            tests += one["tests"][rule]
            if row["reading_changes"]:
                changed.append({k: row[k] for k in ("seed", "scenario", "replicate", "family", "recorded_reading", "refit_reading", "tests")})
            rebuilt[seed]["scenarios"][name]["replicates"][index][rule] = _comparable(one["refit"][rule])
        same_gate = _comparable(one["reproduced"]["g6"]) == _comparable(old["g6"])
        rows.append(dict(seed=seed, scenario=name, replicate=index, family="g6", recorded_reading=old["g6"]["reading"],
                         reproduced_reading=one["reproduced"]["g6"]["reading"], recorded_row_reproduced_exactly=same_gate))
    predictions = {}
    if complete:
        for seed in SEEDS:
            result = rebuilt[seed]
            for name, block in result["scenarios"].items():
                block["summary"] = battery.summarise(block["replicates"], block["truth"], block["ideal"])
            predictions[seed] = []
            for (key, _, test), old in zip(battery.PREDICTIONS, recorded[seed]["predictions"]):
                held = test(result)
                predictions[seed].append(dict(id=key, recorded=old["outcome"],
                                              refit="NOT_EVALUABLE" if held is None else "HELD" if held else "FAILED"))
    rechecked = {seed: [dict(id=key, recorded=old["outcome"], by_the_predicate_on_the_record=(
        lambda held: "NOT_EVALUABLE" if held is None else "HELD" if held else "FAILED")(test(recorded[seed])))
        for (key, _, test), old in zip(battery.PREDICTIONS, recorded[seed]["predictions"])] for seed in SEEDS}
    rules = [r for r in rows if r["family"] != "g6"]
    out = dict(
        id="C6-REFIT/1", part="B", grade="F1", seeds=list(SEEDS), sealed_seed_run=False,
        status="VERIFIED" if complete else "PARTIAL", cohorts=len(done),
        rows_compared=len(rows), recorded_rows_reproduced_exactly=sum(bool(r["recorded_row_reproduced_exactly"]) for r in rows),
        selection_bound_tests=len(tests), p_changes=sum(t["p_recorded_procedure"] != t["p_refit"] for t in tests),
        test_verdict_changes=sum(t["verdict_recorded_procedure"] != t["verdict_refit"] for t in tests),
        observed_bounds_reproduced=sum(bool(t["observed_bounds_reproduced"]) for t in tests),
        reading_changes=len(changed), changed=changed, predictions_with_refit=predictions,
        predictions_rechecked_on_the_record=rechecked,
        done=[f"{one['seed']}:{one['scenario']}:{one['index']}" for one in done] if not complete else "all 160 cohorts",
        note="The cone method of pull request 21 is not on main and was not run here: the m1 rows of the record are not recomputed.",
        rows=[r for r in rules if r.get("tests")])
    write_json(OUT, out)
    return out


if __name__ == "__main__":
    import sys
    found = run(workers=int(sys.argv[1]) if len(sys.argv) > 1 else 4, limit=int(sys.argv[2]) if len(sys.argv) > 2 else None)
    print({k: v for k, v in found.items() if k not in ("rows", "changed")})
