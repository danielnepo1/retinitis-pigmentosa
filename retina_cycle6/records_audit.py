"""C6-AUDIT/1 for the records whose inputs by unit are not in the repository: D01, D03-E4, C5-WITHIN/1, P23H, Mueller.

Each check states the level it reaches. Level C combines recorded aggregates again and cannot see an
error made before the aggregate was stored. Level D is a documentary reading.
"""

from fractions import Fraction
from math import comb
import json

from . import RESULTS, ROOT, exact
from .util import row, tally, write_json

OUT = RESULTS / "C6-RECORDS-AUDIT-1.json"
HERE = "retina_cycle6/records_audit.py"


def _json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def d01():
    """Level C: the stored prediction and observation combined again."""
    path = "manifests/discovery/result.json"
    r, rows = _json(path), []
    kw = dict(level="C", inputs=path, origin="retina_discovery", audit=HERE, unit="log2")
    rows.append(row("D01", "absolute error of the prediction", r["error"], abs(r["observed"] - r["prediction"]), **kw))
    rows.append(row("D01", "absolute error of the zero prediction", r["reference_error"], abs(r["observed"]), **kw))
    rows.append(row("D01", "gain over the zero prediction", r["gain"], abs(r["observed"]) - abs(r["observed"] - r["prediction"]), **kw))
    rows.append(row("D01", "verdict", r["verdict"], "REFUTED" if abs(r["observed"] - r["prediction"]) > abs(r["observed"]) else "NOT_REFUTED_BY_THIS_CHECK",
                    "exact", **dict(kw, unit=""), note="The prediction misses by more than a prediction of no change. "
                    "The registered rule is not reimplemented; REFUTED is limited to the tested comparison."))
    return rows, dict(prediction=r["prediction"], observed=r["observed"], error=r["error"], reference_error=r["reference_error"],
                      not_recomputed="The values by library are computed in memory from external inputs and are not stored: "
                                     "the prediction and the observation themselves are not recomputed (level C).")


def d03():
    """Level C: the eight selections and the four mixed-call pairs of D03-E4, from the stored contrasts by gene."""
    path, replay = "manifests/discovery/cycle3/subsets.json", "docs/discovery/observatory/audit/replay/analysis.json"
    record, edges, rows, table = _json(path), _json(replay)["d03"]["mixed_edges"], [], []
    kw = dict(level="C", inputs=path, origin="retina_discovery", audit=HERE, unit="log2")
    by_added = {}
    for one in record["rows"]:
        label = "+".join(one["added"]) or "shared cone calls only"
        g, c, p = (one["cone"]["genes"][k] for k in ("Gnat2", "Cnga3", "Pde6c"))
        by_added[frozenset(one["added"])] = (g, c, p)
        rows.append(row("D03-E4", f"{label}: S = G - (C + P)/2", one["cone"]["S"], g - (c + p) / 2, **kw))
        rows.append(row("D03-E4", f"{label}: cone shift = mean of G, C, P", one["cone"]["delta"], (g + c + p) / 3, **kw))
        rows.append(row("D03-E4", f"{label}: rod shift minus cone shift", one["rod_minus_cone"],
                        record["fixed_rod_delta"] - (g + c + p) / 3, **kw))
        low, high = sorted((g - p, g - c))
        crossing = None if (g - p) == (g - c) else (g - p) / ((g - p) - (g - c))
        table.append(dict(selection=label, cells_rd10=one["cone"]["retained"]["rd10"], cells_WT=one["cone"]["retained"]["WT"],
                          G=g, C=c, P=p, S=g - (c + p) / 2, G_minus_C=g - c, G_minus_P=g - p, C_minus_P=c - p,
                          S_w_range=[low, high], S_w_below_zero_for_every_w=high < 0,
                          w_at_zero=crossing if crossing is not None and 0 <= crossing <= 1 else None))
    for edge in edges:
        before, after = by_added[frozenset(edge["background"])], by_added[frozenset(edge["background"] + ["mixed"])]
        label = "mixed calls added to " + ("+".join(edge["background"]) or "shared cone calls")
        rows.append(row("D03-E4", f"{label}: C - P before", edge["CP_before"], before[1] - before[2], **dict(kw, inputs=replay)))
        rows.append(row("D03-E4", f"{label}: C - P after", edge["CP_after"], after[1] - after[2], **dict(kw, inputs=replay)))
        dgc, dgp = (after[0] - after[1]) - (before[0] - before[1]), (after[0] - after[2]) - (before[0] - before[2])
        rows.append(row("D03-E4", f"{label}: change of G - C", edge["delta_GC"], dgc, **dict(kw, inputs=replay)))
        rows.append(row("D03-E4", f"{label}: change of G - P", edge["delta_GP"], dgp, **dict(kw, inputs=replay)))
        rows.append(row("D03-E4", f"{label}: weight of Cnga3 at which the change of S(w) is zero", edge["cnga3_weight_at_zero"],
                        -dgp / (dgc - dgp), **dict(kw, inputs=replay, unit="weight")))
        recorded_sign_change = (edge["CP_before"] > 0) != (edge["CP_after"] > 0)
        rows.append(row("D03-E4", f"{label}: sign of C - P changes", recorded_sign_change,
                        (before[1] - before[2] > 0) != (after[1] - after[2] > 0),
                        "exact", **dict(kw, inputs=replay, unit="")))
    return rows, dict(selections=table, every_selection_has_S_below_zero=all(t["S"] < 0 for t in table),
                      every_selection_has_S_w_below_zero_for_every_w=all(t["S_w_below_zero_for_every_w"] for t in table),
                      mice=4, libraries=4, reading="Eight overlapping selections of the same four mice are not eight replicates. "
                      "A relative RNA contrast is not an activity of GNAT2.")


def within():
    """Level B: the cells per animal held by the frozen record, against the registered minimum."""
    plan, record = _json("manifests/cycle5/within_cone/plan.json"), _json("manifests/cycle5/within_cone/result.json")
    kw = dict(level="B", inputs="manifests/cycle5/within_cone/result.json", origin="retina_cycle5/within_cone.py", audit=HERE)
    retained = {animal: cells["retained"] for animal, cells in record["cells"].items()}
    minimum = 20  # the registered minimum of cells per animal; the plan is searched for it below
    if 20 not in list(_walk(plan)):
        raise ValueError("the registered minimum of 20 cells is not in the plan")
    rows = [row("C5-WITHIN/1", "cells with both identity markers, animals 1 to 4", [83, 32, 35, 8],
                [retained[a] for a in sorted(retained)], "exact", **kw, note="expected values are those of the owner's mandate"),
            row("C5-WITHIN/1", "animals below the minimum of 20 cells", 1, sum(v < minimum for v in retained.values()), "exact", **kw),
            row("C5-WITHIN/1", "verdict", record["verdict"], "INFEASIBLE" if min(retained.values()) < minimum else "FEASIBLE", "exact", **kw),
            row("C5-WITHIN/1", "assignments of four animals, two against two", 6, comb(4, 2), "exact", **kw),
            row("C5-WITHIN/1", "smallest two-sided p, two against two", "1/3", exact.smallest_two_sided(2, 2), "fraction", **kw)]
    for animal, cells in record["cells"].items():
        rows.append(row("C5-WITHIN/1", f"animal {animal}: candidate = retained + single", cells["candidate"],
                        cells["retained"] + cells["single"], "exact", **kw))
    return rows, dict(retained=retained, minimum=minimum, reading="More cells of the same animal add no unit: with two animals "
                      "in each group no result can go below 1/3, whatever the number of cells.")


def _walk(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)
    else:
        yield node


def p23h():
    """Level C: the assignment counts of the P23H design from its recorded litters. The execution itself is blocked."""
    readme = (ROOT / "docs/cycle5/README.md").read_text(encoding="utf-8")
    kw = dict(level="C", inputs="docs/cycle5/README.md (section 2); docs/muller_repurposing/PROTOCOL-v1.0.md (litters)",
              origin="pull request 17 (not on main)", audit=HERE)
    designs = (("unstratified, eight animals", [(8, 4)], 70, "1/35"), ("unstratified, without Het_5", [(7, 3)], 35, "2/35"),
               ("by litter, eight animals", [(3, 1), (5, 3)], 30, "1/15"), ("by litter, without Het_5", [(3, 1), (4, 2)], 18, "1/9"))
    rows = []
    for label, strata, count, smallest in designs:
        found = exact.stratified_count(strata)
        rows.append(row("PRJNA707351 P23H", f"{label}: assignments", count, found, "exact", **kw))
        rows.append(row("PRJNA707351 P23H", f"{label}: smallest two-sided p", smallest, min(Fraction(1), Fraction(2, found)), "fraction", **kw))
        rows.append(row("PRJNA707351 P23H", f"{label}: the recorded table shows this p", True, f"| {smallest} |" in readme, "exact", **kw))
    rows.append(dict(rows[0], quantity="execution of the registered analysis", recorded="BLOCKED_BY_ACCESS", recomputed=None,
                     classification="NOT_RECOMPUTED", level="D", difference=None,
                     note="No execution receipt is in the repository and the inputs are private. Nothing of this project was opened."))
    return rows, dict(status="BLOCKED_BY_ACCESS", attainable={d[0]: d[3] for d in designs},
                      reading="With the litters as strata the smallest p is 1/15 (1/9 without Het_5): the design cannot reach 1/20.")


def muller():
    """Level D: the numbers of the Mueller report are in its text. No machine record and no input is on main."""
    text = (ROOT / "docs/muller_repurposing/REPORT-v1.0.md").read_text(encoding="utf-8")
    rows = []
    for label, token in (("animals", "8"), ("cells of the main analysis", "608"), ("depth variation", "10.51"),
                         ("residual correlation", "0.7857"), ("verdict", "INDETERMINATE"),
                         ("approved candidates after the regulatory filter", "Viable approved candidates: 0")):
        rows.append(dict(target="Mueller repurposing (PR 22)", quantity=label, unit="", recorded=token,
                         recomputed="present in the report" if token in text else "not found in the report", difference=None,
                         tolerance="documentary", level="D", inputs="docs/muller_repurposing/REPORT-v1.0.md",
                         origin="not in the repository", audit=HERE,
                         classification="NOT_RECOMPUTED" if token in text else "MISMATCH",
                         note="Documentary reading. The inputs are private and no machine-readable result is on main."))
    return rows, dict(status="BLOCKED_BY_ACCESS", level="D",
                      reading="The report reads HTTP 404 from the Drugs@FDA interface as no approved registration and gives no "
                              "query result for EMA or ANVISA in its body. That statement is not verified here.")


def audit():
    out, rows = dict(id="C6-AUDIT/1", knew_the_results=True, name="internal computational check, not an independent review"), []
    for name, function in (("D01", d01), ("D03-E4", d03), ("C5-WITHIN/1", within), ("PRJNA707351 P23H", p23h), ("Mueller", muller)):
        found, detail = function()
        rows += found
        out[name] = dict(detail, tally=tally(found))
    out["tally"] = tally(rows)
    write_json(OUT, dict(out, rows=[r for r in rows if r["classification"] != "MATCH"], rows_compared=len(rows)))
    return dict(out, rows=rows)
