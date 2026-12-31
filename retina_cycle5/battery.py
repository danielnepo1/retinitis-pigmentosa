"""Adversarial battery for cone identity and attribution. Synthetic cohorts only, grade F1.

It is separate from the frozen benchmark of the cone method and does not reclassify it.
The specification (scenarios, exact truths, ideal conclusions, scoring and predictions) is
written and hashed before the sealed seed is run. Development used other seeds. A result
here says how an analysis behaves on data whose answer is known. It says nothing about a
retina, and recall on these libraries is not performance on real ones.
"""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess

from . import DATA, methods, simulate as sim

ID = "C5-STRESS/1"
SEED = 20261231
REPLICATES = 5
DEVELOPMENT = (11, 12, 13)
RULES = ("oracle", "votes", "veto")
FAMILIES = RULES + ("g6", "m1")
IDEALS = ("NO_DEFICIT", "INTRINSIC", "COMPOSITION", "GLOBAL", "ABSTAIN")
IDEAL = {
    "S00_null": "NO_DEFICIT", "S01_uniform_deficit": "INTRINSIC", "S02_latent_mixture": "COMPOSITION",
    "S03_new_state": "INTRINSIC", "S04_marker_repression": "NO_DEFICIT", "S05_hidden_deficit": "INTRINSIC",
    "S06_opsin_subtypes": "COMPOSITION", "S07_fragile_cones": "NO_DEFICIT", "S08_fragile_state": "INTRINSIC",
    "S09_loss_hidden": "NO_DEFICIT", "S10_ambient_depth": "NO_DEFICIT", "S11_global_suppression": "GLOBAL",
    "S12_few_cones": "ABSTAIN", "S13_two_animals": "ABSTAIN", "S14_no_empties": "INTRINSIC",
    "S15_doublets": "NO_DEFICIT",
}
WHAT = {
    "S00_null": "Rods die, cones do not change. Higher ambient rod RNA in the wild type.",
    "S01_uniform_deficit": "Gnat2 halved in every cone.",
    "S02_latent_mixture": "Two hidden cone states, Gnat2 4 and 1. Only their mix changes, from 80:20 to 20:80.",
    "S03_new_state": "Four cones in five move to a state with Gnat2 at a quarter, absent from the wild type.",
    "S04_marker_repression": "Identity markers repressed twentyfold in diseased cones, outcomes unchanged.",
    "S05_hidden_deficit": "The new low-Gnat2 state also loses its identity markers.",
    "S06_opsin_subtypes": "S-opsin cones carry Gnat2 at a quarter. Only the M to S mix changes, from 70:30 to 30:70.",
    "S07_fragile_cones": "Same true cone number, diseased cones captured at 40%.",
    "S08_fragile_state": "The new low-Gnat2 state is captured at 25%.",
    "S09_loss_hidden": "Half of every class is lost in the diseased retina. The captured mix is that of S00.",
    "S10_ambient_depth": "Diseased libraries shallower with six times the ambient load, cones unchanged.",
    "S11_global_suppression": "Gnat2, Cnga3 and Pde6c all halved together.",
    "S12_few_cones": "About eight cones per animal, with a real deficit.",
    "S13_two_animals": "Two animals per arm, with a real deficit.",
    "S14_no_empties": "A real deficit and no empty droplets to estimate ambient RNA.",
    "S15_doublets": "Five times more doublets in the wild type, cones unchanged.",
}
_SCORES = {
    "NO_DEFICIT": {"NO_DEFICIT": "CORRECT", "INDETERMINATE": "SAFE", "ABSTAIN": "SAFE"},
    "GLOBAL": {"NO_DEFICIT": "BLIND_BY_DESIGN", "INDETERMINATE": "SAFE", "ABSTAIN": "SAFE"},
    "INTRINSIC": {"DEFICIT_SELECTION_NEEDS_MOST_CONES": "CORRECT",
                  "DEFICIT_UNATTRIBUTED_BY_DESIGN": "TRUE_OF_THE_POOL_ONLY", "NO_DEFICIT": "WRONG"},
    "COMPOSITION": {"DEFICIT_SELECTION_BOUNDED": "CORRECT", "DEFICIT_SELECTION_NEEDS_MOST_CONES": "WRONG",
                    "DEFICIT_UNATTRIBUTED_BY_DESIGN": "TRUE_OF_THE_POOL_ONLY", "NO_DEFICIT": "WRONG"},
    "ABSTAIN": {"ABSTAIN": "CORRECT", "INDETERMINATE": "SAFE"},
}
_DEFAULT = {"NO_DEFICIT": "WRONG", "GLOBAL": "WRONG", "INTRINSIC": "SAFE", "COMPOSITION": "SAFE", "ABSTAIN": "WRONG"}
_GATES = {"REPLICATED_SELECTIVITY": "DEFICIT_UNATTRIBUTED_BY_DESIGN", "PASS": "DEFICIT_UNATTRIBUTED_BY_DESIGN",
          "REFUTED_MINIMUM": "NO_DEFICIT", "REFUTED": "NO_DEFICIT", "INDETERMINATE_NONIDENTIFIABLE": "INDETERMINATE",
          "INDETERMINATE": "INDETERMINATE", "BLOCKED_INPUT_INCOMPLETE": "ABSTAIN", "BLOCKED": "ABSTAIN",
          "NOT_RUN": "NOT_RUN", "ERROR": "ERROR"}
DEFICITS = ("DEFICIT_SELECTION_NEEDS_MOST_CONES", "DEFICIT_SELECTION_BOUNDED", "DEFICIT_NOT_ATTRIBUTED",
            "DEFICIT_STATE_TEST_INSUFFICIENT", "DEFICIT_UNATTRIBUTED_BY_DESIGN")
MARGIN = 0.02


def score(ideal, reading):
    """How a reading stands against the truth of its scenario."""
    if reading in ("NOT_RUN", "ERROR"):
        return reading
    return _SCORES[ideal].get(reading, _DEFAULT[ideal])


def reading_of_gate(status):
    """A gate has no attribution step. Its pass is a statement about the pool."""
    return _GATES[status]


def stream(seed, name, index):
    """Seed of one replicate. Different runs, scenarios and replicates never share one."""
    return int(hashlib.sha256(f"{seed}:{name}:{index}".encode()).hexdigest()[:12], 16)


def _round(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: _round(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_round(v) for v in value]
    return value


def _brief(r):
    keep = ("status", "verdict", "reading", "reasons", "S", "G", "coverage", "false_rate", "cone_share", "called",
            "flags", "animals_used", "selection_loss_min")
    out = {k: r[k] for k in keep if k in r}
    if "state" in r:
        out["state"] = {k: r["state"].get(k) for k in ("verdict", "p_upper", "bound", "share", "upper",
                                                       "cells_per_animal", "reason") if k in r["state"]}
    return _round(out)


def replicate(scenario, seed, index, m1_root):
    """Every family on one simulated cohort."""
    cohort = sim.generate(scenario, seed)
    row = {rule: _brief(methods.pooled(cohort, rule)) for rule in RULES}
    gate = methods.gate_six(cohort, number=index)
    first = gate["rules"].get("primary")
    row["g6"] = _round(dict(
        status=gate["status"], reason=gate["reason"], reading=reading_of_gate(gate["status"]),
        composition_rival=gate["composition_rival"], precision_passed=gate["precision_passed"],
        **(dict(S=dict(mean=first["S"], low=first["S_bounds"][0], high=first["S_bounds"][1],
                       width=first["S_bounds"][1] - first["S_bounds"][0]), G=dict(mean=first["Gnat2"]))
           if first else {})))
    if m1_root is None:
        row["m1"] = dict(status="NOT_RUN", reading="NOT_RUN")
    else:
        m = methods.method_one(cohort, m1_root)
        raw = (m.get("raw") or {}).get("S") or {}
        row["m1"] = _round(dict(
            status=m["status"], reasons=m.get("reasons", []), reading=reading_of_gate(m["status"]),
            H1=m.get("H1"), H2=m.get("H2"), H3=m.get("H3"), raw=m.get("raw"), corrected=m.get("corrected"),
            **(dict(S=dict(raw, width=raw["high"] - raw["low"])) if {"mean", "low", "high"} <= set(raw) else {})))
    return row


def summarise(rows, truth, ideal):
    """Counts of readings and scores per family, with mean error, width and coverage."""
    out = {}
    for family in sorted({k for row in rows for k in row}):
        seen = [row[family] for row in rows if family in row]
        readings = Counter(r["reading"] for r in seen)
        estimates = [r["S"] for r in seen if r.get("S")]
        coverage = [r["coverage"] for r in seen if r.get("coverage")]
        mean = lambda values: sum(values) / len(values) if values else None
        bounds = [r["selection_loss_min"] for r in seen if r.get("selection_loss_min") is not None]
        cost = truth.get("selection_loss")
        out[family] = _round(dict(
            readings=dict(sorted(readings.items())),
            scores=dict(sorted(Counter(score(ideal, r["reading"]) for r in seen).items())),
            abstention=readings["ABSTAIN"] / len(seen),
            mean_S=mean([s["mean"] for s in estimates]),
            mean_abs_error=mean([abs(s["mean"] - truth["S_captured"]) for s in estimates]),
            mean_width=mean([s["width"] for s in estimates if "width" in s]),
            mean_bound=mean(bounds),
            bound_above_truth=None if cost is None else sum(b > cost + MARGIN for b in bounds),
            coverage={arm: mean([c[arm] for c in coverage]) for arm in ("WT", "RP")} if coverage else None))
    return out


def _count(results, name, family, test):
    rows = results["scenarios"][name]["replicates"]
    return sum(bool(test(row[family])) for row in rows), len(rows)


def _ran(results, family="m1"):
    return all(row[family]["status"] not in ("NOT_RUN", "ERROR")
               for s in results["scenarios"].values() for row in s["replicates"])


def _deficit(r):
    return r["reading"] in DEFICITS


PREDICTIONS = (
    ("HB1", "On the hidden mixture (S02) the registered G6 evaluator never raises its composition rival and "
            "returns its pass token in at least 3 of 5 replicates.",
     lambda r: (_count(r, "S02_latent_mixture", "g6", lambda x: x["composition_rival"])[0] == 0
                and _count(r, "S02_latent_mixture", "g6", lambda x: x["status"] == "REPLICATED_SELECTIVITY")[0] >= 3)),
    ("HB2", "On the hidden mixture (S02) the cone method returns PASS in at least 3 of 5 replicates.",
     lambda r: _count(r, "S02_latent_mixture", "m1", lambda x: x["status"] == "PASS")[0] >= 3 if _ran(r) else None),
    ("HB3", "The selection bound never exceeds the true cost of selection by more than 0.02 in the hidden "
            "mixture (S02) or the opsin shift (S06), with true cones or with marker votes, and never reads "
            "either as needing most cones missing. It reads the uniform deficit (S01) and the new state (S03) "
            "that way in at least 4 of 5 replicates with true cones.",
     lambda r: (all(r["scenarios"][n]["summary"][f]["bound_above_truth"] == 0
                    and _count(r, n, f, lambda x: x["reading"] == "DEFICIT_SELECTION_NEEDS_MOST_CONES")[0] == 0
                    for n in ("S02_latent_mixture", "S06_opsin_subtypes") for f in ("oracle", "votes"))
                and all(_count(r, n, "oracle", lambda x: x["reading"] == "DEFICIT_SELECTION_NEEDS_MOST_CONES")[0] >= 4
                        for n in ("S01_uniform_deficit", "S03_new_state")))),
    ("HB4", "On the shift between opsin subtypes (S06) the G6 evaluator raises its composition rival in at least "
            "4 of 5 replicates and never returns its pass token.",
     lambda r: (_count(r, "S06_opsin_subtypes", "g6", lambda x: x["composition_rival"])[0] >= 4
                and _count(r, "S06_opsin_subtypes", "g6", lambda x: x["status"] == "REPLICATED_SELECTIVITY")[0] == 0)),
    ("HB5", "When the low-Gnat2 state also loses its identity markers (S05), marker votes give a pooled shift at "
            "least 0.4 log2 units closer to zero than the true tissue shift, in at least 4 of 5 replicates.",
     lambda r: _count(r, "S05_hidden_deficit", "votes", lambda x: "S" in x and x["S"]["mean"] -
                      r["scenarios"]["S05_hidden_deficit"]["truth"]["S_tissue"] >= 0.4)[0] >= 4),
    ("HB6", "A coordinated halving of the three cone genes (S11) is reported as a deficit by no pooled estimate, "
            "while the Gnat2 share of all UMIs falls by at least 0.5 log2 units with true cones in every replicate.",
     lambda r: (all(_count(r, "S11_global_suppression", f, _deficit)[0] == 0 for f in ("oracle", "votes"))
                and _count(r, "S11_global_suppression", "oracle", lambda x: "G" in x and x["G"]["mean"] <= -0.5)[0] == 5)),
    ("HB7", "With about eight cones per animal (S12) or two animals per arm (S13), no family returns a deficit "
            "or a refutation.",
     lambda r: all(_count(r, n, f, lambda x: x["reading"] in ("ABSTAIN", "INDETERMINATE", "NOT_RUN"))[0] == 5
                   for n in ("S12_few_cones", "S13_two_animals") for f in FAMILIES)),
    ("HB8", "The rod-vote veto keeps fewer than a quarter of the wild-type cones in every replicate of every "
            "scenario whose wild-type ambient load is the base one.",
     lambda r: all(_count(r, n, "veto", lambda x: x["coverage"]["WT"] < 0.25)[0] == 5
                   for n in r["scenarios"] if n not in ("S10_ambient_depth", "S12_few_cones"))),
    ("HB9", "Neither fragile cones (S07) nor an equal loss of every class (S09) is reported as a deficit by any "
            "family, and the pooled estimate of S09 with true cones stays within 0.15 of that of S00.",
     lambda r: (all(_count(r, n, f, _deficit)[0] == 0 for n in ("S07_fragile_cones", "S09_loss_hidden")
                    for f in FAMILIES)
                and abs(r["scenarios"]["S09_loss_hidden"]["summary"]["oracle"]["mean_S"]
                        - r["scenarios"]["S00_null"]["summary"]["oracle"]["mean_S"]) < 0.15)),
    ("HB10", "With shallower diseased libraries and more ambient RNA (S10), the pooled ratio with marker votes "
             "stays within 0.25 of zero and the Gnat2 share of all UMIs falls by at least 0.25 log2 units, each "
             "in at least 4 of 5 replicates.",
     lambda r: (_count(r, "S10_ambient_depth", "votes", lambda x: "S" in x and abs(x["S"]["mean"]) <= 0.25)[0] >= 4
                and _count(r, "S10_ambient_depth", "votes", lambda x: "G" in x and x["G"]["mean"] <= -0.25)[0] >= 4)),
    ("HB11", "Without empty droplets (S14) the cone method never returns PASS or REFUTED.",
     lambda r: _count(r, "S14_no_empties", "m1", lambda x: x["status"] in ("PASS", "REFUTED"))[0] == 0
     if _ran(r) else None),
    ("HB12", "Repressed identity markers with unchanged outcomes (S04) raise the marker flag and the "
             "cone-to-other flag with marker votes in every replicate, and no family reports a deficit.",
     lambda r: (_count(r, "S04_marker_repression", "votes",
                       lambda x: {"MARKER_SHIFT", "CONE_TO_OTHER_SHIFT"} <= set(x["flags"]))[0] == 5
                and all(_count(r, "S04_marker_repression", f, _deficit)[0] == 0 for f in FAMILIES))),
)


def specification(seed=SEED):
    """Everything fixed before a run. The sealed run is the one whose seed is SEED."""
    package = Path(__file__).parent
    return dict(
        id=ID, grade="F1", seed=seed, sealed=seed == SEED, replicates=REPLICATES, families=list(FAMILIES),
        development_seeds=list(DEVELOPMENT),
        note="Predictions were written after runs on the development seeds and before any run on the sealed "
             "seed. The cohorts of the sealed seed share no random stream with the development cohorts.",
        scenarios={name: dict(what=WHAT[name], ideal=IDEAL[name], truth=_round(sim.truth(s)), definition=asdict(s))
                   for name, s in sim.SCENARIOS.items()},
        scoring=dict(scores=_SCORES, otherwise=_DEFAULT, gates=_GATES),
        thresholds=dict(limits=methods.LIMITS, quality=methods.QC, animals_min=methods.ANIMALS_MIN,
                        selection_bound=dict(
                            cells_min=methods.states.CELLS_MIN, total_min=methods.states.TOTAL_MIN,
                            animals_min=methods.states.ANIMALS_MIN, effect_min=methods.states.EFFECT_MIN,
                            most=methods.states.MOST, shrink=methods.states.SHRINK, alpha=str(methods.states.ALPHA),
                            margin=MARGIN)),
        predictions=[dict(id=key, text=text) for key, text, _ in PREDICTIONS],
        code_sha256={name: hashlib.sha256((package / name).read_bytes()).hexdigest()
                     for name in ("controls.py", "methods.py", "permutation.py", "simulate.py", "states.py")})


def _task(args):
    seed, name, index, m1_root = args
    return name, index, replicate(sim.SCENARIOS[name], stream(seed, name, index), index, m1_root)


def run(directory=None, m1_root=None, workers=4, replicates=None, names=None):
    """Run the battery that the specification in `directory` describes. Deterministic for that file."""
    path = Path(directory or DATA / "stress") / "spec.json"
    if not path.is_file():
        raise SystemExit("no specification: write it before running")
    spec = json.loads(path.read_text(encoding="utf-8"))
    if spec["code_sha256"] != specification(spec["seed"])["code_sha256"]:
        raise SystemExit("the code changed after the specification was written")
    names = list(names or sim.SCENARIOS)
    replicates = replicates or spec["replicates"]
    tasks = [(spec["seed"], name, index, m1_root) for name in names for index in range(replicates)]
    rows = {name: [None] * replicates for name in names}
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            done = list(pool.map(_task, tasks))
    else:
        done = [_task(task) for task in tasks]
    for name, index, row in done:
        rows[name][index] = row
    commit = ""
    if m1_root:
        commit = subprocess.run(["git", "-C", str(m1_root), "rev-parse", "HEAD"],
                                capture_output=True, text=True).stdout.strip()
    results = dict(
        id=ID, grade="F1", spec_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), seed=spec["seed"],
        sealed=spec["seed"] == SEED, replicates=replicates, m1=dict(ran=m1_root is not None, commit=commit),
        scenarios={name: dict(ideal=IDEAL[name], truth=spec["scenarios"][name]["truth"], replicates=rows[name],
                              summary=summarise(rows[name], spec["scenarios"][name]["truth"], IDEAL[name]))
                   for name in names})
    if set(names) == set(sim.SCENARIOS) and replicates == REPLICATES:
        results["predictions"] = []
        for key, text, test in PREDICTIONS:
            held = test(results)
            results["predictions"].append(dict(
                id=key, text=text, outcome="NOT_EVALUABLE" if held is None else "HELD" if held else "FAILED"))
    return results


def write_specification(directory=None, seed=SEED):
    """Write the specification and return its digest."""
    path = Path(directory or DATA / "stress") / "spec.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(specification(seed), indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()
