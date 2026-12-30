"""Independent offline checks of D02, D03-E4, D04, citations and proposed graphs."""

import csv
from fractions import Fraction as F
from graphlib import TopologicalSorter
from hashlib import sha256
from itertools import combinations, product
import json
from math import log2
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/discovery/cycle3"
ADDITIONS = ("unassigned", "mixed", "rod")
FULL = frozenset(ADDITIONS)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def frozen(name, digest):
    raw = (DATA / name).read_bytes()
    require(sha256(raw).hexdigest() == digest, f"Unexpected bytes in {name}")
    return json.loads(raw, parse_float=F)


def near(a, b):
    require(abs(a - b) <= F(1, 10**12), f"Aggregate mismatch: {a} vs {b}")


def check_grid():
    """Cross-check E4 group totals against E3 and endpoint values against E2/E3."""
    e4 = frozen("subsets.json", "050fc3419dc7877a5ec0d4dc90fb0dcb1438f5ede4bf388a979beab3e4d4a31a")
    e3 = frozen("discordance.json", "6c5eceb9df96ed0f054b1d91b09d65334ce62477e104f5acfc1ecac9c7fb14f5")
    e2 = frozen("singlecell.json", e4["parent_sha256"])
    frozen("subsets_protocol.json", e4["protocol_sha256"])
    require(e4["level"] == "F2" and e4["clinical_n"] == 0 and not e4["eligible"], "Scope")
    near(e4["fixed_rod_delta"], e2["variants"]["alternate"]["rod"]["delta"])
    known = {
        frozenset(): e2["variants"]["agreement"],
        FULL: e2["variants"]["alternate"],
        FULL - {"rod"}: e3["variants"]["without_primary_rods"],
        FULL - {"mixed", "rod"}: e3["variants"]["without_primary_rods_or_mixed"],
    }
    grid, sizes = {}, {}
    for row in e4["rows"]:
        key, cone = frozenset(row["added"]), row["cone"]
        require(len(key) == len(row["added"]) and key <= FULL and key not in grid, "Subset")
        require(cone["covered"] == {"rd10": 2, "WT": 2} and cone["status"] == "available", "Coverage")
        for arm, counts in e3["primary_among_alternate_cones"].items():
            require(cone["retained"][arm] == sum(counts[k] for k in key | {"cone"}), "Retention")
        if key in known:
            for name, value in known[key]["cone"]["genes"].items():
                near(cone["genes"][name], value)
        g, c, p = (cone["genes"][k] for k in ("Gnat2", "Cnga3", "Pde6c"))
        near((g + c + p) / 3, cone["delta"])
        near(g - (c + p) / 2, cone["S"])
        near(e4["fixed_rod_delta"] - (g + c + p) / 3, row["rod_minus_cone"])
        grid[key] = (g, c, p)
        sizes[key] = cone["retained"]
    require(len(grid) == 2 ** len(FULL), "Incomplete grid")
    return grid, sizes


def interval(values):
    return f"[{float(min(values)):+.9f}, {float(max(values)):+.9f}]"


def challenge_e4(grid):
    # These are exact differences of the stored decimals, not exact RNA measurements.
    t = {key: c - p for key, (_, c, p) in grid.items()}
    print("D03-E4 exploratory F2, clinical_n=0. Relative log2 shifts")
    print("added\tCnga3-Pde6c\tGnat2-Cnga3\tGnat2-Pde6c")
    for n in range(4):
        for names in combinations(ADDITIONS, n):
            key = frozenset(names)
            g, c, p = grid[key]
            values = (t[key], g - c, g - p)
            print("+".join(names) or "none", *(f"{float(v):+.9f}" for v in values), sep="\t")
            require((t[key] < 0) == ("mixed" in key) and t[key] != 0, "Comparator split")

    def changes(table, k):
        return [table[s | {k}] - table[s] for s in table if k not in s]

    for k in ADDITIONS:
        print(f"Change on adding {k}", interval(changes(t, k)))
    gaps = [g - v for g, c, p in grid.values() for v in (c, p)]
    require(max(gaps) < 0, "A convex comparator can erase selectivity")
    print("All convex comparator gaps", interval(gaps))
    # Worst-case errors allow opposite shifts at each endpoint of a contrast.
    print("Per-gene radii permitting a first tie")
    for name, radius in (
        ("comparator split", min(map(abs, t.values())) / 2),
        ("mixed decrement", -max(changes(t, "mixed")) / 4),
        ("equal-weight selectivity", min((c + p - 2 * g) / 4 for g, c, p in grid.values())),
        ("convex selectivity", -max(gaps) / 2),
    ):
        print(name, f"{float(radius):.12f}")
    # A shared differential offset removes the signs but cancels in paired changes.
    shifted = {s: (c + F(1, 16)) - (p - F(1, 16)) for s, (_, c, p) in grid.items()}
    require(min(shifted.values()) > 0, "Offset failed to erase sign split")
    require(all(changes(shifted, k) == changes(t, k) for k in ADDITIONS), "Changes moved")
    # The closest convex-comparator endpoint can flip with opposing 0.4 errors.
    g, c, _ = grid[FULL - {"rod"}]
    require(g + F(2, 5) > c - F(2, 5), "Weighting witness")
    require(all(g < 0 < g + F(3, 2) for g, _, _ in grid.values()), "Absolute scale witness")


H, X, ERROR, MIXTURE = F(-1), F(-5, 8), F(1, 16), F(1, 8)


def null_fits(loadings, mixture, offset=0, h_error=ERROR):
    """Can R=0 (mixture=0) or U=0 (R equals a bounded mixture) yield X?

    Project the null forward to X. A continuous multi-affine map on a box
    attains its extremes at vertices and covers the interval between them.
    """
    predicted = [(1 - a) * r + a * h + d for a, r, h, d in product(
        loadings, (-mixture, mixture), (H - h_error, H + h_error), (-offset, offset)
    )]
    return max(predicted) >= X - ERROR and min(predicted) <= X + ERROR


def challenge_d02():
    print("D02 synthetic F1, clinical_n=0. First loading cap admitting each null")
    for label, d, h_error, cut_r, cut_u in (
        ("H measured", 0, ERROR, F(9, 17), F(7, 15)),
        ("H measured, offset up to 1/8", F(1, 8), ERROR, F(7, 17), F(1, 3)),
        ("H from two measurements", 0, 2 * ERROR, F(1, 2), F(7, 16)),
    ):
        for m, cut in ((0, cut_r), (MIXTURE, cut_u)):
            require(null_fits((0, cut), m, d, h_error), "Boundary should admit a null")
            require(not null_fits((0, cut - F(1, 10**6)), m, d, h_error), "Premature null")
        print(label, "R=0", cut_r, "U=0", cut_u)

    # Exact same H, X and zero offset can encode negative, zero or positive R.
    for r, b, a in ((X, F(-3, 8), 0), (0, -1, F(5, 8)), (F(1, 2), F(-3, 2), F(3, 4))):
        require(r + b == H and r + a * b == X, "Exact sign witness")
    # At cap 1/2 the R null fails but the same readings permit both U signs.
    r, b = F(-1, 16), -1
    require(not null_fits((0, F(1, 2)), 0), "R=0 at cap 1/2")
    require(r + b == H - ERROR and r + b / F(2) == X + ERROR, "Noisy witness")
    require(r - MIXTURE < 0 < r + MIXTURE, "Mixture ambiguity")
    require(not null_fits((1, 1), 0), "Exact shared bias is incompatible here")
    require(null_fits((1, 1), 0, F(1, 4)), "Intervals should just meet")
    # In contrast, approaching loading 1 from below gives arbitrarily large R.
    for n in (2, 10, 10**6):
        a, b = 1 - F(1, n), (H - X) * n
        require(H - b + a * b == X and H - b == H + F(3 * n, 8), "Divergent sequence")


def challenge_d04(grid, sizes):
    """Contrast a free mixture range with a restrictive pooled-arm thought experiment."""
    ref = frozen("regional.json", "0742a570fc9f0f2bc432723bfa74effe525e0e53db135276b7a4eceee843c6d9")
    require(ref["genes"] == ["Gnat2", "Cnga3", "Pde6c"] and ref["animal_n"] is None, "Panel")
    regions = [v["means"] for v in ref["regions"].values()]
    strata = [v["means"] for v in ref["opsin_strata"]["groups"].values()]

    def span(rows, i, j):
        ratios = [row[i] / row[j] for row in rows]
        return log2(max(ratios) / min(ratios))

    print("D04 fixed profiles, exploratory F2 scale comparison")
    t = {key: c - p for key, (_, c, p) in grid.items()}
    needed = max(t.values()) - min(t.values())  # Both signs occur.
    omitted = min(span(rows, 1, 2) for rows in combinations(strata, 3))
    require(span(regions, 1, 2) < needed < omitted, "Unexpected reference span")
    print(f"T required {float(needed):.9f}, minimum after one omission {omitted:.9f}")
    for key, i, j in (("T", 1, 2), ("G/C", 0, 1), ("G/P", 0, 2)):
        print(f"{key} regions {span(regions, i, j):.9f}, strata {span(strata, i, j):.9f}")
        if i == 0:
            require(span(strata, i, j) < min(abs(row[i] - row[j]) for row in grid.values()),
                    "Reference spans at least one Gnat2 contrast")

    # Toy restriction: pool equal-weight captures by arm, retaining the old
    # totals before including mixed calls. This is not the E4 mouse estimator.
    old = FULL - {"mixed"}
    pairs = [(c, p) for _, c, p in strata]
    c_min, p_min = min(c for c, _ in pairs), min(p for _, p in pairs)
    p_max = max(p for _, p in pairs)
    q_min, q_max = min(c / p for c, p in pairs), max(c / p for c, p in pairs)
    # rd10: upper-bound the added fraction of total Pde6c, then the fall in C/P.
    n = sizes[old]["rd10"]
    k = sizes[FULL]["rd10"] - n
    alpha = k * p_max / (n * p_min + k * p_max)
    rd_lower = 1 - alpha + alpha * q_min / q_max
    # WT: for each added profile, C/P fold rises as old C falls and old P rises.
    # The upper bound is a ratio of affine forms, maximized at a vertex.
    n = sizes[old]["WT"]
    k = sizes[FULL]["WT"] - n
    wt_upper = max((1 + k * c / (n * c_min)) / (1 + k * p / (n * p_max)) for c, p in pairs)
    limit = log2(rd_lower / wt_upper)
    observed = float(t[FULL] - t[old])
    require(observed < limit, "Nesting challenge inconclusive")
    print(f"Last mixed addition: pooled-model lower bound {limit:.9f}, E4 {observed:.9f}")


def challenge_ordering(grid):
    """Check relative contributions by subset size and challenge the weakest direction."""
    # In three positions a given category has probability 1/3 at each position.
    # The two one-category backgrounds are equally represented in the middle.
    for name, endpoint in (
        ("D", lambda g, c, p: -(g + c + p) / 3),  # Fixed rod shift drops out.
        ("S", lambda g, c, p: g - (c + p) / 2),
    ):
        values = {s: endpoint(*row) for s, row in grid.items()}
        shares = []
        for k in ADDITIONS:
            shares.append(sum((values[s | {k}] - values[s]) / (6 if len(s) == 1 else 3)
                              for s in grid if k not in s))
        require(sum(shares) == values[FULL] - values[frozenset()], "Allocation total")
        print(f"{name} contributions in {ADDITIONS}", *(f"{float(x):+.6f}" for x in shares))

    crossings = []
    for s, before in grid.items():
        if "mixed" not in s:
            dg, dc, dp = (a - b for a, b in zip(grid[s | {"mixed"}], before))
            require(dc < dg < dp, "Mixed-call gap directions")
            crossings.append((dp - dg) / (dp - dc))
            if not s:
                require(dg - dp + 4 * F(1, 256) > 0, "Gap direction witness")
    print("Cnga3 weights at zero change", interval(crossings))


def check_connections():
    """Check article identities across local records and distinguish reused evidence."""
    def record(name):
        return json.loads((DATA.parent / "observatory" / f"{name}.json").read_bytes())

    sources = record("sources")
    papers = {r["pmid"]: r for r in sources["papers"]}
    require(len(papers) == len(sources["papers"]), "Duplicate PMID")
    require(len({p["doi"].lower() for p in papers.values()}) == len(papers), "Duplicate DOI")
    shared = [p for p, r in papers.items() if r["origin"] == "share"]
    require(shared == record("import")["linked_pmids"], "Changed import order")
    checked = set()
    for name in ("data/publications.csv", "literature/index.csv", "manifests/phase5_ext/pubmed.csv"):
        with (ROOT / name).open(encoding="utf-8", newline="") as file:
            table = csv.DictReader(file)
            for row in table:
                paper = papers.get(row["pmid"])
                if not paper:
                    continue
                for field in ("title", "doi", "pmc", "pmcid"):
                    if row.get(field):
                        value = paper["pmcid" if field == "pmc" else field]
                        require(row[field].casefold() == value.casefold(), f"Conflict in {name} {field}")
                checked.add((row["pmid"], f"{name}:{table.line_num}"))
    for pmid, paper in papers.items():
        for pointer in paper["matches"]:
            if ".csv:" in pointer:
                require((pmid, pointer) in checked, f"Mislinked PMID {pmid}")
            else:
                name, number = pointer.rsplit(":", 1)
                require(name == "manifests/discovery/cycle3/papers.json", "Unknown historical source")
                require(pmid in (DATA / "papers.json").read_text().splitlines()[int(number) - 1], pointer)

    evidence = record("evidence")
    rows = {r["id"]: r for r in evidence}
    require(len(rows) == len(evidence), "Duplicate evidence ID")
    cited = {ref for r in evidence for ref in r["refs"]}
    require(cited == papers.keys() | {sources["registry"]["nct_id"]}, "Citation coverage")
    for key in ("RD10", "TREM-RNA", "D03", "OBS-D03-1"):
        require("GSE183206" in rows[key]["links"], "Unmarked reuse of mouse material")
    for key in ("RPE65", "RPE65-FU"):
        require("NCT00999609" in rows[key]["links"], "Unmarked trial follow-up")
    graphs = record("hypotheses")
    require([g["id"] for g in graphs] == ["H1", "H2", "H3", "H4", "H5"], "Graph set")
    roles = {"cause", "mediator", "molecular", "cellular", "functional", "alternative", "confounders"}
    for graph in graphs:
        sorter = TopologicalSorter()
        for start, end in graph["edges"]:
            sorter.add(end, start)
        nodes = tuple(sorter.static_order())
        require(set(nodes) == roles and roles <= graph.keys(), "Graph node")
        reached = {"cause"}
        for start in nodes:
            if start in reached:
                reached.update(b for a, b in graph["edges"] if a == start)
        require("functional" in reached, "No path from cause to function")
        relevant = {p for r in evidence if graph["id"] in r["hypotheses"] for p in r["refs"]}
        require(set(graph["pmids"]) <= relevant, "Unlinked graph citation")
    print(f"{len(shared)} shared PMIDs, {len(papers)} papers, {len(rows)} evidence rows, "
          f"{len(graphs)} acyclic graphs")


if __name__ == "__main__":
    grid, sizes = check_grid()
    challenge_e4(grid)
    challenge_ordering(grid)
    challenge_d02()
    challenge_d04(grid, sizes)
    check_connections()
