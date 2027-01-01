"""C5-WITHIN/1. One fixed, exploratory reading of the public matrix GSE183206 (F2).

It splits the rd10 contrast of six phototransduction transcripts in cones into a part within
identity strata and a part due to the mix of strata. The rules are in the committed plan, which
was written before the matrix was opened. No outcome gene takes part in choosing a cell.
"""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import sys

import numpy as np

from . import DATA, DOCS

ID = "C5-WITHIN/1"
PLAN = DATA / "within_cone/plan.json"
RESULT = DATA / "within_cone/result.json"
PAGE = DOCS / "WITHIN_CONE.md"
GROUPS = {"rd10": ("1", "2"), "WT": ("3", "4")}
ANIMALS = ("1", "2", "3", "4")
STRATA = ("retained", "single")
MEASURED = ("outcome_primary", "outcome_cone_specific", "outcome_rod_shared", "ambient_control")
ZERO = 1e-9  # A within part smaller than this is rounding of equal means, and counts as zero.


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def strata(genes, qc, plan):
    """Cells are chosen by identity markers and rod labels only."""
    first, second = plan["sets"]["identity"]
    rod = sum((genes[g] > 0).astype(int) for g in plan["sets"]["rod_labels"]) >= 2
    candidate = qc & (genes[first] > 0) & ~rod
    return dict(candidate=candidate, retained=candidate & (genes[second] > 0),
                single=candidate & ~(genes[second] > 0))


def score(counts, background):
    return np.log1p(1e4 * np.asarray(counts).sum(axis=0) / background)


def decompose(shares_a, means_a, shares_b, means_b):
    """Kitagawa. `a` is the reference. total = within + composition."""
    within = sum((shares_a[s] + shares_b[s]) / 2 * (means_b[s] - means_a[s]) for s in STRATA)
    composition = sum((means_a[s] + means_b[s]) / 2 * (shares_b[s] - shares_a[s]) for s in STRATA)
    total = sum(shares_b[s] * means_b[s] - shares_a[s] * means_a[s] for s in STRATA)
    return dict(total=total, within=within, composition=composition)


def exact(first, second):
    """Two-sided exact permutation p of the difference of means."""
    values = [*first, *second]
    observed = abs(np.mean(first) - np.mean(second))
    splits = list(combinations(range(len(values)), len(first)))
    hits = 0
    for chosen in splits:
        rest = [values[i] for i in range(len(values)) if i not in chosen]
        hits += abs(np.mean([values[i] for i in chosen]) - np.mean(rest)) >= observed - 1e-12
    return Fraction(int(hits), len(splits))


def _compare(values):
    a, b = ([values[k] for k in GROUPS[g]] for g in ("rd10", "WT"))
    if None in a + b:
        return dict(estimated=False)
    return dict(estimated=True, rd10=a, WT=b, difference=float(np.mean(a) - np.mean(b)),
                lower=bool(max(a) < min(b)), higher=bool(min(a) > max(b)), p=str(exact(a, b)))


def _split(shares, means):
    if any(means[s][a] is None for s in STRATA for a in ANIMALS):
        return dict(estimated=False)

    def side(ids):
        return ({s: float(np.mean([shares[a][s] for a in ids])) for s in STRATA},
                {s: float(np.mean([means[s][a] for a in ids])) for s in STRATA})

    pairs = [dict(rd10=r, WT=w, **decompose(*side((w,)), *side((r,))))
             for r in GROUPS["rd10"] for w in GROUPS["WT"]]
    return dict(estimated=True, **decompose(*side(GROUPS["WT"]), *side(GROUPS["rd10"])), pairs=pairs)


def verdict(result):
    first = result["comparisons"]["outcome_primary"]["retained"]
    cone = result["comparisons"]["outcome_cone_specific"]["retained"]
    parts = result["decomposition"]["outcome_primary"]
    if not (first["estimated"] and cone["estimated"] and parts["estimated"]):
        return "INFEASIBLE"
    if first["higher"] or cone["higher"] or parts["within"] >= -ZERO:
        return "NOT_CONSISTENT"
    if first["lower"] and cone["lower"] and abs(parts["within"]) > abs(parts["composition"]):
        return "CONSISTENT"
    return "INDETERMINATE"


def _rounded(value):
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_rounded(v) for v in value]
    return round(value, 4) if isinstance(value, float) else value


def analyze(names, matrix, tags, plan):
    sets = plan["sets"]
    wanted = sorted({g for key in sets for g in sets[key]})
    absent = [g for g in wanted if names.count(g) != 1]
    if absent:
        raise ValueError("Absent or ambiguous gene: " + ", ".join(absent))
    row = {g: matrix[names.index(g)].toarray().ravel() for g in wanted}
    measured = sorted(set(sets["outcome_primary"]) | set(sets["ambient_control"]))
    out = np.stack([row[g] for g in measured])
    lib = np.asarray(matrix.sum(axis=0, dtype=np.int64)).ravel()
    background = lib - out.sum(axis=0, dtype=np.int64)
    detected = np.diff(matrix.indptr) - np.count_nonzero(out, axis=0)
    mt = np.array([n.lower().startswith("mt-") for n in names])
    mito = np.asarray(matrix[mt].sum(axis=0, dtype=np.int64)).ravel() / np.maximum(1, background)
    qc = (detected >= plan["qc"]["min_detected"]) & (mito <= plan["qc"]["max_mito"])
    masks = strata(row, qc, plan)
    tags = np.asarray(tags).astype(int).astype(str)

    cells, shares = {}, {}
    for a in ANIMALS:
        part = tags == a
        cells[a] = dict(total=int(part.sum()), qc=int((part & qc).sum()),
                        **{k: int((masks[k] & part).sum()) for k in ("candidate", *STRATA)})
        n = max(1, cells[a]["candidate"])
        shares[a] = dict(candidate_of_qc=cells[a]["candidate"] / max(1, cells[a]["qc"]),
                         **{s: cells[a][s] / n for s in STRATA})

    def means(values):
        return {s: {a: float(values[masks[s] & (tags == a)].mean())
                    if cells[a][s] >= plan["min_cells"] else None for a in ANIMALS} for s in STRATA}

    safe = np.maximum(1, background)
    scores = {key: means(score(np.stack([row[g] for g in sets[key]]), safe)) for key in MEASURED}
    genes = {g: means(score(row[g][None, :], safe)) for g in measured}
    result = dict(
        id=ID, cells=cells, shares=shares, scores=scores, genes=genes,
        comparisons={key: {s: _compare(scores[key][s]) for s in STRATA} for key in MEASURED},
        decomposition={key: _split(shares, scores[key]) for key in MEASURED})
    result["ambient_flag"] = result["comparisons"]["ambient_control"]["retained"].get("lower")
    result["verdict"] = verdict(result)
    return _rounded(result)


def read(path, meta=None):
    """The authenticated read of D03, keeping every row. Bytes are checked before decoding."""
    from io import BytesIO
    from pathlib import Path

    import h5py
    from scipy.sparse import csc_matrix

    from retina_discovery import single_cell as d03
    from scripts.phase5_ext.rna_matrices import qc_counts

    src = d03.sources()
    meta = meta or Path(path).with_name(src["metadata"]["url"].split("/")[-1])
    d03.metadata(d03._bytes(meta, src["metadata"]))
    with h5py.File(BytesIO(d03._bytes(path, src["matrix"])), "r") as handle:
        if (list(handle.attrs["library_ids"]) != [b"rd10_1_M", b"rd10_2_F", b"wt_3_M", b"wt_4_F"]
                or list(handle.attrs["condition"]) != [b"rd", b"rd", b"wt", b"wt"]):
            raise ValueError("Matrix library order mismatch")
        m = handle["matrix"]
        names = list(m["features/name"].asstr()[:])
        tags = d03.animals(m["barcodes"].asstr()[:])
        if tuple(m["shape"][:]) != d03.SIZE or d03.SIZE != (len(names), len(tags)):
            raise ValueError("Matrix size mismatch")
        matrix = csc_matrix(tuple(m[key][:] for key in ("data", "indices", "indptr")), shape=d03.SIZE)
        matrix.sort_indices()
        qc_counts(matrix)
    return names, matrix, tags


def _cell(value):
    return "not estimated" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)


def markdown(plan, result):
    flag = {True: "raised", False: "not raised", None: "not estimated"}[result["ambient_flag"]]
    short = [f"{s} in animal {a} ({result['cells'][a][s]} cells)"
             for s in STRATA for a in ANIMALS if result["cells"][a][s] < plan["min_cells"]]
    out = [f"# Within-cone reading of GSE183206 (`{result['id']}`)", "",
           f"Grade: {plan['grade']}", "",
           "Animals 1 and 2 are rd10, 3 and 4 are wild type, all at postnatal day 21. With four animals",
           "the smallest possible two-sided p is 1/3. Nothing on this page is statistically significant.", "",
           f"**Verdict by the rule fixed in the plan: {result['verdict']}.** Ambient flag: {flag}.",
           *([f"Not estimated, for fewer than {plan['min_cells']} cells: {'; '.join(short)}."] if short else []), "",
           "## Hypothesis", "", plan["hypothesis"], "",
           "## Rules, fixed before the matrix was opened", "",
           *[f"- {k.capitalize()}: {v}." for k, v in plan["selection"].items()],
           f"- Score: {plan['score']}", f"- Animal level: {plan['animal_level']}",
           f"- Split: {plan['decomposition']}",
           *[f"- {k}: {v}" for k, v in plan["decision"].items()],
           *[f"- Set `{k}`: {', '.join(v)}." for k, v in plan["sets"].items()], "",
           "## Cells per animal", "",
           "| Animal | Total | QC | Candidate | Retained | Single | Candidate of QC | Retained of candidate |",
           "|---|---|---|---|---|---|---|---|"]
    for a in ANIMALS:
        c, s = result["cells"][a], result["shares"][a]
        out.append(f"| {a} | {c['total']} | {c['qc']} | {c['candidate']} | {c['retained']} | {c['single']} "
                   f"| {_cell(s['candidate_of_qc'])} | {_cell(s['retained'])} |")
    out += ["", "## Animal means by set and stratum", "",
            "| Set | Stratum | rd10 1 | rd10 2 | WT 3 | WT 4 | rd10 minus WT | rd10 both below | rd10 both above | Exact p |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for key in MEASURED:
        for s in STRATA:
            v, c = result["scores"][key][s], result["comparisons"][key][s]
            out.append(f"| {key} | {s} | " + " | ".join(_cell(v[a]) for a in ANIMALS)
                       + f" | {_cell(c.get('difference'))} | {_cell(c.get('lower'))} "
                         f"| {_cell(c.get('higher'))} | {_cell(c.get('p'))} |")
    out += ["", "## Split of the contrast", "",
            "| Set | Compared | Total | Within | Composition |", "|---|---|---|---|---|"]
    for key in MEASURED:
        d = result["decomposition"][key]
        if not d["estimated"]:
            out.append(f"| {key} | genotypes | not estimated | not estimated | not estimated |")
            continue
        out.append(f"| {key} | genotypes | {_cell(d['total'])} | {_cell(d['within'])} | {_cell(d['composition'])} |")
        out += [f"| {key} | rd10 {p['rd10']} against WT {p['WT']} | {_cell(p['total'])} | {_cell(p['within'])} "
                f"| {_cell(p['composition'])} |" for p in d["pairs"]]
    out += ["", "## Each gene", "", "| Gene | Stratum | rd10 1 | rd10 2 | WT 3 | WT 4 |", "|---|---|---|---|---|---|"]
    for g, by in result["genes"].items():
        out += [f"| {g} | {s} | " + " | ".join(_cell(by[s][a]) for a in ANIMALS) + " |" for s in STRATA]
    out += ["", "## What was already known", "", *[f"- {x}" for x in plan["already_exposed"]], "",
            "## Limits", "", *[f"- {x}" for x in plan["limits"]], "",
            "## How to check", "",
            "`python3 -m retina_cycle5.within_cone <path to GSE183206_aggr_filtered_counts_matrix.h5>` rewrites",
            "the result and this page. The path must be outside the repository, with the GEO series matrix",
            f"beside it. Matrix sha256 `{result['matrix_sha256']}`. Plan sha256 `{result['plan_sha256']}`.", ""]
    return "\n".join(out)


def main(path):
    names, matrix, tags = read(path)
    result = analyze(names, matrix, tags, plan())
    result.update(plan_sha256=sha256(PLAN.read_bytes()).hexdigest(),
                  matrix_sha256=plan()["source"]["matrix_sha256"])
    RESULT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    PAGE.write_text(markdown(plan(), result), encoding="utf-8")
    return result


if __name__ == "__main__":
    print(main(sys.argv[1])["verdict"])
