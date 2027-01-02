"""C6-STRATEGY/1 (front 6E): audit of the eligibility screen, contracts, public reference coverage and correlations (O08),
and two auditable rankings (O09). Frozen files are read and never changed. No reserved cohort is opened.
"""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial
from pathlib import Path
import csv
import gzip
import json
import re

from . import CLINICAL_N, DATA, PLANS, RESULTS, ROOT, custody, exact, models, novelty
from . import sorted_audit as sa
from .util import write_csv, write_json

PLAN, PRODUCTS, C5, STRATEGY = PLANS / "C6-STRATEGY-1.json", DATA / "products", ROOT / "manifests" / "cycle5", DATA / "strategy"
UNREAD = re.compile(r"genetic|genotyp|mutat|variat|modif|isolate|allele|background|cell_line|line$", re.I)


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def _rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# ---------------------------------------------------------------- the screen of Cycle 5

def screen_audit():
    rows, summary = _rows(C5 / "COHORT_ELIGIBILITY.csv"), json.loads((C5 / "eligibility_summary.json").read_text(encoding="utf-8"))
    scan = json.loads((C5 / "sra_design_scan.json").read_text(encoding="utf-8"))
    recount = {k: dict(Counter(r[k] for r in rows)) for k in summary["counts"]}
    held = scan["held"]
    kept = [k for k, h in held.items() if h["runs_kept_by_the_retina_filter"] > 0]
    labelled = [k for k, h in held.items() if h["degeneration_label"]]
    both = [k for k in kept if k in labelled]
    single = [k for k, h in held.items() if h["single_cell"]]
    lost = []
    for name, h in sorted(held.items()):
        if name in both:
            continue
        unread = sorted(k for k in h["other_keys"] if UNREAD.search(k))
        lost.append(dict(project=name, kept_by_tissue_filter=name in kept, degeneration_label=h["degeneration_label"], single_cell=h["single_cell"],
                         design_keys_read=h["design_keys"], keys_present_and_not_read=unread,
                         step="tissue filter" if name not in kept else "degeneration label",
                         reading="a key that may hold the genotype was present and not read" if unread else
                                 "a genotype or strain key was read and no model label was recognised in it" if {"genotype", "strain"} & set(h["design_keys"])
                                 else "no key that names a genotype was in the fields read"))
    recall = summary["scan"]["recall_on_held_cohorts"]
    low, high = models.wilson(len(both), len(held))
    blocked = [dict(id=r["id"], origin=r["origin"], g6=f"{r['g6_status']}: {r['g6_reasons']}", m1=f"{r['m1_status']}: {r['m1_reasons']}",
                    reserve=r["reserve"] or "none", note=r["note"]) for r in rows if r["c5_class"] == "BLOCKED_BY_DATA"]
    out = dict(
        id="C6-STRATEGY/1 screen audit", grade="audit of a frozen metadata screen; no cohort opened", rows=len(rows),
        counts_follow_from_the_table=recount == summary["counts"], counts=recount, eligible=summary["eligible"],
        outcomes_opened=sum(r["outcomes_opened"] != "no" for r in rows),
        recall=dict(held=len(held), kept_by_the_tissue_filter=len(kept), with_a_degeneration_label=len(labelled), kept_and_labelled=len(both),
                    declared_or_hinted_single_cell=len(single), agrees_with_the_summary=dict(
                        held=len(held) == recall["held"], kept=len(kept) == recall["kept_by_the_tissue_filter"],
                        labelled=len(labelled) == recall["with_a_degeneration_label"], both=len(both) == recall["kept_and_labelled"]),
                    share=f"{len(both)}/{len(held)}", wilson_95=[round(low, 3), round(high, 3)]),
        lost_known_cohorts=lost, lost_by_step=dict(Counter(x["step"] for x in lost)), lost_by_reading=dict(Counter(x["reading"] for x in lost)),
        scan_totals=scan["totals"], single_cell_projects_without_a_label=len(scan["single_cell_without_a_degeneration_label"]),
        blocked_by_data=blocked,
        reading=["The counts of the summary follow from the table.",
                 f"The scan kept {len(kept)} of {len(held)} known cohorts at the tissue filter and labelled {len(labelled)}; {len(both)} passed both. "
                 f"Of the {len(lost)} lost, {sum(x['step'] == 'degeneration label' for x in lost)} were lost at the label step and "
                 f"{sum(x['step'] == 'tissue filter' for x in lost)} at the tissue filter.",
                 f"{len(scan['single_cell_without_a_degeneration_label'])} single-cell retina projects carry no model label in the fields read. "
                 "The screen says nothing about them: a cohort whose genotype is written in a key that was not read, or in words the "
                 "label list does not hold, was not seen.",
                 "Zero eligible rows is therefore an observation about this screen. It does not show that no eligible data exist.",
                 "This audit reads the frozen scan. It did not rerun the scan with more keys: that would be a new screen, with its own plan."],
        clinical_n=CLINICAL_N)
    write_json(RESULTS / "C6-SCREEN-AUDIT-1.json", out)
    return out


# ---------------------------------------------------------------- G4: availability only

G4_MATRIX_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE183nnn/GSE183206/matrix/GSE183206_series_matrix.txt.gz"


def parse_g4_series_matrix(raw, filename="GSE183206_series_matrix.txt.gz", note="pinned series matrix already in custody; nothing was downloaded"):
    found = {}
    for line in gzip.decompress(raw).decode("utf-8", "replace").splitlines():
        if line.startswith("!"):
            key, *cells = line.split("\t")
            found.setdefault(key, []).append([c.strip('"') for c in cells])
    text = " ".join(c for cells in found.get("!Sample_data_processing", []) for c in cells[:1])
    per_sample = [c for cells in found.get("!Sample_supplementary_file_1", []) for c in cells]
    series_files = [c.rsplit("/", 1)[-1] for cells in found.get("!Series_supplementary_file", []) for c in cells]
    relations = " ".join(c for cells in found.get("!Series_relation", []) for c in cells)
    version = sorted(set(re.findall(r"cellranger (?:count|aggr|mkfastq) \(v([\d.]+)\)", text)))
    bare, table = not [c for c in per_sample if c != "NONE"], any(f.lower().endswith((".csv", ".csv.gz", ".tsv", ".tsv.gz")) for f in series_files)
    return dict(
        source=dict(file=filename, sha256=sha256(raw).hexdigest(), note=note),
        libraries=len(per_sample), library_titles=[c for cells in found.get("!Sample_title", []) for c in cells],
        series_supplementary_files=series_files, per_library_supplementary_files=[c for c in per_sample if c != "NONE"],
        items=[
            dict(item="raw feature-barcode matrix of each library, before aggregation", state="NOT_DEPOSITED" if bare else "PER_LIBRARY_FILES_LISTED",
                 basis="every library lists NONE as supplementary file" if bare else "files are listed per library; their content was not opened"),
            dict(item="filtered matrix of each library, before aggregation", state="NOT_DEPOSITED" if bare else "PER_LIBRARY_FILES_LISTED", basis="the same"),
            dict(item="mapping of barcode suffix to library", state="CANDIDATE_FILE_LISTED" if table else "NOT_DEPOSITED",
                 basis="a table is listed among the series files" if table else "no aggregation table among the files; the order of the libraries is inferred"),
            dict(item="reference", state="STATED" if "GRCm38" in text else "NOT_STATED", basis="processing lines name the genome build"),
            dict(item="version of the pipeline", state="STATED" if version else "NOT_STATED", basis="cellranger " + ", ".join(version)),
            dict(item="aggregation record", state="PARTLY", basis="the processing lines say the four samples were combined with depth normalised between them"
                 if "normalize sequencing depth" in text else "not described"),
            dict(item="empty droplets and controls", state="NOT_RECOVERABLE_FROM_THE_DEPOSIT", basis="the aggregate holds filtered barcodes only"),
            dict(item="raw reads", state="IN_THE_READ_ARCHIVE" if "sra" in relations.lower() else "NOT_FOUND",
                 basis="rebuilding matrices from reads would be an approximate reprocessing, not the original files; it was not started")],
        smallest_missing_set=(["raw and filtered feature-barcode matrix of each library"] if bare else []) +
                             ([] if table else ["the aggregation table and its normalisation mode"]),
        contract="The contract of G4 is unchanged and G4 stays BLOCKED.")


def g4_check(inputs):
    custody.check("GSE183206")
    path = Path(inputs) / "GSE183206" / "GSE183206_series_matrix.txt.gz"
    raw = custody.open_pinned(path, G4_MATRIX_URL)
    return parse_g4_series_matrix(raw, filename=path.name)


# ---------------------------------------------------------------- two searches of GEO, metadata only

def geo_search(date, offline=False):
    spec, screen = plan()["geo_search"], _rows(C5 / "COHORT_ELIGIBILITY.csv")
    seen = {r["id"] for r in screen} | {a for r in screen for a in re.findall(r"[A-Z]+-?[A-Z]*-?\d+", r["aliases"])}
    reg = custody.register()
    out = []
    for number, query in enumerate(spec["queries"], 1):
        custody.check(query)
        raw = novelty.get(f"{novelty.EUTILS}esearch.fcgi?db=gds&retmode=json&retmax=40&term={novelty.quote(query)}", f"strategy_gds_{number}.json", offline)
        found = json.loads(raw)["esearchresult"]
        series = sorted({f"GSE{int(u) - 200000000}" for u in found.get("idlist", []) if u.startswith("2") and len(u) == 9})
        reserved, open_ = [], []
        for accession in series:
            try:
                custody.check(accession, reg=reg)
                open_.append(accession)
            except custody.Refused:
                reserved.append(accession)
        records = []
        if open_:
            ids = ",".join(str(200000000 + int(a[3:])) for a in open_)
            result = json.loads(novelty.get(f"{novelty.EUTILS}esummary.fcgi?db=gds&retmode=json&id={ids}", f"strategy_gds_{number}_summary.json", offline))["result"]
            for uid in result.get("uids", []):
                one = result[uid]
                accession = one.get("accession", "")
                records.append(dict(accession=accession, title=one.get("title", ""), samples=one.get("n_samples"), date=one.get("pdat", ""),
                                    kind=one.get("gdstype", ""), in_the_screen_of_cycle5=accession in seen,
                                    exposed_in_this_repository=accession in reg["exposed_tokens"]))
        out.append(dict(query=query, source="NCBI GEO DataSets (gds) through E-utilities", date=date, hits=int(found["count"]), series_returned=len(series),
                        reserved_not_opened=reserved, records=records))
    return out


# ---------------------------------------------------------------- the human atlas: metadata from the article text

def hrca(offline=False):
    pmcid = "PMC13050529"
    text = novelty.get(novelty.OPEN_TEXT.format(pmcid), f"text_{pmcid}.txt", offline).decode("utf-8", "replace")
    near = lambda pattern: sorted(set(m.group(0).strip() for m in re.finditer(pattern, text)))[:12]
    return dict(
        source="PMID 41578023, open-access text " + pmcid, reading="FULL_TEXT_TERMS: numbers and words matched by pattern; no passage copied",
        characters_read=len(text),
        numbers_beside_donors=near(r"\b\d[\d,]*\s+(?:human\s+)?donors\b"), numbers_beside_cells_or_nuclei=near(r"\b\d[\d,.]*\s*(?:million|M)\s+(?:single\s+)?(?:cells|nuclei)\b"),
        words_present={w: len(re.findall(re.escape(w), text, re.I)) for w in ("CELLxGENE", "Human Cell Atlas", "snRNA", "snATAC", "scRNA", "licen", "CC BY", "Zenodo", "GSE", "HRA", "EGA", "dbGaP")},
        examined_by_cycle6=dict(cells=0, donors=0, cell_types=0, studies=0, individual_human_records=0),
        expression_tables="NOT_READ: the hosts that serve the atlas are outside the network policy of this session, and no bulk download was attempted",
        marker_specificity="NOT_COMPUTED", can_tell=dict(rna_from_chromatin="the article names both modalities; no table was read",
                                                       cell_from_nucleus="not checked", cone_from_rod_glia_epithelium="not checked"),
        not_a_replication="A reference atlas of healthy tissue is not a replication of a disease finding, and it does not replace controls of the same model.")


# ---------------------------------------------------------------- O08: correlations across retinas

def _exact_p(x, y):
    observed = exact.spearman(x, y)
    if observed is None:
        return None, None
    hits = total = 0
    for order in permutations(range(len(y))):
        value = exact.spearman(x, [y[i] for i in order])
        hits, total = hits + (abs(value) >= abs(observed) - 1e-12), total + 1
    return observed, F(hits, total)


def coexpression(inputs):
    spec = plan()["coexpression"]
    retinas, rows, groups = sa.load(Path(inputs)), [], {}
    names = sorted({r["group"] for r in retinas})
    for group in names:
        levels = {g: sa.values(retinas, group, g) for g in spec["genes"]}
        n = len(next(iter(levels.values())))
        pairs = list(combinations(spec["genes"], 2))
        floor = F(2, factorial(n)) * len(pairs) if n >= 2 else None
        groups[group] = dict(retinas=n, pairs=len(pairs), smallest_p=str(F(2, factorial(n))) if n >= 2 else None,
                             smallest_holm_p=str(min(F(1), floor)) if floor is not None else None,
                             an_edge_is_possible=floor is not None and floor <= F(1, 20))
        if n < 4:
            continue
        found = [(a, b) + _exact_p(levels[a], levels[b]) for a, b in pairs]
        usable = [f for f in found if f[3] is not None]
        adjusted = exact.holm([f[3] for f in usable])
        for (a, b, rho, p), holm in zip(usable, adjusted):
            rows.append(dict(group=group, unit="retina (one library of sorted cones)", n=n, gene_a=a, gene_b=b, spearman=round(rho, 6), p=str(p),
                             holm_p=str(holm), edge=holm <= F(1, 20), grade="F2 exploratory, post hoc"))
    edges = [r for r in rows if r["edge"]]
    return rows, dict(groups=groups, pairs_computed=len(rows), edges=len(edges),
                      network="UNAVAILABLE: no group has enough retinas for any pair to reach the threshold after correction"
                      if not any(g["an_edge_is_possible"] for g in groups.values()) else f"{len(edges)} edges",
                      limits=spec["stated_before"])


def coverage(signals, groups, atlas):
    rows = [dict(source="Human retina atlas (PMID 41578023)", species="human", modality="single-nucleus and single-cell RNA and chromatin, as the article states",
                 unit="donor", units_examined_by_cycle6=0, cells_examined_by_cycle6=0, rna_or_chromatin="not read", cone_signal_separable="not checked",
                 function_in_same_unit="none", used_for="metadata only", note=atlas["expression_tables"])]
    for c in signals["contexts"]:
        label = c["label"]
        rows.append(dict(source=label, species="mouse", modality="sorted-cone RNA" if label.startswith("Sorted") else "bulk retina RNA" if label.startswith("Bulk")
                         else "single-cell RNA", unit=c["unit"], units_examined_by_cycle6=c["n"]["case"] + c["n"]["control"],
                         cells_examined_by_cycle6="not counted per cell" if not label.startswith("Single") else "stored aggregates of shared cone calls",
                         rna_or_chromatin="RNA", cone_signal_separable=c["cone_identification"], function_in_same_unit=c["function"],
                         used_for="C6-SIGNALS/1 and the analyses listed in the register of reuse", note=c.get("confound", "")))
    return rows


C6_USES = {
    "GSE183206": ["C6-AUDIT/1", "C6-REPLAY/1", "C6-SIGNALS/1", "C6-STRATEGY/1 (availability check, metadata only)"],
    "GSE161622": ["C6-AUDIT/1", "C6-INFLUENCE/1", "C6-SIGNALS/1", "C6-STRATEGY/1 (correlations)"],
    "GSE168503": ["C6-AUDIT/1", "C6-INFLUENCE/1", "C6-SIGNALS/1", "C6-STRATEGY/1 (correlations)"],
    "GSE3249": ["C6-AUDIT/1", "C6-REFIT/1", "C6-PANEL/1", "C6-SIGNALS/1"], "GSE94534": ["C6-AUDIT/1", "C6-REFIT/1", "C6-PANEL/1", "C6-SIGNALS/1"],
    "GSE156533": ["C6-AUDIT/1", "C6-REFIT/1", "C6-PANEL/1", "C6-SIGNALS/1"], "GSE200621": ["C6-AUDIT/1", "C6-REFIT/1", "C6-PANEL/1", "C6-SIGNALS/1"],
    "GSE238216": ["C6-AUDIT/1", "C6-REFIT/1", "C6-PANEL/1", "C6-SIGNALS/1"],
}


def reuse():
    rows = []
    for entry in custody.register()["entries"]:
        earlier, now = [x.strip() for x in str(entry.get("by", "")).split(",") if x.strip()], C6_USES.get(entry["id"], [])
        if len(earlier) + len(now) > 1:
            rows.append(dict(dataset=entry["id"], exposure_class=entry["cls"], earlier_uses="; ".join(earlier), cycle6_uses="; ".join(now),
                             uses=len(earlier) + len(now), independent_evidence="no: every use reads the same animals; agreement between uses is not replication"))
    return rows


# ---------------------------------------------------------------- O09, first table: support of each hypothesis by context

CRITERIA = ("measure_matches_mechanism", "units_linked", "confounders_separated", "independence", "direction_consistent", "precision",
            "contrary_tests_survived", "transportable")
CONTEXTS = {"K1": "rd10 mouse, about P21", "K2": "P23H mouse, 4 to 7 weeks", "K3": "rd1 mouse, sorted cones, P21", "K4": "rd10 mouse, P42 to 9 weeks"}
EVIDENCE = [
    ("C6-PHOTO", "K1", ["GSE183206 (KAR-06, D03-E4 and C6-SIGNALS/1 are one origin)"], (1, 0, 0, 1, 2, 0, 1, 0),
     "phototransduction transcripts lower in cone cells; contrast of Gnat2 below zero in 8 of 8 selections of the same 4 mice",
     "D01 REFUTED for its comparison; Pde6c not lower; cells called cones with genes of the cascade", "whether the fall is per cone or of selection",
     "a normal cone light response in the same animals"),
    ("C6-MEASURE", "K1", ["GSE183206", "GSE94534 (P30)", "GSE200621 (P28)"], (2, 1, 0, 2, 0, 0, 1, 0),
     "reference step larger than the panel step in GSE94534 (P30: -0.317245 vs -0.033955, REFERENCE_DOMINANT); the within-cone reading (GSE183206) was INFEASIBLE",
     "GSE200621 (P28) is PANEL_DOMINANT (panel step -0.054387 vs reference step -0.006621); the sign of the Gnat2 contrast holds across selections",
     "how much of the difference is recovery and reference", "the same difference with cones identified without cascade genes"),
    ("C6-STRUCT", "K1", ["PMID 27551484 (MUR-07)"], (2, 0, 1, 1, 1, 1, 0, 0),
     "cone inner segment wider at P21 (6 per group)", "cone density called comparable to wild type at P21, without the densities (MUR-05)",
     "whether structure changes before any loss of response", "structure and response of the same cones"),
    ("C6-CIRCUIT", "K1", ["PMID 24683495 (ROS-06)"], (0, 0, 0, 1, 0, 0, 0, 0),
     "none for cones: the recorded response is of the whole retina", "no response isolated from cones", "everything", "cone current and ganglion output of the same retina"),
    ("C6-MET", "K1", [], None, "", "", "no measure of flux or energy at this stage", "a flux measure with counts in the same animals"),
    ("C6-REDOX", "K1", [], None, "", "", "no damage marker extracted at this stage", "a damage marker and an energy measure over time"),
    ("C6-PHOTO", "K2", ["PMID 34799683 (TOM-06)"], (1, 0, 0, 1, 1, 1, 0, 0),
     "phototransduction and segment genes lower in the cone cluster at 7 weeks (4 mice per group)",
     "a cluster contrast cannot separate a change inside cones from a change in which cones are captured (gap recorded for TOM-06)",
     "cone cluster defined by the same kind of genes", "a cone response in the same mice"),
    ("C6-MET", "K2", ["PMID 34799683 (TOM-07)"], (1, 0, 0, 1, 1, 1, 0, 0),
     "Pkm transcript lower in the cone cluster", "RNA of an enzyme is not flux", "whether flux changes", "a flux measure"),
    ("C6-STRUCT", "K2", ["PMID 34799683 (TOM-05, TOM-03)"], (2, 0, 1, 1, 2, 0, 0, 0),
     "cone segments shorter at 4 and 7 weeks, stated without n or a measurement; layers thinner at 4 weeks (rods and cones together)",
     "no electroretinogram in the text (TOM-08)", "whether shorter segments respond less",
     "structure and response of the same cones"),
    ("C6-MEASURE", "K2", ["PMID 34799683", "GSE156533 (P90)"], (2, 1, 0, 1, 1, 0, 0, 1),
     "at P90 the bulk contrast is near zero in the main reading, the reference step is larger than the panel step and the three readings are "
     "INDETERMINATE (C6-PANEL/1, another stage)", "none recorded", "recovery of cones in the single-cell sample", "counts independent of capture"),
    ("C6-CIRCUIT", "K2", [], None, "", "", "no functional measure in the text", "any cone-isolated response"),
    ("C6-REDOX", "K2", [], None, "", "", "no damage marker extracted", "a damage marker"),
    ("C6-PHOTO", "K3", ["GSE161622 and GSE168503 (one laboratory)"], (1, 0, 0, 1, 0, 2, 0, 0),
     "Gnat2 lower in sorted rd1 cones (6 retinas per group)", "Pde6c higher; the sign of the panel depends on the genes kept; genotype and strain change together",
     "strain", "the same contrast against wild-type cones of the matching strain"),
    ("C6-MEASURE", "K3", ["GSE161622 and GSE168503 (one laboratory)"], (2, 1, 0, 1, 2, 2, 1, 1),
     "41 of 63 gene subsets below zero and the rest above; two wild-type strains differ as much as the groups compared",
     "cones were sorted by a viral reporter, and no gene of the outcome selects the cells, which removes one selection problem", "strain against genotype",
     "strain-matched wild-type cones"),
    ("C6-MET", "K3", [], None, "", "", "no measure", "a flux measure"),
    ("C6-STRUCT", "K3", [], None, "", "", "no measure", "structure of the sorted population"),
    ("C6-CIRCUIT", "K3", [], None, "", "", "no measure", "a response"),
    ("C6-REDOX", "K3", [], None, "", "", "no measure", "a damage marker"),
    ("C6-STRUCT", "K4", ["PMID 27551484 (MUR-07, MUR-10)", "PMID 35413909 (KAR-09)"], (3, 0, 1, 2, 2, 1, 0, 0),
     "inner segments wider and ultrastructure disrupted at P42; cones without outer segments at P59, stated without a count",
     "PMID 36977418 (title): cones and cone pathways remain functional in advanced retinal degeneration",
     "whether loss of structure means loss of response", "structure and response of the same cones"),
    ("C6-REDOX", "K4", ["PMID 27551484 (MUR-10; title)"], (1, 0, 0, 1, 1, 0, 0, 0),
     "swollen cytoplasm and disrupted mitochondria at P42; the title of the paper names necrotic enlargement and the release of HMGB1",
     "a damage marker can follow any other mechanism",
     "order of damage and loss", "a damage marker before cone loss, with an energy measure"),
    ("C6-CIRCUIT", "K4", ["PMID 24683495 (ROS-06)"], (1, 0, 0, 1, 1, 0, 0, 0),
     "the whole-retina flash response is abolished at later ages (3 per age group)",
     "PMID 36977418 (title): cones and cone pathways remain functional in advanced retinal degeneration",
     "the recorded response is not cone-isolated", "cone current and ganglion output of the same retina"),
    ("C6-PHOTO", "K4", [], None, "", "", "no cone RNA or response at this stage in the claims", "a cone response"),
    ("C6-MET", "K4", [], None, "", "", "no measure", "a flux measure"),
    ("C6-MEASURE", "K4", [], None, "", "", "counts use one label (MUR-18: no second label)", "a second, independent cone label"),
]


def hypothesis_evidence():
    rows = []
    for name, context, origins, levels, favour, contrary, doubt, inverter in EVIDENCE:
        row = dict(context=context, context_label=CONTEXTS[context], hypothesis=name, state="EVALUATED" if levels else "INSUFFICIENT_DATA",
                   biological_origins=len(origins), origins="; ".join(origins) or "none")
        row.update({c: "" if levels is None else levels[i] for i, c in enumerate(CRITERIA)})
        row.update(favourable=favour or "none recorded", contrary=contrary or "none recorded", main_doubt=doubt, observation_that_would_invert=inverter,
                   grade="F2 and published claims only; F1 enters no level")
        rows.append(row)
    for context in CONTEXTS:
        mine = [r for r in rows if r["context"] == context and r["state"] == "EVALUATED"]
        vector = lambda r: tuple(r[c] for c in CRITERIA)
        for r in mine:
            above = [o["hypothesis"] for o in mine if o is not r and all(a >= b for a, b in zip(vector(r), vector(o))) and vector(r) != vector(o)]
            below = [o["hypothesis"] for o in mine if o is not r and all(a <= b for a, b in zip(vector(r), vector(o))) and vector(r) != vector(o)]
            r["ranks_above"], r["ranks_below"] = " ".join(above) or "none", " ".join(below) or "none"
            r["incomparable_or_tied_with"] = " ".join(o["hypothesis"] for o in mine if o is not r and o["hypothesis"] not in above + below) or "none"
        for r in rows:
            if r["context"] == context and r["state"] != "EVALUATED":
                r["ranks_above"] = r["ranks_below"] = r["incomparable_or_tied_with"] = "not ranked: no data"
    return rows


# ---------------------------------------------------------------- O09, second table: which measurement would change a decision

MEASURES = [
    ("M1", "libraries of GSE183206 before aggregation, and the selections repeated per library", ("Vr", "Pr"), 2, 1, 3, "IMMEDIATE_COMPUTATION",
     "C6-MEASURE against C6-PHOTO", "a contrast that vanishes when recovery per library is controlled", "the authors or the repository hold the files", False),
    ("M2", "an rd10 P21 cohort with cone identity from a reporter, against wild type", ("Pr", "V"), 1, 3, 1, "FUTURE_COLLABORATION",
     "C6-MEASURE against C6-PHOTO; composition against level", "no difference once identity does not use cascade genes", "the G6 reserve, or a new cohort", True),
    ("M3", "cone light response and Gnat2 RNA from the same unit", ("I", "Pr"), 0, 3, 0, "FUTURE_COLLABORATION",
     "C6-PHOTO against C6-MEASURE and against C6-CIRCUIT", "a normal response where the RNA is lower", "a recording laboratory", True),
    ("M4", "regional counts, tissue RNA and cell-resolved RNA from the same animals (contract of D02)", ("V", "Vr", "Pr"), 0, 3, 0, "FUTURE_COLLABORATION",
     "every term of D02; C6-MEASURE against the biological hypotheses", "the bulk difference fully accounted for by counts", "a breeding laboratory", True),
    ("M5", "a flux measure with cone counts in the same animals", ("E", "V"), 0, 3, 0, "FUTURE_COLLABORATION",
     "C6-MET against C6-PHOTO, C6-STRUCT and C6-MEASURE", "normal flux per cone while the response has fallen", "a metabolism laboratory", True),
    ("M6", "outer segment structure and light response of the same cones", ("S", "I"), 0, 3, 0, "FUTURE_COLLABORATION",
     "C6-STRUCT against C6-PHOTO", "a preserved response at a matched loss of structure", "imaging and recording in one preparation", True),
    ("M7", "a damage marker and an energy measure in the same animals over time", ("D", "E"), 0, 3, 0, "FUTURE_COLLABORATION",
     "C6-MET against C6-REDOX", "damage before any fall of energy, or the reverse", "a time course in one colony", True),
    ("M8", "cone current and ganglion cell output of the same retina", ("I", "O"), 0, 3, 0, "FUTURE_COLLABORATION",
     "C6-CIRCUIT against C6-PHOTO and C6-STRUCT", "output that does not follow the current", "a recording laboratory", True),
    ("M9", "wild-type sorted cones of the strain that carries rd1", ("Pr",), 1, 2, 1, "FUTURE_COLLABORATION",
     "strain against genotype in C5-SORTED/1", "the rd1 difference disappears against matched wild type", "the laboratory that made the libraries, or a new sort", True),
    ("M10", "the scan of Cycle 5 repeated with the design keys it did not read", ("Vr",), 3, 1, 3, "IMMEDIATE_COMPUTATION",
     "none directly: it finds cohorts", "an eligible cohort appears", "a new plan; the reserve rules of G6 still apply", False),
]
WEIGHTS = {"equal": (1, 1, 1, 1), "access and cost doubled": (1, 2, 1, 2), "separation doubled": (2, 1, 1, 1)}


def _separated(axes):
    index = [models.AXES.index(a) for a in axes]
    cut = lambda name: {tuple(p[i] for i in index) for p in models.patterns(name, False)}
    return [f"{a} | {b}" for a, b in combinations(models.HYPOTHESES, 2) if not cut(a) & cut(b)]


def measurement_priority():
    rows = []
    for key, what, axes, access, independence, cost, queue, rivals, changer, dependency, collaboration in MEASURES:
        pairs = _separated(axes)
        rows.append(dict(id=key, measurement=what, axes=" + ".join(axes), pairs_separated=len(pairs), pairs="; ".join(pairs) or "none", access=access,
                         independence=independence, relative_cost=cost, queue=queue, rival_predictions=rivals, result_that_would_change_the_choice=changer,
                         access_dependency=dependency, needs_collaboration=collaboration,
                         computational_feasibility="now, once the files exist" if queue == "IMMEDIATE_COMPUTATION" else "after the measurement exists",
                         count_note="" if pairs else "The count is 0 because the toy model has no axis for what this measurement resolves "
                         "(recovery per library, strain, or whether a cohort exists). Its value is not captured by the count.",
                         grade="pairs_separated is an F1 count; the other levels are judgments"))
    vector = lambda r: (r["pairs_separated"], r["access"], r["independence"], r["relative_cost"])
    for r in rows:
        r["dominated_by"] = " ".join(o["id"] for o in rows if o is not r and all(a >= b for a, b in zip(vector(o), vector(r))) and vector(o) != vector(r)) or "none"
        r["on_the_frontier"] = r["dominated_by"] == "none"
    top = max(r["pairs_separated"] for r in rows) or 1
    orders, first_place = {}, {}
    for name, w in WEIGHTS.items():
        score = lambda r: w[0] * F(3 * r["pairs_separated"], top) + w[1] * r["access"] + w[2] * r["independence"] + w[3] * r["relative_cost"]
        ordered = sorted(rows, key=lambda r: (-score(r), r["id"]))
        orders[name] = [r["id"] for r in ordered]
        prev_score, rank = None, 0
        for idx, r in enumerate(ordered, 1):
            sc = score(r)
            if sc != prev_score:
                rank = idx
                prev_score = sc
            r["position_" + name.replace(" ", "_")] = rank
        top_score = score(ordered[0])
        first_place[name] = [r["id"] for r in ordered if score(r) == top_score]
    return rows, dict(frontier=[r["id"] for r in rows if r["on_the_frontier"]], orders=orders, first_place=first_place,
                      first_changes_with_weights=len({tuple(w) for w in first_place.values()}) > 1,
                      note="Tied scores receive the same rank (standard competition ranking). A position is a support for a decision. It is not a probability of success, a power or a cost in money.")


def paths_order():
    sheets = json.loads((STRATEGY / "paths.json").read_text(encoding="utf-8"))["paths"]
    keys = ("decision", "excludes", "independence", "quality", "access", "time", "cost")
    vector = lambda p: tuple(p["levels"][k] for k in keys)
    frontier = [p["id"] for p in sheets if not any(all(a >= b for a, b in zip(vector(o), vector(p))) and vector(o) != vector(p) for o in sheets)]
    sets = {"equal": (1,) * 7, "scientific value doubled": (2, 2, 1, 1, 1, 1, 1), "access, time and cost doubled": (1, 1, 1, 1, 2, 2, 2)}
    orders = {name: [p["id"] for p in sorted(sheets, key=lambda p: (-sum(w * v for w, v in zip(ws, vector(p))), p["id"]))] for name, ws in sets.items()}
    return dict(frontier=frontier, orders=orders, first_changes_with_weights=len({o[0] for o in orders.values()}) > 1,
                queues={q: [p["id"] for p in sheets if p["queue"] == q] for q in ("IMMEDIATE_COMPUTATION", "FUTURE_COLLABORATION")},
                status={p["id"]: p["status"] for p in sheets})


CONTRACTS = {
    "D02": dict(state="BLOCKED, unchanged", requirements=[
        ("independent regional counts of rods and cones", "ABSENT in every open dataset of this repository"),
        ("tissue RNA and cell-resolved RNA from the same animals", "ABSENT"), ("anatomical link between the measures", "ABSENT"),
        ("identity reference that does not use outcome genes", "ABSENT"), ("recovery of each cell class", "ABSENT"),
        ("control of bias", "ABSENT; it can be measured by an independent channel (Z of the rank table) or bounded by a stated radius, which widens the interval"),
        ("justified margin, variance, precision, number of animals and controls", "NOT_SET; the minimum of G6 is not borrowed")]),
    "G6": dict(state="BLOCKED_BY_CUSTODY, unchanged", requirements=[
        ("first eligible reserve, chronology and attestations of the custodian", "PRESERVED; the reserve was not opened and no cohort was substituted"),
        ("rd10 P21 untreated against wild type, whole retina, single-cell RNA", "NOT_CHECKED: checking needs the reserve"),
        ("at least six animals per arm, one litter per animal, pairs of the same sex and batch, balance of sexes", "NOT_CHECKED"),
        ("independent identity, control of selection, coverage, bias, outcomes not yet examined", "NOT_CHECKED"),
        ("every other requirement of the frozen contract", "the frozen contract is the authority and was not edited"),
        ("no replication declared from P23H, rd1 or F1", "HELD: none is declared")]),
}


def questions(audit, g4, geo):
    """The four questions of the mandate, each with the recorded search it rests on."""
    novelty_rows = _rows(PRODUCTS / "O10" / "novelty_matrix.csv")
    claim = [r for r in novelty_rows if r["id"].startswith("N05")]
    measures = json.loads((C5 / "measures" / "measures.json").read_text(encoding="utf-8"))
    done = [g for g in geo if "records" in g]
    first, second = (done + [None, None])[:2]
    seen = lambda g: [f"{x['accession']} ({x['samples']} samples{', already used here' if x['exposed_in_this_repository'] else ''})" for x in g["records"]]
    deposited = [i["item"] for i in g4["items"] if i["state"] == "NOT_DEPOSITED"]
    return [
        dict(question="Are there sorted-cone comparisons on a compatible genetic background?",
             searched=first["query"] if first else "BLOCKED_BY_NETWORK", hits=first["hits"] if first else None, found=seen(first) if first else [],
             answer="UNKNOWN. Of the series returned, the ones already used here compare groups of different strains. The others were read by "
                    "title only, and a title does not state the strain of the control. No record was opened, so none can be called compatible."),
        dict(question="Is there rd10 P21 cone data with identity independent of the outcomes and libraries before aggregation?",
             searched="the frozen screen of Cycle 5 and the pinned record of the open rd10 P21 single-cell series", hits=audit["rows"], found=[],
             answer=f"NOT_FOUND in what was screened: {audit['eligible']} of {audit['rows']} rows are eligible. In the open series {len(deposited)} items "
                    f"are not deposited ({'; '.join(deposited)}), and its cone calls use genes of the cascade. The screen recalled "
                    f"{audit['recall']['share']} known cohorts, so absence in the screen is not absence in the archives."),
        dict(question="Are counts, RNA, metabolism and function linked in the same unit anywhere?",
             searched=second["query"] if second else "BLOCKED_BY_NETWORK", hits=second["hits"] if second else None, found=seen(second) if second else [],
             answer="NOT_FOUND. The extraction of Cycle 5 (C5-MEASURES/3, seven papers) records: '" + measures["missing_table"] + "' The series "
                    "returned by the search were read by title only."),
        dict(question="Are there studies that follow the native function and the fate of cones identified beforehand?",
             searched="C6-NOVELTY/1, the recorded queries of claim N05 (PubMed and Europe PMC)", hits=len(claim),
             found=sorted({f"PMID {r['nearest_pmid']} ({r['reading_extent']})" for r in claim if r["nearest_pmid"]}),
             answer=f"Label of the recorded search for the survival and function claim: {', '.join(sorted({r['label'] for r in claim}))}. Function of "
                    "remaining cones in advanced degeneration is reported by the sources listed. Whether a study follows the same identified cones "
                    "over time was not established by those queries: UNKNOWN."),
    ]


def run(inputs, date, offline=False):
    audit, signals = screen_audit(), json.loads((RESULTS / "C6-SIGNALS-1.json").read_text(encoding="utf-8"))
    g4 = g4_check(inputs)
    try:
        geo = geo_search(date, offline)
    except (ConnectionError, FileNotFoundError) as error:
        geo = [dict(status="BLOCKED_BY_NETWORK", why=str(error))]
    try:
        atlas = hrca(offline)
    except (ConnectionError, FileNotFoundError) as error:
        atlas = dict(source="PMID 41578023", status="BLOCKED_BY_NETWORK", why=str(error), examined_by_cycle6=dict(cells=0, donors=0, cell_types=0, studies=0),
                     expression_tables="NOT_READ", marker_specificity="NOT_COMPUTED")
    edges, network = coexpression(Path(inputs))
    cover, used = coverage(signals, network["groups"], atlas), reuse()
    support, (measures, order), routes = hypothesis_evidence(), measurement_priority(), paths_order()
    write_csv(PRODUCTS / "O08" / "coexpression_edges.csv", edges, list(edges[0]))
    write_csv(PRODUCTS / "O08" / "public_reference_coverage.csv", cover, list(cover[0]))
    write_csv(PRODUCTS / "O08" / "studies_used_more_than_once.csv", used, list(used[0]))
    write_csv(PRODUCTS / "O09" / "hypothesis_evidence.csv", support, list(support[0]))
    write_csv(PRODUCTS / "O09" / "measurement_priority.csv", measures, list(measures[0]))
    contracts = {k: dict(state=v["state"], requirements=[dict(requirement=a, state=b) for a, b in v["requirements"]]) for k, v in CONTRACTS.items()}
    contracts["G4"] = dict(state="BLOCKED, unchanged", check=g4)
    result = dict(id="C6-STRATEGY/2", supersedes="C6-STRATEGY/1", plan="manifests/cycle6/plans/C6-STRATEGY-1.json", state="VERIFIED", date=date,
                  screen=dict(rows=audit["rows"], eligible=audit["eligible"], recall=audit["recall"]["share"], lost_by_step=audit["lost_by_step"]),
                  contracts=contracts, geo_search=geo, questions=questions(audit, g4, geo), human_atlas=atlas, coexpression=network, coverage_rows=len(cover), reused_datasets=len(used),
                  hypothesis_table=dict(rows=len(support), states=dict(Counter(r["state"] for r in support)),
                                        strict_rankings=[f"{r['context']}: {r['hypothesis']} above {r['ranks_above']}" for r in support
                                                         if r.get("ranks_above") not in ("none", "not ranked: no data")]),
                  measurement_table=order, paths=routes, clinical_n=CLINICAL_N)
    write_json(RESULTS / "C6-STRATEGY-2.json", result)
    return result


def write_v2_priorities():
    """Issue C6-STRATEGY/2 (superseding C6-STRATEGY/1) with corrected O09 hypothesis and measurement tables."""
    base = json.loads((RESULTS / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))
    support = hypothesis_evidence()
    measures, order = measurement_priority()
    routes = paths_order()
    write_csv(PRODUCTS / "O09" / "hypothesis_evidence.csv", support, list(support[0]))
    write_csv(PRODUCTS / "O09" / "measurement_priority.csv", measures, list(measures[0]))
    result = dict(base)
    result["id"] = "C6-STRATEGY/2"
    result["supersedes"] = "C6-STRATEGY/1"
    result["hypothesis_table"] = dict(
        rows=len(support),
        states=dict(Counter(r["state"] for r in support)),
        strict_rankings=[f"{r['context']}: {r['hypothesis']} above {r['ranks_above']}" for r in support
                         if r.get("ranks_above") not in ("none", "not ranked: no data")],
    )
    result["measurement_table"] = order
    result["paths"] = routes
    write_json(RESULTS / "C6-STRATEGY-2.json", result)
    return result
