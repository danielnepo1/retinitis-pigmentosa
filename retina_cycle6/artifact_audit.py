"""Whole retina: the check of C5-ARTIFACT/1 (C6-AUDIT/1) and its exact test done again (C6-REFIT/1, part A).

Written from manifests/cycle5/artifact/plan.json. The tables are read by loaders written here, and
no function of retina_cycle5 is imported. The held series is never requested: custody refuses it.

Three readings of every contrast:
  R0  the recorded procedure: indices from the observed controls, then permuted;
  R1  the whole procedure run again for every assignment (control means, gene states, indices);
  R2  every gene divided by its mean over all samples of the contrast, which no relabelling changes.
"""

from fractions import Fraction
from itertools import combinations
from math import comb, log2
from pathlib import Path
from xml.etree import ElementTree
import gzip
import io
import json
import zipfile

from . import RESULTS, ROOT, custody
from .util import row, tally, write_json

PLAN = ROOT / "manifests/cycle5/artifact/plan.json"
RECORD = ROOT / "manifests/cycle5/artifact/result.json"
OUT = RESULTS / "C6-ARTIFACT-AUDIT-1.json"
REFIT = RESULTS / "C6-REFIT-1A.json"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ORIGIN, HERE = "retina_cycle5/artifact.py", "retina_cycle6/artifact_audit.py"
TIE = 1e-12


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def _table(rows, key, columns, drop):
    """Rows with the same symbol added; column totals over every kept row. None marks a value that is not a number."""
    genes, totals = {}, dict.fromkeys(columns, 0.0)
    for cells in rows:
        symbol = cells.get(key)
        if symbol is None or any(str(symbol).startswith(p) for p in drop):
            continue
        read = {c: number(cells.get(c)) for c in columns}
        held = genes.setdefault(str(symbol), dict.fromkeys(columns, 0.0))
        for c in columns:
            if read[c] is None or held[c] is None:
                held[c] = None
            else:
                held[c] += read[c]
                totals[c] += read[c]
    return genes, totals


def delimited(raw, form, columns):
    text = (gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw).decode("utf-8", "replace")
    lines = text.splitlines()
    header = lines[0].split(form["separator"])
    rows = (dict(zip(header, line.split(form["separator"]))) for line in lines[1:] if line)
    return _table(rows, form["key"], columns, form.get("drop_prefix", [])) + ("count_like",)


def workbook(raw, form, columns):
    with zipfile.ZipFile(io.BytesIO(raw)) as book:
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            for _, node in ElementTree.iterparse(book.open("xl/sharedStrings.xml")):
                if node.tag == NS + "si":
                    strings.append("".join(t.text or "" for t in node.iter(NS + "t")))
                    node.clear()

        def rows():
            header = None
            for _, node in ElementTree.iterparse(book.open(form["sheet"])):
                if node.tag != NS + "row":
                    continue
                cells = {}
                for cell in node.findall(NS + "c"):
                    letters = "".join(ch for ch in cell.get("r") if ch.isalpha())
                    value, kind = cell.find(NS + "v"), cell.get("t")
                    if kind == "s":
                        cells[letters] = strings[int(value.text)]
                    elif kind == "inlineStr":
                        cells[letters] = "".join(t.text or "" for t in cell.iter(NS + "t"))
                    else:
                        cells[letters] = None if value is None else value.text
                node.clear()
                if header is None:
                    header = {}
                    for letters, name in cells.items():
                        header.setdefault(name, letters)  # the first column of a repeated name
                    continue
                yield {name: cells.get(letters) for name, letters in header.items()}
        return _table(rows(), form["key"], columns, []) + ("count_like",)


def series_matrix(raw, form, columns, all_columns, scale="all_rows"):
    """Probe sets of an array. Log2 when the largest value of the requested columns is at most 32.

    The plan does not say over which rows the largest value is taken. The record took every row of the
    matrix (`all_rows`); `listed` takes the listed probe sets only, and is kept as a sensitivity.
    """
    lines = gzip.decompress(raw).decode("utf-8", "replace").splitlines()
    start = lines.index("!series_matrix_table_begin")
    header = [h.strip('"') for h in lines[start + 1].split("\t")]
    wanted = {probe for probes in form["probesets"].values() for probe in probes}
    held, top_listed, top_all = {}, float("-inf"), float("-inf")
    for line in lines[start + 2:]:
        if line.startswith("!series_matrix_table_end"):
            break
        fields = line.split("\t")
        probe, cells = fields[0].strip('"'), dict(zip(header[1:], fields[1:]))
        found = [number(cells.get(c)) for c in all_columns]
        top_all = max([top_all] + [v for v in found if v is not None])
        if probe in wanted:
            held[probe] = {c: number(cells.get(c)) for c in all_columns}
            top_listed = max([top_listed] + [v for v in held[probe].values() if v is not None])
    logged = (top_all if scale == "all_rows" else top_listed) <= 32
    genes = {}
    for gene, probes in form["probesets"].items():
        present = [held[p] for p in probes if p in held]
        if not present:
            continue
        genes[gene] = {}
        for c in columns:
            found = [p[c] for p in present]
            genes[gene][c] = None if any(v is None for v in found) else sum(2.0 ** v if logged else v for v in found) / len(found)
    return genes, None, "array", dict(largest_of_listed_probe_sets=top_listed, largest_of_all_rows=top_all, read_as_log2=logged,
                                      scale_rule=scale, both_rules_agree=(top_all <= 32) == (top_listed <= 32))


def load(folder, dataset, reg, scale="all_rows"):
    """The sample columns of one pinned table. Custody applies to the path and to the URL."""
    raw = custody.open_pinned(Path(folder) / dataset["id"] / dataset["table"]["name"], dataset["table"]["url"], reg)
    columns = sorted({c for one in dataset["contrasts"] for c in one["case"] + one["control"]})
    form, note = dataset["format"], {}
    if form["kind"] == "series_matrix":
        genes, totals, kind, note = series_matrix(raw, form, columns, columns, scale)
    elif form["kind"] == "xlsx":
        genes, totals, kind = workbook(raw, form, columns)
    else:
        genes, totals, kind = delimited(raw, form, columns)
    return dict(genes=genes, totals=totals, kind=kind, note=note)


def levels(table, genes, columns):
    """Per gene and column: counts per million of the column total for a count-like table, the value itself for an array."""
    out = {}
    for gene in genes:
        cells = table["genes"].get(gene)
        if cells is None:
            out[gene] = "missing"
        elif any(cells[c] is None for c in columns):
            out[gene] = "not_numeric"
        elif table["kind"] == "count_like":
            out[gene] = [cells[c] * 1e6 / table["totals"][c] for c in columns]
        else:
            out[gene] = [cells[c] for c in columns]
    return out


def indices(level, sets, control, floor, scaled, minimum, pooled=False):
    """Index of every sample for every set, with the state of every gene. `control` holds positions of the controls."""
    n = len(next(v for v in level.values() if isinstance(v, list)))
    reference = range(n) if pooled else control
    states, ratios = {}, {}
    for gene, found in level.items():
        if not isinstance(found, list):
            states[gene] = found
            continue
        base = sum(found[i] for i in reference) / len(reference)
        if base <= 0 or (scaled and base < floor):
            states[gene] = "below_floor"
            continue
        states[gene], ratios[gene] = "used", [v / base for v in found]
    out = {}
    for name, genes in sets.items():
        usable = [g for g in genes if states[g] == "used"]
        if len(usable) < minimum:
            out[name] = None
            continue
        means = [sum(ratios[g][i] for g in usable) / len(usable) for i in range(n)]
        out[name] = None if min(means) <= 0 else [log2(m) for m in means]
    return out, states


def _delta(index, case, control):
    return sum(index[i] for i in case) / len(case) - sum(index[i] for i in control) / len(control)


def _three(level, sets, case, control, rule, scaled, pooled=False):
    """Delta of P, C and A for one assignment, or None where an index cannot be computed."""
    index, states = indices(level, sets, control, rule["floor"], scaled, rule["minimum_genes"], pooled)
    p, c = index["outcome"], index["markers"]
    a = None if p is None or c is None else [x - y for x, y in zip(p, c)]
    return {k: None if v is None else _delta(v, case, control) for k, v in (("P", p), ("C", c), ("A", a))}, \
        dict(P=p, C=c, A=a), states


def _share(values, observed):
    """Absolute-value rule: compute tolerant (1e-12) and exact rational counts separately."""
    obs_abs = abs(observed)
    obs_rat = abs(Fraction(observed))
    hits_tol = sum(v is None or abs(v) >= obs_abs - TIE for v in values)
    hits_exact = sum(v is None or abs(Fraction(v)) >= obs_rat for v in values)
    near = sum(v is not None and abs(Fraction(v)) != obs_rat and abs(abs(v) - obs_abs) <= 1e-9 for v in values)
    return Fraction(hits_tol, len(values)), near, Fraction(hits_exact, len(values))


def decide(delta, separated, fraction):
    """The verdict rule of C5-ARTIFACT/1, unchanged."""
    if delta["P"] is None or delta["C"] is None:
        return "INDETERMINATE", "infeasible", None
    if not (delta["P"] < 0 and separated["P"]):
        return "INDETERMINATE", "not_down", None
    remaining = delta["A"] / delta["P"]
    below = delta["A"] < 0 and separated["A"]
    if below and remaining >= fraction:
        return "SURVIVES", "residual", remaining
    if not below and remaining < fraction:
        return "ARTIFACT", "explained", remaining
    return "INDETERMINATE", "partial" if below else "unresolved", remaining


def read_contrast(table, one, sets, rule, fixed_threshold=None):
    """R0, R1 and R2 for one contrast and one choice of marker and outcome sets."""
    columns = one["control"] + one["case"]
    control, case = list(range(len(one["control"]))), list(range(len(one["control"]), len(columns)))
    level = levels(table, sorted({g for genes in sets.values() for g in genes}), columns)
    scaled, n, k = table["kind"] == "count_like", len(columns), len(case)
    smallest = Fraction(2 if len(case) == len(control) else 1, comb(n, k))
    threshold = fixed_threshold or max(Fraction(rule["alpha"]), smallest)
    fraction = float(Fraction(rule["fraction"]))
    observed, index, states = _three(level, sets, case, control, rule, scaled)
    pooled_observed, pooled_index, pooled_states = _three(level, sets, case, control, rule, scaled, pooled=True)
    frozen, refit, pooled, changed_states = {k_: [] for k_ in "PCA"}, {k_: [] for k_ in "PCA"}, {k_: [] for k_ in "PCA"}, 0
    for chosen in combinations(range(n), k):
        rest = [i for i in range(n) if i not in chosen]
        for key in "PCA":
            frozen[key].append(None if index[key] is None else _delta(index[key], chosen, rest))
            pooled[key].append(None if pooled_index[key] is None else _delta(pooled_index[key], chosen, rest))
        again, _, new_states = _three(level, sets, list(chosen), rest, rule, scaled)
        changed_states += new_states != states
        for key in "PCA":
            refit[key].append(again[key])
    out = dict(n=dict(case=len(case), control=len(control)), assignments=comb(n, k), smallest_p=smallest, threshold=threshold,
               states=states, assignments_with_other_gene_states=changed_states)
    for name, values, delta in (("R0_recorded", frozen, observed), ("R1_refit", refit, observed), ("R2_pooled", pooled, pooled_observed)):
        if any(delta[key] is None for key in "PCA"):
            out[name] = dict(delta=delta, p=None, separated=None, verdict="INDETERMINATE", basis="infeasible", fraction_remaining=None)
            continue
        ps = {key: _share(values[key], delta[key]) for key in "PCA"}
        separated = {key: ps[key][0] <= threshold for key in "PCA"}
        verdict, basis, remaining = decide(delta, separated, fraction)
        out[name] = dict(delta=delta, p={key: ps[key][0] for key in "PCA"},
                         p_exact={key: ps[key][2] for key in "PCA"},
                         rounding_disagreement={key: ps[key][0] != ps[key][2] for key in "PCA"},
                         near_ties={key: ps[key][1] for key in "PCA"},
                         separated=separated, verdict=verdict, basis=basis, fraction_remaining=remaining,
                         undefined_assignments={key: sum(v is None for v in values[key]) for key in "PCA"})
    out["per_gene"] = {g: dict(state=states[g], control_mean=None if not isinstance(level[g], list) else
                               sum(level[g][i] for i in control) / len(control),
                               log2_ratio=None if states[g] != "used" or sum(level[g][i] for i in case) <= 0 else
                               log2((sum(level[g][i] for i in case) / len(case)) / (sum(level[g][i] for i in control) / len(control))))
                       for g in level}
    return out


def sets_of(spec, reading):
    genes = spec["genes"]
    if reading == "main":
        return dict(markers=genes["cone_markers"], outcome=genes["cone_outcome"])
    return dict(markers=genes["identity_markers"],
                outcome=genes["cone_outcome"] + [g for g in genes["cone_markers"] if g not in genes["identity_markers"]])


def run(folder, scale="all_rows"):
    """Every open contrast under the main and the identity-only reading, with R0, R1 and R2."""
    spec, reg, out = plan(), custody.register(), []
    for dataset in spec["datasets"]:
        if dataset["held"]:
            out.append(dict(dataset=dataset["id"], held=True, read="nothing: held for the owner, refused by custody"))
            continue
        if scale != "all_rows" and dataset["format"]["kind"] != "series_matrix":
            continue
        table = load(folder, dataset, reg, scale)
        for one in dataset["contrasts"]:
            found = dict(dataset=dataset["id"], contrast=one["name"], kind=table["kind"], format_note=table["note"])
            for reading in ("main", "identity_only"):
                found[reading] = read_contrast(table, one, sets_of(spec, reading), spec["rule"])
                found[reading + "_threshold_1_20"] = {
                    k: v for k, v in read_contrast(table, one, sets_of(spec, reading), spec["rule"], Fraction(1, 20)).items()
                    if k in ("R0_recorded", "R1_refit", "R2_pooled", "threshold")}
            out.append(found)
    return out


def audit(folder):
    """C6-AUDIT/1 rows for C5-ARTIFACT/1 and the C6-REFIT/1 part A table."""
    record, found = json.loads(RECORD.read_text(encoding="utf-8")), run(folder)
    rows, target, changes = [], "C5-ARTIFACT/1", []
    kw = dict(level="A", inputs="5 pinned tables", origin=ORIGIN, audit=HERE)
    mine = {(f["dataset"], f["contrast"]): f for f in found if not f.get("held")}
    for dataset in record["datasets"]:
        for old in dataset.get("contrasts") or []:
            new = mine.get((dataset["id"], old["name"]))
            if new is None:
                continue
            label, main, r0 = f"{dataset['id']} {old['name']}", new["main"], new["main"]["R0_recorded"]
            rows.append(row(target, f"{label}: n case, control", [old["n"]["case"], old["n"]["control"]],
                            [main["n"]["case"], main["n"]["control"]], "exact", **kw))
            rows.append(row(target, f"{label}: smallest p", old["smallest_p"], main["smallest_p"], "fraction", **kw))
            rows.append(row(target, f"{label}: threshold", old["threshold"], main["threshold"], "fraction", **kw))
            for key in "PCA":
                rows.append(row(target, f"{label}: delta {key}", old["delta"][key], r0["delta"][key], unit="log2", **kw))
                p_row = row(target, f"{label}: p {key}", old["p"][key], r0["p"][key], "fraction", unit="exact p", **kw,
                            note="" if not r0["near_ties"][key] else f"{r0['near_ties'][key]} near ties")
                if r0.get("rounding_disagreement", {}).get(key):
                    p_row["classification"] = "INDETERMINATE_BY_ROUNDING"
                    p_row["note"] = f"tolerant p={r0['p'][key]} differs from exact rational p={r0['p_exact'][key]}"
                rows.append(p_row)
                rows.append(row(target, f"{label}: separated {key}", old["separated"][key], r0["separated"][key], "exact", **kw))
            rows.append(row(target, f"{label}: fraction remaining", old["fraction_remaining"], r0["fraction_remaining"], **kw))
            rows.append(row(target, f"{label}: verdict", old["verdict"], r0["verdict"], "exact", **kw))
            rows.append(row(target, f"{label}: basis", old["basis"], r0["basis"], "exact", **kw))
            for gene, cell in old["per_gene"].items():
                if gene not in main["per_gene"]:
                    continue
                now = main["per_gene"][gene]
                rows.append(row(target, f"{label}: {gene} state", cell["state"], now["state"], "exact", **kw))
                if cell["state"] == "used":
                    rows.append(row(target, f"{label}: {gene} control mean", cell["control_mean"], now["control_mean"], **kw))
                    rows.append(row(target, f"{label}: {gene} log2 ratio", cell["log2_ratio"], now["log2_ratio"], unit="log2", **kw))
            side = (old.get("sensitivity") or {}).get("identity_markers") or {}
            s0 = new["identity_only"]["R0_recorded"]
            for key in "PCA":
                if key in (side.get("delta") or {}):
                    rows.append(row(target, f"{label}: identity-only delta {key}", side["delta"][key], s0["delta"][key], unit="log2", **kw))
                if key in (side.get("p") or {}):
                    sp_row = row(target, f"{label}: identity-only p {key}", side["p"][key], s0["p"][key], "fraction", **kw)
                    if s0.get("rounding_disagreement", {}).get(key):
                        sp_row["classification"] = "INDETERMINATE_BY_ROUNDING"
                        sp_row["note"] = f"tolerant p={s0['p'][key]} differs from exact rational p={s0['p_exact'][key]}"
                    rows.append(sp_row)
            for key in ("verdict", "basis"):
                if key in side:
                    rows.append(row(target, f"{label}: identity-only {key}", side[key], s0[key], "exact", **kw))
            for reading in ("main", "identity_only"):
                recorded = old if reading == "main" else side
                one = new[reading]
                changes.append(dict(
                    dataset=dataset["id"], contrast=old["name"], reading=reading, n=one["n"], threshold=one["threshold"],
                    recorded_verdict=recorded.get("verdict"), recorded_basis=recorded.get("basis"),
                    **{f"{name}_{field}": one[name][field] for name in ("R0_recorded", "R1_refit", "R2_pooled")
                       for field in ("delta", "p", "verdict", "basis", "fraction_remaining")},
                    assignments_with_other_gene_states=one["assignments_with_other_gene_states"],
                    verdict_changes_under_refit=one["R1_refit"]["verdict"] != recorded.get("verdict"),
                    basis_changes_under_refit=one["R1_refit"]["basis"] != recorded.get("basis"),
                    verdict_changes_under_pooled_reference=one["R2_pooled"]["verdict"] != recorded.get("verdict"),
                    p_changes_under_refit={k: one["R1_refit"]["p"][k] != one["R0_recorded"]["p"][k] for k in "PCA"}
                    if one["R1_refit"]["p"] else None,
                    threshold_1_20={name: dict(verdict=new[reading + "_threshold_1_20"][name]["verdict"],
                                               basis=new[reading + "_threshold_1_20"][name]["basis"])
                                    for name in ("R0_recorded", "R1_refit", "R2_pooled")}))
    count = lambda reading, name: {v: sum(c[f"{name}_verdict"] == v for c in changes if c["reading"] == reading)
                                   for v in ("ARTIFACT", "SURVIVES", "INDETERMINATE")}
    summary = {reading: dict(recorded={v: sum(c["recorded_verdict"] == v for c in changes if c["reading"] == reading)
                                       for v in ("ARTIFACT", "SURVIVES", "INDETERMINATE")},
                             **{name: count(reading, name) for name in ("R0_recorded", "R1_refit", "R2_pooled")},
                             threshold_1_20={name: {v: sum(c["threshold_1_20"][name]["verdict"] == v for c in changes if c["reading"] == reading)
                                                    for v in ("ARTIFACT", "SURVIVES", "INDETERMINATE")}
                                             for name in ("R0_recorded", "R1_refit", "R2_pooled")})
               for reading in ("main", "identity_only")}
    write_json(OUT, dict(id="C6-AUDIT/1", target=target, level="A", grade="F2 (of the record checked)", knew_the_results=True,
                         name="internal computational check, not an independent review", tally=tally(rows),
                         rows_compared=len(rows), rows=[r for r in rows if r["classification"] != "MATCH"],
                         held=[f for f in found if f.get("held")],
                         attempts=[dict(run=1, mismatches=74, cause="All in GSE3249. The audit took the largest value over the listed "
                                        "probe sets (5.05) and read the array as log2; the record took it over every row (116.39) and "
                                        "read it as linear, as its own note says. The plan text allows both readings. The audit now "
                                        "follows the record's reading and keeps the other as a sensitivity in C6-REFIT/1."),
                                   dict(run=2, mismatches="see tally")],
                         format_notes={f["dataset"]: f["format_note"] for f in found if f.get("format_note")}))
    other = [dict(dataset=f["dataset"], contrast=f["contrast"], format_note=f["format_note"],
                  **{reading: {name: dict(delta=f[reading][name]["delta"], p=f[reading][name]["p"], verdict=f[reading][name]["verdict"],
                                          basis=f[reading][name]["basis"]) for name in ("R0_recorded", "R1_refit", "R2_pooled")}
                     for reading in ("main", "identity_only")}) for f in run(folder, scale="listed") if not f.get("held")]
    write_json(REFIT, dict(id="C6-REFIT/1", part="A", grade="F2, exploratory correction", target=target, summary=summary,
                           array_scale_sensitivity=dict(
                               what="GSE3249 read as log2, which is what the format rule gives when the largest value is taken over "
                                    "the listed probe sets only (5.05) and not over every row of the matrix (116.39). The record "
                                    "took every row and read the values as linear. Post hoc sensitivity of the audit.",
                               contrasts=other),
                           any_verdict_changes_under_refit=any(c["verdict_changes_under_refit"] for c in changes),
                           any_verdict_changes_under_pooled_reference=any(c["verdict_changes_under_pooled_reference"] for c in changes),
                           contrasts=changes,
                           reading="R1 is the exact permutation test of the registered procedure. R0 is what the record computed. "
                                   "The recorded verdicts stay as recorded; a difference is a correction under this identifier."))
    return dict(rows=rows, tally=tally(rows), summary=summary, changes=changes)
