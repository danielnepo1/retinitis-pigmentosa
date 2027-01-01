"""Estimators and adapters used by the Cycle 5 battery. Synthetic cohorts only, grade F1.

Three families are put on the same simulated libraries.

``pooled``      A pooled estimate per animal with the marker votes, quality floors and limits
                of the registered G4 plan, read from its manifest. Three ways of calling cones:
                ``votes`` on the raw counts, ``veto`` (no rod-vote UMI at all) and ``oracle``
                (the true cones, which no real analysis has).
``gate_six``    The repository's own G6 evaluator, called unchanged on a cohort written in its
                synthetic ``F1-`` scope. Counts are taken before ambient RNA is added, as if
                background handling were perfect.
``method_one``  The cone method of pull request 21, run in a separate process on its own tree.

Identity calls, quality control and the outcome-blind flags never read the six outcome
genes. One flag compares called cones with the cells called neither cone nor rod, which
stay when rods die. The per-cell selection bound does read the outcomes. They are analyses of
the outcome, made after the calls are fixed, and they select no cell.
"""

from copy import deepcopy
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy import sparse, stats

from . import ROOT, controls, states
from .simulate import CONE_OUTCOMES, CONE_PANEL, MITO, OUTCOMES, ROD_PANEL

G4 = json.loads((ROOT / "manifests/discovery/cycle4/g4_protocol.json").read_text(encoding="utf-8"))
PANEL, VOTES, QC, LIMITS = G4["markers"]["primary"], G4["votes"], G4["qc"], G4["limits"]
ANIMALS_MIN = 4
NAMED = tuple(dict.fromkeys(CONE_PANEL + ROD_PANEL + OUTCOMES + MITO))
F1_BASE = 5000


def classify(sample, rule):
    """Called cones of one library. Quality control and votes use no outcome gene."""
    index = {gene: i for i, gene in enumerate(sample.genes)}
    counts = dict(zip(NAMED, sample.cells[[index[g] for g in NAMED]].toarray()))
    total = np.asarray(sample.cells.sum(axis=0)).ravel()
    other = total - sum(counts[g] for g in OUTCOMES)
    detected = sample.cells.getnnz(axis=0) - sum((counts[g] > 0).astype(int) for g in OUTCOMES)
    mito = sum(counts[g] for g in MITO)
    qc = (detected >= QC["genes_min"]) & (other >= QC["umi_min"]) & \
        (mito <= float(Fraction(QC["mitochondrial_max"])) * other)
    truth = np.char.startswith(sample.label, "cone:")
    if rule == "oracle":
        called, rods = truth & qc, (sample.label == "rod") & qc
    else:
        votes = {kind: sum(np.any([counts[g] > 0 for g in group], axis=0).astype(int) for group in groups)
                 for kind, groups in PANEL.items()}
        called = qc & (votes["cone"] >= VOTES) & (votes["rod"] < VOTES)
        rods = qc & (votes["rod"] >= VOTES) & (votes["cone"] < VOTES)
        if rule == "veto":
            called &= sum(counts[g] for group in PANEL["rod"] for g in group) == 0
        elif rule != "votes":
            raise ValueError("rule must be 'votes', 'veto' or 'oracle'")
    return dict(called=called, rods=rods, counts=counts, total=total, other=other, qc=qc, truth=truth)


def _welch(case, control):
    a, b = np.asarray(case, float), np.asarray(control, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    error = math.sqrt(va + vb)
    freedom = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)) if error else len(a) + len(b) - 2
    half = float(stats.t.ppf(0.975, freedom)) * error
    mean = float(a.mean() - b.mean())
    return dict(mean=mean, low=mean - half, high=mean + half, width=2 * half)


def _exact(values):
    """Floats as fractions that sum to one, for the exact selection bound."""
    scaled = [round(v * 10**6) for v in values]
    scaled[int(np.argmax(scaled))] += 10**6 - sum(scaled)
    return [Fraction(s, 10**6) for s in scaled]


def _flags(rows):
    def arm_sum(key, arm):
        return sum(r[key] for r in rows if r["arm"] == arm)

    def shift(top, bottom):
        try:
            return math.log2((arm_sum(top, "RP") / arm_sum(bottom, "RP")) / (arm_sum(top, "WT") / arm_sum(bottom, "WT")))
        except (ZeroDivisionError, ValueError):
            return math.inf
    opsin = {arm: arm_sum("mw_only", arm) / max(1, arm_sum("cells", arm)) for arm in ("WT", "RP")}
    depth = {arm: float(np.median([r["depth"] for r in rows if r["arm"] == arm and r["cells"]] or [1.0]))
             for arm in ("WT", "RP")}
    checks = (
        ("CONE_TO_OTHER_SHIFT", abs(shift("cells", "neither")) > 1.0),
        ("MARKER_SHIFT", abs(shift("markers", "other")) > 0.5),
        ("OPSIN_SHIFT", abs(opsin["RP"] - opsin["WT"]) >= LIMITS["composition_shift_min"]),
        ("DEPTH_ASYMMETRY", abs(math.log2(depth["RP"] / depth["WT"])) > math.log2(1.5)),
    )
    measures = dict(cone_to_other_log2=shift("cells", "neither"), cone_share_log2=shift("cells", "qc"),
                    marker_log2=shift("markers", "other"),
                    opsin_mw_only=opsin, median_depth=depth, rod_vote_umi_log2=shift("rod_umi", "other"))
    return [name for name, raised in checks if raised], measures


def pooled(samples, rule):
    """Pooled cone estimate per animal, Welch interval between arms, flags and the per-cell reading."""
    rows = []
    for s in samples:
        v = classify(s, rule)
        called, counts = v["called"], v["counts"]
        g, c, p = (int(counts[name][called].sum()) for name in CONE_OUTCOMES)
        row = dict(
            animal=s.animal, arm=s.arm, cells=int(called.sum()), qc=int(v["qc"].sum()),
            neither=int((v["qc"] & ~called & ~v["rods"]).sum()),
            true_cones=int(v["truth"].sum()), hits=int((called & v["truth"]).sum()), g=g, c=c, p=p,
            total=int(v["total"][called].sum()), other=int(v["other"][called].sum()),
            markers=int(sum(counts[name][called].sum() for name in CONE_PANEL)),
            rod_umi=int(sum(counts[name][called].sum() for group in PANEL["rod"] for name in group)),
            mw_only=int(((counts["Opn1mw"] > 0) & (counts["Opn1sw"] == 0))[called].sum()),
            depth=float(np.median(v["total"][called])) if called.any() else 0.0,
            x=counts["Gnat2"][called], m=sum(counts[name][called] for name in CONE_OUTCOMES))
        row["ok"] = bool(row["cells"] >= QC["cells_min"] and row["total"] >= QC["pool_umi_min"]
                         and min(g, c, p) >= QC["each_target_min"])
        if row["ok"]:
            row["ratio"] = math.log2(g) - (math.log2(c) + math.log2(p)) / 2
            row["gnat2"] = math.log2(g / row["total"])
        rows.append(row)
    arms = ("WT", "RP")
    used = {arm: [r for r in rows if r["arm"] == arm and r["ok"]] for arm in arms}
    present = {arm: sum(r["arm"] == arm for r in rows) for arm in arms}
    ratio = lambda top, bottom, arm: sum(r[top] for r in rows if r["arm"] == arm) / max(
        1, sum(r[bottom] for r in rows if r["arm"] == arm))
    flags, measures = _flags(rows)
    out = dict(
        rule=rule, animals_used={arm: len(used[arm]) for arm in arms},
        coverage={arm: ratio("hits", "true_cones", arm) for arm in arms},
        false_rate={arm: 1 - ratio("hits", "cells", arm) if ratio("cells", "qc", arm) else 0.0 for arm in arms},
        cone_share={arm: ratio("cells", "qc", arm) for arm in arms},
        called={arm: sum(r["cells"] for r in rows if r["arm"] == arm) for arm in arms},
        flags=flags, measures=measures)
    if min(len(v) for v in used.values()) < ANIMALS_MIN:
        short = min(present.values()) < ANIMALS_MIN
        return out | dict(status="ABSTAIN", verdict="ABSTAIN", reading="ABSTAIN",
                          reasons=["FEWER_THAN_4_ANIMALS_PER_ARM" if short else "CLASS_COVERAGE"])
    s_shift = _welch([r["ratio"] for r in used["RP"]], [r["ratio"] for r in used["WT"]])
    g_shift = _welch([r["gnat2"] for r in used["RP"]], [r["gnat2"] for r in used["WT"]])
    if s_shift["high"] <= LIMITS["S_max"] and g_shift["high"] <= LIMITS["Gnat2_max"]:
        verdict = "DEFICIT"
    else:
        verdict = "NO_DEFICIT" if s_shift["low"] > LIMITS["S_max"] else "INDETERMINATE"
    kept = used["WT"] + used["RP"]
    state = states.cohort_test([dict(animal=r["animal"], arm=r["arm"], x=r["x"], m=r["m"]) for r in kept])
    reading = verdict if verdict != "DEFICIT" else {
        "SELECTION_NEEDS_MOST_CONES": "DEFICIT_SELECTION_NEEDS_MOST_CONES",
        "SELECTION_BOUND": "DEFICIT_SELECTION_BOUNDED", "NO_BOUND": "DEFICIT_NOT_ATTRIBUTED",
        "INSUFFICIENT": "DEFICIT_STATE_TEST_INSUFFICIENT"}[state["verdict"]]
    summary = {k: (str(v) if isinstance(v, Fraction) else v) for k, v in state.items() if k != "animals"}
    return out | dict(status="ESTIMATE", verdict=verdict, reading=reading, reasons=[], S=s_shift, G=g_shift,
                      state=summary, selection_loss_min=state["bound"]["RP"] if "bound" in state else None)


def gate_six(samples, number=0):
    """Score a synthetic cohort with the repository's G6 evaluator, unchanged, in its ``F1-`` scope."""
    from retina_discovery import c4_g6_external as g6, c4_prereg_bench as bench
    plan = json.loads((ROOT / "manifests/discovery/cycle4/g6_protocol.json").read_text(encoding="utf-8"))
    markers = sorted({g for rule in G4["markers"].values() for groups in rule.values() for group in groups for g in group})
    order = {"WT": 0, "RP": 1}
    animals, rows = [], []
    for s in sorted(samples, key=lambda s: (s.pair, order[s.arm])):
        index = {gene: i for i, gene in enumerate(s.genes)}
        number_of = 2 * s.pair + order[s.arm]
        key = f"A{number_of:04d}"
        counts = dict(zip(NAMED, s.clean[[index[g] for g in NAMED]].toarray()))
        total = np.asarray(s.clean.sum(axis=0)).ravel()
        other = total - sum(counts[g] for g in OUTCOMES)
        detected = s.clean.getnnz(axis=0) - sum((counts[g] > 0).astype(int) for g in OUTCOMES)
        qc = (detected >= QC["genes_min"]) & (other >= QC["umi_min"]) & \
            (sum(counts[g] for g in MITO) <= float(Fraction(QC["mitochondrial_max"])) * other)
        animals.append(dict(animal=key, litter=f"L{number_of:04d}", genotype="rd10" if s.arm == "RP" else "WT",
                            sex=s.sex, batch=f"B{s.pair // 2:04d}", pair=f"P{s.pair:04d}", called=int(len(qc)),
                            qc=int(qc.sum()), false_removal_ppm=10000, blank_residual_ppm=5000, bias_millilog2=50))
        identity = np.where(np.char.startswith(s.label, "cone:"), "cone", s.label)
        strata = {}
        for j in np.flatnonzero(qc):
            seen = tuple(g for g in markers if counts[g][j] > 0)
            row = strata.setdefault((identity[j], seen), dict(cells=0, other=0, outcomes=dict.fromkeys(OUTCOMES, 0)))
            row["cells"] += 1
            row["other"] += int(other[j])
            for g in OUTCOMES:
                row["outcomes"][g] += int(counts[g][j])
        rows += [dict(animal=key, cells=r["cells"], identity=str(kind), detected=list(seen), other_umi=r["other"],
                      outcomes=r["outcomes"]) for (kind, seen), r in sorted(strata.items())]
    raw = bench.encode(rows)
    name = f"F1-{F1_BASE + 2 * number}"
    meta = dict(id=name, project=f"F1-{F1_BASE + 2 * number + 1}", aliases=[], design=deepcopy(plan["design"]),
                attestations=list(plan["attestations"]), animals=animals, counts_sha256=bench.checksum(raw),
                resolution="stratum")
    register = bench.encode([meta])
    result = g6.run(register, bench.checksum(register), lambda digest: raw)
    brief = {rule: dict(S=r["S"], Gnat2=r["Gnat2"], S_bounds=r["median_bounds"]["S"],
                        Gnat2_bounds=r["median_bounds"]["Gnat2"]) for rule, r in result.get("rules", {}).items()}
    return dict(status=result["status"], reason=result.get("reason", ""), scope=result.get("scope", "F1"),
                composition_rival=result.get("composition_rival"), precision_passed=result.get("precision_passed"),
                rules=brief, register_id=name, background="counts before ambient RNA, as if handling were perfect")


_RUNNER = """
import json, sys
from pathlib import Path
from scipy import sparse
from retina_cone_m1 import confirm, model
work = Path(sys.argv[1])
index = json.loads((work / "index.json").read_text())
libraries = [model.Library(e["animal"], e["arm"], tuple(index["genes"]),
                           sparse.load_npz(work / (e["animal"] + "_cells.npz")).tocsc(),
                           sparse.load_npz(work / (e["animal"] + "_empty.npz")).tocsc()) for e in index["samples"]]
try:
    result = confirm.evaluate(libraries)
except Exception as error:
    result = dict(status="ERROR", reasons=[type(error).__name__ + ": " + str(error)[:200]])
print("C5-RESULT " + json.dumps(result, default=str))
"""


def method_one(samples, root):
    """Run the cone method of pull request 21 on its own tree, in a separate process."""
    root = Path(root).resolve()
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        for s in samples:
            sparse.save_npz(work / f"{s.animal}_cells.npz", s.cells.tocsc())
            sparse.save_npz(work / f"{s.animal}_empty.npz", s.empty.tocsc())
        (work / "index.json").write_text(json.dumps(dict(
            genes=list(samples[0].genes), samples=[dict(animal=s.animal, arm=s.arm) for s in samples])))
        env = dict(os.environ, PYTHONPATH=str(root), PYTHONDONTWRITEBYTECODE="1")
        done = subprocess.run([sys.executable, "-c", _RUNNER, str(work)], cwd=root, env=env,
                              capture_output=True, text=True)
    lines = [line for line in done.stdout.splitlines() if line.startswith("C5-RESULT ")]
    if not lines:
        return dict(status="ERROR", reasons=[done.stderr.strip().splitlines()[-1][:200] if done.stderr.strip() else "no output"])
    full = json.loads(lines[-1][len("C5-RESULT "):])
    third = full.get("H3") or {}
    listed = full.get("animals") or {}
    listed = listed.items() if isinstance(listed, dict) else enumerate(listed)
    cones = {str(key): {k: v for k, v in a.items() if isinstance(v, (int, float, str))}
             for key, a in listed if isinstance(a, dict)}
    return dict(status=full.get("status"), reasons=full.get("reasons", []), H1=(full.get("H1") or {}).get("verdict"),
                H2=(full.get("H2") or {}).get("verdict"), H3=third.get("verdict"), raw=third.get("raw"),
                corrected=third.get("corrected"), S_without_marker=third.get("S_without_marker"), animals=cones)
