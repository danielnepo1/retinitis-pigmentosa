"""C5-ARTIFACT/1. Does a fall of cone phototransduction transcripts in bulk retina outlast the fall of cone markers?

One fixed, exploratory reading (F2) of public whole-retina bulk tables. C5-STRESS/1 showed in simulation
that a pure change of cone fraction can pass for a change inside cones. Here each animal's cone
phototransduction signal is divided by its cone marker signal, both relative to the wild-type mean, and
the group difference of that ratio is tested by exact permutation with the animal as the unit.

The rules are in the committed plan, written before any value of a bulk table was read. Bulk data cannot
tell fewer cones from cones that each hold less of every cone transcript: a verdict of ARTIFACT means that
no fall beyond the fall of the cone markers was found, and nothing more. No gate changes here.
"""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb, isfinite
from pathlib import Path
import gzip
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np

from . import DATA, DOCS
from .within_cone import exact

ID = "C5-ARTIFACT/1"
PLAN = DATA / "artifact/plan.json"
REFERENCE = DATA / "artifact/reference.json"
RESULT = DATA / "artifact/result.json"
RELEASE = DATA / "artifact/release.json"
PAGE = DOCS / "ARTIFACT.md"
CLASSES = ("cone", "rod", "other")
VERDICTS = ("ARTIFACT", "SURVIVES", "INDETERMINATE")
SETS = ("cone_markers", "cone_outcome", "rod_markers", "rod_outcome", "other_signature")
MARKER = "!series_matrix_table_begin"
SHEET = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
LOG2 = "log2 values, read as 2 to the power of the value"


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


# The marker reference, from the wild-type animals of the pinned single-cell matrix.

def _shares(counts):
    total = sum(counts.values())
    return {key: (value / total if total else None) for key, value in counts.items()}


def reference(names, matrix, tags, spec):
    """Share of each listed gene's counts held by cones, rods and other cells in the wild-type animals."""
    from retina_discovery import single_cell as d03

    tags = np.asarray(tags)
    wild = np.isin(tags, spec["animals"])

    def row(gene):
        return matrix[names.index(gene)].toarray().ravel()

    label = d03.classify({gene: row(gene) for gene in d03.LABELS})
    masks = dict(cone=label["cone"] & wild, rod=label["rod"] & wild,
                 other=~(label["cone"] | label["rod"] | label["mixed"]) & wild, mixed=label["mixed"] & wild)
    library = np.asarray(matrix.sum(axis=0)).ravel()
    total = {key: int(library[mask].sum()) for key, mask in masks.items()}
    genes, absent = {}, []
    for gene in spec["genes"]:
        if names.count(gene) != 1:
            absent.append(gene)
            continue
        counts = row(gene)
        genes[gene] = dict(
            counts={key: int(counts[masks[key]].sum()) for key in CLASSES},
            by_animal={str(animal): _shares({key: int(counts[masks[key] & (tags == animal)].sum()) for key in CLASSES})
                       for animal in spec["animals"]})
        genes[gene]["share"] = _shares(genes[gene]["counts"])
    return dict(animals=list(spec["animals"]), cells={key: int(mask.sum()) for key, mask in masks.items()},
                counts=total, rna_share=_shares({key: total[key] for key in CLASSES}), genes=genes, absent=absent)


def kept(ref, genes, cls, minimum):
    """The genes of a list whose counts sit in one cell class by at least the stated share."""
    return [g for g in genes if g in ref["genes"] and (ref["genes"][g]["share"][cls] or 0) >= minimum]


def build_reference(path):
    """Write the reference from the pinned matrix. The read is the authenticated read of D03."""
    from retina_discovery import single_cell as d03
    from .within_cone import read

    spec = plan()
    genes = list(dict.fromkeys(g for names in spec["genes"].values() if isinstance(names, list) for g in names))
    names, matrix, tags = read(path)
    out = reference(names, matrix, tags, dict(animals=list(d03.GROUPS["WT"]), genes=genes))
    source = d03.sources()
    out.update(id=ID, series="GSE183206", matrix_sha256=source["matrix"]["sha256"],
               metadata_sha256=source["metadata"]["sha256"],
               classifier="retina_discovery.single_cell.classify, primary rule; cells called both rod and cone are left out")
    REFERENCE.write_text(json.dumps(_rounded(out), indent=1) + "\n", encoding="utf-8")
    return out


# Loaders. Each returns the requested columns, the values of the requested genes and the column totals.

def authentic(raw, pin):
    if len(raw) != pin["bytes"] or sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError(f"{pin['name']}: the bytes do not match the pin")
    return raw


def _text(raw):
    return (gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw).decode("utf-8", "replace")


def _clean(cell):
    return cell.strip().strip('"').strip()


def _number(cell):
    try:
        return float(cell)
    except ValueError:
        return float("nan")


def _places(head, names):
    absent = [n for n in names if n not in head]
    twice = [n for n in names if head.count(n) > 1]
    if absent or twice:
        raise ValueError(f"column not in the table or not unique: {absent + twice}")
    return [head.index(n) for n in names]


def _delimited(fmt, raw, columns, genes):
    rows = _text(raw).splitlines()
    head = [_clean(c) for c in rows[0].split(fmt["separator"])]
    key, *where = _places(head, [fmt["key"], *columns])
    wanted, values, total = set(genes), {}, np.zeros(len(columns))
    for line in rows[1:]:
        cells = line.split(fmt["separator"])
        if len(cells) <= max(key, *where):
            continue
        name = _clean(cells[key])
        if any(name.startswith(prefix) for prefix in fmt.get("drop_prefix", [])):
            continue
        row = np.array([_number(_clean(cells[i])) for i in where])
        total += np.nan_to_num(row)
        if name in wanted:
            values[name] = values.get(name, 0) + row
    return dict(columns=list(columns), values=values, total=total, scale="share of the column total")


def _string(cell, strings):
    value = cell.find(SHEET + "v")
    if cell.get("t") == "s":
        return strings[int(value.text)] if value is not None else ""
    if cell.get("t") == "inlineStr":
        return "".join(t.text or "" for t in cell.iter(SHEET + "t"))
    return value.text if value is not None and value.text is not None else ""


def _workbook(fmt, raw, columns, genes):
    """A sheet of an xlsx file, read by cell reference. A cell that is absent counts as zero."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            with archive.open("xl/sharedStrings.xml") as handle:
                for _, node in ET.iterparse(handle):
                    if node.tag == SHEET + "si":
                        strings.append("".join(t.text or "" for t in node.iter(SHEET + "t")))
                        node.clear()
        wanted, values, total, letters = set(genes), {}, np.zeros(len(columns)), None
        with archive.open(fmt["sheet"]) as handle:
            for _, node in ET.iterparse(handle):
                if node.tag != SHEET + "row":
                    continue
                cells = {}
                for cell in node.iter(SHEET + "c"):
                    found = re.match(r"[A-Z]+", cell.get("r") or "")
                    if not found:
                        raise ValueError("a cell of the sheet has no reference")
                    cells[found.group(0)] = cell
                if letters is None:
                    order = list(cells)
                    head = [_clean(_string(cells[letter], strings)) for letter in order]
                    key, *letters = [order[i] for i in _places(head, [fmt["key"], *columns])]
                elif key in cells:
                    name = _clean(_string(cells[key], strings))
                    row = np.array([_number(_string(cells[l], strings)) if l in cells else 0.0 for l in letters])
                    total += np.nan_to_num(row)
                    if name in wanted:
                        values[name] = values.get(name, 0) + row
                node.clear()
    return dict(columns=list(columns), values=values, total=total, scale="share of the column total")


def _series_matrix(fmt, raw, columns, genes):
    """The table of a GEO series matrix. Probe sets of one gene are averaged on the linear scale."""
    rows = iter(_text(raw).splitlines())
    if not any(line.startswith(MARKER) for line in rows):
        raise ValueError("the series matrix holds no table")
    where = _places([_clean(c) for c in next(rows).split("\t")], list(columns))
    probes = {probe: gene for gene in genes for probe in fmt["probesets"].get(gene, [])}
    found, top = {}, float("-inf")
    for line in rows:
        if line.startswith("!"):
            break
        cells = line.split("\t")
        if len(cells) <= max(where):
            continue
        row = np.array([_number(_clean(cells[i])) for i in where])
        if np.isfinite(row).any():
            top = max(top, float(np.nanmax(row)))
        if _clean(cells[0]) in probes:
            found.setdefault(probes[_clean(cells[0])], []).append(row)
    log = top <= 32  # RMA values are log2 and never reach 32. Linear intensities of an array do.
    values = {gene: np.mean([2.0 ** r if log else r for r in rows_], axis=0) for gene, rows_ in found.items()}
    return dict(columns=list(columns), values=values, total=None, scale=LOG2 if log else "linear values")


def load(fmt, raw, columns, genes):
    return dict(delimited=_delimited, xlsx=_workbook, series_matrix=_series_matrix)[fmt["kind"]](fmt, raw, columns, genes)


# The test.

def smallest(first, second):
    """The smallest two-sided p that a design can give."""
    return Fraction(2 if first == second else 1, comb(first + second, first))


def separated(first, second, alpha):
    return exact(first, second) <= max(alpha, smallest(len(first), len(second)))


def nnls3(a, b):
    """Least squares with no negative coefficient, by trying every set of free columns. For a few columns."""
    width = a.shape[1]
    best, error = np.zeros(width), float(b @ b)
    for size in range(1, width + 1):
        for free in combinations(range(width), size):
            solved = np.linalg.lstsq(a[:, free], b, rcond=None)[0]
            if (solved < 0).any():
                continue
            full = np.zeros(width)
            full[list(free)] = solved
            miss = float(((a @ full - b) ** 2).sum())
            if miss < error:
                best, error = full, miss
    return best


def deconvolve(ratios, shares, sets):
    """Relative abundance of cone, rod and other RNA in one sample, and what the outcome genes hold beyond it.

    Each signature gene is read as share-weighted sum of the three abundances, all relative to the
    wild-type mean. The residual is log2 of observed over expected for the cone outcome genes.
    """
    signature = dict(cone=sets["cone_markers"], rod=sets["rod_markers"], other=sets["other_signature"])
    usable = {key: [g for g in names if g in ratios and g in shares] for key, names in signature.items()}
    if not all(usable.values()):
        return None, None
    rows = [g for names in usable.values() for g in names]
    rho = nnls3(np.array([[shares[g][k] for k in CLASSES] for g in rows]), np.array([ratios[g] for g in rows]))
    outcome = [g for g in sets["cone_outcome"] if g in ratios and g in shares]
    residual = None
    if outcome:
        observed = float(np.mean([ratios[g] for g in outcome]))
        expected = float(np.mean([np.dot([shares[g][k] for k in CLASSES], rho) for g in outcome]))
        if observed > 0 and expected > 0:
            residual = float(np.log2(observed / expected))
    return dict(zip(CLASSES, map(float, rho))), residual


def verdict(fall, fall_separated, rest, rest_separated, fraction):
    """The fixed rule. fall: group difference before adjustment. rest: the same after dividing by the markers."""
    if not (fall < 0 and fall_separated):
        return "INDETERMINATE", "not_down", None
    remaining = rest / fall
    below = rest < 0 and rest_separated
    if below and remaining >= fraction:
        return "SURVIVES", "residual", remaining
    if not below and remaining < fraction:
        return "ARTIFACT", "explained", remaining
    return "INDETERMINATE", "partial" if below else "unresolved", remaining


def _index(ratios, names, minimum):
    """log2 of the mean, over the usable genes of a set, of expression relative to the wild-type mean."""
    used = [g for g in names if g in ratios]
    if len(used) < minimum:
        return None
    mean = np.mean([ratios[g] for g in used], axis=0)
    return np.log2(mean) if (mean > 0).all() else None


def _compare(values, controls, alpha):
    if values is None:
        return dict(delta=None, p=None, separated=None)
    control, case = values[:controls], values[controls:]
    p = exact(list(case), list(control))
    return dict(delta=float(case.mean() - control.mean()), p=str(p),
                separated=bool(p <= max(alpha, smallest(len(case), len(control)))))


def _reading(ratios, markers, outcome, controls, rule):
    alpha, fraction = Fraction(rule["alpha"]), float(Fraction(rule["fraction"]))
    c, p = (_index(ratios, names, rule["minimum_genes"]) for names in (markers, outcome))
    a = p - c if p is not None and c is not None else None
    compared = {key: _compare(values, controls, alpha) for key, values in (("P", p), ("C", c), ("A", a))}
    if a is None:
        short = [name for name, values in (("cone_markers", c), ("cone_outcome", p)) if values is None]
        return dict(P=p, C=c, A=a, compared=compared, verdict="INDETERMINATE", basis="infeasible", remaining=None,
                    why=f"fewer than {rule['minimum_genes']} usable genes, or a zero index, in: {', '.join(short)}")
    call, basis, remaining = verdict(compared["P"]["delta"], compared["P"]["separated"],
                                     compared["A"]["delta"], compared["A"]["separated"], fraction)
    return dict(P=p, C=c, A=a, compared=compared, verdict=call, basis=basis, remaining=remaining, why="")


def _brief(reading):
    return dict(verdict=reading["verdict"], basis=reading["basis"], delta_A=reading["compared"]["A"]["delta"],
                p_A=reading["compared"]["A"]["p"], fraction_remaining=reading["remaining"])


def contrast(table, spec, sets, rule, ref=None):
    """One model group against one control group of one table, by the fixed rule."""
    columns = table["columns"]
    order = [columns.index(c) for c in spec["control"] + spec["case"]]
    controls, alpha = len(spec["control"]), Fraction(rule["alpha"])
    scaled = table["total"] is not None
    ratios, per_gene = {}, {}
    genes = {key: dict(used=[], missing=[], below_floor=[], not_numeric=[]) for key in SETS}
    for key in SETS:
        for gene in sets[key]:
            if gene not in table["values"]:
                state, level = "missing", None
            else:
                level = (table["values"][gene] / table["total"] * 1e6 if scaled else table["values"][gene])[order]
                base = float(level[:controls].mean()) if np.isfinite(level).all() else None
                state = ("not_numeric" if base is None
                         else "below_floor" if base <= 0 or (scaled and base < rule["floor"]) else "used")
            genes[key][state].append(gene)
            per_gene[gene] = dict(set=key, state=state, control_mean=None, log2_ratio=None)
            if state == "used":
                ratios[gene] = level / base
                change = float(ratios[gene][controls:].mean())
                per_gene[gene].update(control_mean=base, log2_ratio=float(np.log2(change)) if change > 0 else None)

    main = _reading(ratios, sets["cone_markers"], sets["cone_outcome"], controls, rule)
    identity = sets["identity_markers"]
    moved = sets["cone_outcome"] + [g for g in sets["cone_markers"] if g not in identity]
    without = [dict(left_out=gene, **_brief(_reading(ratios, [g for g in sets["cone_markers"] if g != gene],
                                                      sets["cone_outcome"], controls, rule)))
               for gene in sets["cone_markers"]]
    rod, rod_out = (_index(ratios, sets[key], rule["minimum_genes"]) for key in ("rod_markers", "rod_outcome"))

    def minus(first, second):
        return first - second if first is not None and second is not None else None

    rho, share, residual = [None] * len(order), [None] * len(order), [None] * len(order)
    if ref is not None:
        shares = {g: v["share"] for g, v in ref["genes"].items() if None not in v["share"].values()}
        for i in range(len(order)):
            rho[i], residual[i] = deconvolve({g: float(v[i]) for g, v in ratios.items()}, shares, sets)
            if rho[i] is not None:
                weight = sum(ref["rna_share"][k] * rho[i][k] for k in CLASSES)
                share[i] = ref["rna_share"]["cone"] * rho[i]["cone"] / weight if weight > 0 else None
    estimated = all(r is not None for r in residual)
    by_nnls = _compare(np.array(residual) if estimated else None, controls, alpha)
    shown = main["compared"]

    def at(values, i):
        return float(values[i]) if values is not None else None

    return dict(
        name=spec["name"], tier=spec.get("tier"), age=spec.get("age"), stage_source=spec.get("stage_source"),
        n=dict(case=len(spec["case"]), control=controls),
        smallest_p=str(smallest(len(spec["case"]), controls)),
        threshold=str(max(alpha, smallest(len(spec["case"]), controls))),
        verdict=main["verdict"], basis=main["basis"], why=main["why"], fraction_remaining=main["remaining"],
        delta={key: shown[key]["delta"] for key in "PCA"}, p={key: shown[key]["p"] for key in "PCA"},
        separated={key: shown[key]["separated"] for key in "PCA"},
        genes=genes, per_gene=per_gene,
        per_animal=[dict(column=columns[j], group="control" if i < controls else "case",
                         P=at(main["P"], i), C=at(main["C"], i), A=at(main["A"], i),
                         cone_relative=float(2.0 ** main["C"][i]) if main["C"] is not None else None,
                         rod_markers=at(rod, i), rod_outcome=at(rod_out, i),
                         rho=rho[i], cone_rna_share=share[i], nnls_residual=residual[i])
                    for i, j in enumerate(order)],
        sensitivity=dict(
            identity_markers=dict(markers=identity, outcome=moved,
                                  **_brief(_reading(ratios, identity, moved, controls, rule))),
            leave_one_marker_out=without, stable=all(s["verdict"] == main["verdict"] for s in without)),
        controls=dict(
            rod_markers=_compare(rod, controls, alpha), rod_outcome=_compare(rod_out, controls, alpha),
            rod_outcome_over_rod_markers=_compare(minus(rod_out, rod), controls, alpha),
            rod_outcome_over_cone_markers=_compare(minus(rod_out, main["C"]), controls, alpha),
            cone_markers_over_rod_markers=_compare(minus(main["C"], rod), controls, alpha)),
        nnls=dict(by_nnls, estimated=estimated,
                  agrees=(None if not estimated or shown["A"]["delta"] is None else
                          bool((by_nnls["delta"] < 0) == (shown["A"]["delta"] < 0)
                               and by_nnls["separated"] == shown["A"]["separated"]))))


def analyze(spec, ref, tables, released=()):
    """Every contrast of every dataset that is not held. A held dataset is read only after its release."""
    datasets, summary = [], dict.fromkeys(VERDICTS, 0)
    summary["held"] = 0
    for dataset in spec["datasets"]:
        free = dataset["id"] in released
        if dataset["held"] and not free:
            summary["held"] += 1
            datasets.append(dict(id=dataset["id"], status="HELD", why="Held for the owner's decision. Not read."))
            continue
        table = tables[dataset["id"]]
        done = [contrast(table, one, spec["genes"], spec["rule"], ref) for one in dataset["contrasts"]]
        for one in done:
            summary[one["verdict"]] += 1
        shared = {one["verdict"] for one in done}
        datasets.append(dict(id=dataset["id"], status="RUN", released=dataset["held"] and free,
                             verdict=shared.pop() if len(shared) == 1 else "INDETERMINATE",
                             basis="every contrast" if len(shared) == 0 else "contrasts_disagree",
                             scale=table["scale"], contrasts=done))
    return dict(id=ID, grade="F2, exploratory", datasets=datasets, summary=summary,
                by_dataset={d["id"]: d.get("verdict", d["status"]) for d in datasets})


# The page and the run.

def _rounded(value):
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_rounded(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), 6) + 0.0 if isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    return value


def _cell(value):
    if value is None or (isinstance(value, float) and not isfinite(value)):
        return "not estimated"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return f"{value:+.3f}" if isinstance(value, float) else str(value)


def _plain(value):
    return "not estimated" if value is None else f"{value:.4f}"


def markdown(spec, result):
    """The reading copy of a result. Every number comes from the result."""
    lines = [
        "# C5-ARTIFACT/1 · does the fall of cone transcripts in bulk retina outlast the fall of cone markers?",
        "",
        f"**{result['grade']}.** A retrospective reading of public tables collected by others. It promotes no "
        "evidence and changes no gate: G4, G6 and D02 stay as they were, and D03 stays F2.",
        "",
        "Each animal's cone phototransduction signal is divided by its cone marker signal, both relative to the "
        "wild-type mean of the same table. P is the phototransduction index, C the marker index and A = P − C, "
        "all in log2. A group difference counts as separated when its exact two-sided permutation p is at or "
        "below the threshold of the design.",
        "",
        "## Verdict per contrast",
        "",
        "| Dataset | Contrast | n model, control | Stage tier | Δ P | Δ C | Δ A | p of A | Threshold | Fraction remaining | Verdict | Basis | Identity-only markers | Stable without each marker |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    held = []
    for dataset in result["datasets"]:
        if dataset["status"] == "HELD":
            held.append(dataset["id"])
            lines.append(f"| {dataset['id']} | not read | | | | | | | | | HELD | {dataset['why']} | | |")
            continue
        for one in dataset["contrasts"]:
            side = one["sensitivity"]
            lines.append(
                f"| {dataset['id']} | {one['name']} | {one['n']['case']}, {one['n']['control']} | {_cell(one['tier'])} "
                f"| {_cell(one['delta']['P'])} | {_cell(one['delta']['C'])} | {_cell(one['delta']['A'])} "
                f"| {_cell(one['p']['A'])} | {one['threshold']} | {_cell(one['fraction_remaining'])} "
                f"| **{one['verdict']}** | {one['basis']} | {side['identity_markers']['verdict']} "
                f"({side['identity_markers']['basis']}) | {_cell(side['stable'])} |")
    total = result["summary"]
    lines += ["", f"Contrasts: {total['ARTIFACT']} ARTIFACT, {total['SURVIVES']} SURVIVES, "
                  f"{total['INDETERMINATE']} INDETERMINATE. Datasets held and not read: {total['held']}.", ""]
    lines += ["## Verdict per dataset", "",
              "A dataset takes the verdict that all its contrasts share. If they differ it is INDETERMINATE "
              "(contrasts_disagree).", "", "| Dataset | Verdict | Basis | Verdicts of its contrasts |", "|---|---|---|---|"]
    for dataset in result["datasets"]:
        if dataset["status"] == "HELD":
            lines.append(f"| {dataset['id']} | HELD | not read | |")
        else:
            lines.append(f"| {dataset['id']} | **{dataset['verdict']}** | {dataset['basis']} | "
                         + "; ".join(f"{one['name']}: {one['verdict']} ({one['basis']})" for one in dataset["contrasts"]) + " |")
    lines.append("")
    freed = [dataset["id"] for dataset in result["datasets"] if dataset.get("released")]
    if freed:
        lines += [f"Held in the plan and read after the owner's release: {', '.join(freed)}.", ""]
    lines += ["## What each verdict means", ""]
    lines += [f"- {text}" for text in spec.get("verdict_meaning", [])]
    lines += ["", "## What this reading cannot say", ""]
    lines += [f"- {text}" for text in spec.get("limits", [])]
    for dataset in result["datasets"]:
        if dataset["status"] == "HELD":
            continue
        for one in dataset["contrasts"]:
            lines += ["", f"## {dataset['id']} · {one['name']}", "",
                      f"Values: {dataset['scale']}. Stage source: {_cell(one['stage_source'])}, sampled at "
                      f"{_cell(one['age'])}. Smallest p of the design: {one['smallest_p']}."]
            if one["why"]:
                lines += ["", f"Not feasible: {one['why']}."]
            lines += ["", "| Animal column | Group | P | C | A | Cone markers relative to wild type | "
                          "Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |",
                      "|---|---|---|---|---|---|---|---|---|---|"]
            for animal in one["per_animal"]:
                lines.append(
                    f"| {animal['column']} | {animal['group']} | {_cell(animal['P'])} | {_cell(animal['C'])} "
                    f"| {_cell(animal['A'])} | {_plain(animal['cone_relative'])} | {_plain(animal['cone_rna_share'])} "
                    f"| {_cell(animal['rod_markers'])} | {_cell(animal['rod_outcome'])} | {_cell(animal['nnls_residual'])} |")
            lines += ["", "| Reading | Δ (log2) | p | Separated |", "|---|---|---|---|"]
            rows = [("Cone phototransduction, P", one["delta"]["P"], one["p"]["P"], one["separated"]["P"]),
                    ("Cone markers, C", one["delta"]["C"], one["p"]["C"], one["separated"]["C"]),
                    ("Adjusted, A = P − C", one["delta"]["A"], one["p"]["A"], one["separated"]["A"])]
            rows += [(label, one["controls"][key]["delta"], one["controls"][key]["p"], one["controls"][key]["separated"])
                     for key, label in (("rod_markers", "Rod markers"), ("rod_outcome", "Rod phototransduction"),
                                        ("rod_outcome_over_rod_markers", "Rod phototransduction over rod markers"),
                                        ("rod_outcome_over_cone_markers", "Rod phototransduction over cone markers"),
                                        ("cone_markers_over_rod_markers", "Cone markers over rod markers"))]
            rows.append(("Cone phototransduction beyond the NNLS mixture", one["nnls"]["delta"], one["nnls"]["p"],
                         one["nnls"]["separated"]))
            lines += [f"| {label} | {_cell(delta)} | {_cell(p)} | {_cell(apart)} |" for label, delta, p, apart in rows]
            side = one["sensitivity"]
            lines += ["", f"Identity-only markers ({', '.join(side['identity_markers']['markers'])}): "
                          f"Δ A {_cell(side['identity_markers']['delta_A'])}, p {_cell(side['identity_markers']['p_A'])}, "
                          f"{side['identity_markers']['verdict']} ({side['identity_markers']['basis']}). "
                          "Without each marker in turn: "
                          + "; ".join(f"{s['left_out']} {_cell(s['delta_A'])} {s['verdict']}"
                                      for s in side["leave_one_marker_out"]) + ".",
                      "", "| Gene | Set | State | Wild-type mean | log2 model over wild type |", "|---|---|---|---|---|"]
            lines += [f"| {gene} | {row['set']} | {row['state']} | {_plain(row['control_mean'])} | {_cell(row['log2_ratio'])} |"
                      for gene, row in one["per_gene"].items()]
    if held:
        lines += ["", "## Held", "", f"{', '.join(held)}: registered in the plan with pinned table and contrasts, "
                                     "and not read. The same code runs on it if the owner releases it."]
    lines += ["", "## Records", "",
              "- Plan, written before any bulk value was read: `manifests/cycle5/artifact/plan.json`",
              "- Marker reference from the wild-type animals of GSE183206: `manifests/cycle5/artifact/reference.json`",
              "- Screen and reasons for exclusion: `manifests/cycle5/artifact/screen.json`, `SCREEN.csv`",
              "- Result: `manifests/cycle5/artifact/result.json`", ""]
    return "\n".join(lines)


def main(folder):
    """Run the plan on tables kept under folder/<dataset id>/<file name>. Bytes are checked before parsing.

    A held dataset is read only when the owner's release names it. The release is a file of its own,
    so the plan is never edited.
    """
    spec, folder = plan(), Path(folder)
    if sha256(REFERENCE.read_bytes()).hexdigest() != spec["reference"]["sha256"]:
        raise ValueError("the reference is not the one of the plan")
    ref = json.loads(REFERENCE.read_text(encoding="utf-8"))
    released = json.loads(RELEASE.read_text(encoding="utf-8"))["released"] if RELEASE.exists() else []
    genes = list(dict.fromkeys(g for key in SETS for g in spec["genes"][key]))
    tables = {}
    for dataset in spec["datasets"]:
        if dataset["held"] and dataset["id"] not in released:
            continue
        raw = authentic((folder / dataset["id"] / dataset["table"]["name"]).read_bytes(), dataset["table"])
        columns = list(dict.fromkeys(c for one in dataset["contrasts"] for c in one["control"] + one["case"]))
        tables[dataset["id"]] = load(dataset["format"], raw, columns, genes)
    result = _rounded(dict(analyze(spec, ref, tables, released), plan_sha256=sha256(PLAN.read_bytes()).hexdigest(),
                           reference_sha256=spec["reference"]["sha256"],
                           tables={d["id"]: d["table"]["sha256"] for d in spec["datasets"] if d["id"] in tables}))
    RESULT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    PAGE.write_text(markdown(spec, result), encoding="utf-8")
    return result


if __name__ == "__main__":
    if sys.argv[1] == "reference":
        print(build_reference(sys.argv[2])["cells"])
    else:
        print(main(sys.argv[1])["summary"])
