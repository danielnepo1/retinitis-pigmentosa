"""C6-ATLAS/1 (front 6C): a queryable atlas of cone states, the order of events (O03) and recovery windows (O05).

Author statements come from the frozen table of C5-MEASURES/3 and are never changed. Numbers computed by this project are kept in
separate rows. Nothing here is a new measurement.
"""

from collections import Counter
from itertools import combinations
import csv
import json
import re

from . import CLINICAL_N, DATA, PLANS, RESULTS, ROOT
from .util import write_csv, write_json

PLAN, PRODUCTS = PLANS / "C6-ATLAS-1.json", DATA / "products"
CLAIMS = ROOT / "manifests" / "cycle5" / "measures" / "CONE_MEASURES.csv"
SOURCES = ROOT / "manifests" / "cycle5" / "measures" / "measures.json"
REUSE_NOTE = ROOT / "docs" / "discovery" / "observatory" / "REVIEW.md"
OBSERVED = ("MEASURED", "QUALITATIVE", "ZERO")
CONE_AXES = ("cell body integrity", "outer segment", "stress", "relative expression", "metabolism", "native cone current")

MODELS = (  # first match wins
    ("AAV PRPF31", dict(key="PRPF31_organoid_AAV", species="human cell lines (no individual record)", variant="PRPF31, patient line, with vector", clock="DIFFERENTIATION_DAYS", tissue="retinal organoid")),
    ("PRPF31 patient line", dict(key="PRPF31_organoid", species="human cell lines (no individual record)", variant="PRPF31, patient line", clock="DIFFERENTIATION_DAYS", tissue="retinal organoid")),
    ("without a disease genotype", dict(key="organoid_no_disease", species="human cell lines (no individual record)", variant="none", clock="DIFFERENTIATION_DAYS", tissue="retinal organoid")),
    ("rd10", dict(key="rd10", species="mouse", variant="Pde6b rd10", clock="POSTNATAL_DAYS", tissue="retina")),
    ("rd1", dict(key="rd1", species="mouse", variant="Pde6b rd1", clock="POSTNATAL_DAYS", tissue="retina")),
    ("P23H", dict(key="P23H", species="mouse", variant="Rho P23H, heterozygous", clock="POSTNATAL_DAYS", tissue="retina")),
)


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def claims():
    with open(CLAIMS, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def model_of(text):
    return next(dict(m) for needle, m in MODELS if needle in text)


def ages(stage):
    """Ages named in a stage text, in days of its own clock. Months are not converted."""
    found = [int(x) * 7 for x in re.findall(r"\bPW(\d+)", stage)] + [int(x) for x in re.findall(r"\bP(\d+)\b", stage)]
    found += [int(x) for x in re.findall(r"\b(?:D|day )(\d+)\b", stage)]
    for group in re.findall(r"((?:\d+, )*\d+(?: and \d+)?) weeks", stage):
        found += [int(x) * 7 for x in re.findall(r"\d+", group)]
    return sorted(set(found))


def value_kind(axis, direction):
    d = direction.strip().lower()
    if axis == "DESIGN" or d == "not applicable":
        return "NOT_APPLICABLE"
    if d.startswith("not reported as a number"):
        return "QUALITATIVE"
    if d.startswith(("not reported", "not measured")):
        return "NOT_MEASURED"
    if d.startswith(("not extracted", "not stated", "named only")):
        return "UNKNOWN"
    if re.fullmatch(r"0(\.0+)?( .*)?", d):
        return "ZERO"
    return "MEASURED"


def state_axis(axis, target, measure):
    cone = target.startswith("cone") or target == "presumptive outer segments"
    if axis == "DESIGN":
        return "design (no state)"
    if measure.startswith("share of captured cells"):
        return "identity"
    if axis == "SOMA_COUNT":
        if cone and ("PNA" in target or "PNA" in measure):
            return "outer segment"
        return "cell body integrity" if cone else "tissue, not cone-specific"
    if axis == "RNA":
        return "relative expression" if "cone" in target else "tissue, not cone-specific"
    if axis == "STRUCTURE":
        if cone and "ultrastructure" in measure:
            return "stress"
        return "outer segment" if cone and "segment" in measure + target else "tissue, not cone-specific"
    if axis == "FUNCTION":
        if target == "cone":
            return "native cone current"
        return "post-synaptic response" if target in ("retinal ganglion cells", "organoid network") else "tissue, not cone-specific"
    return "tissue, not cone-specific"


def scale(target, unit):
    if "cluster" in target or "class" in target:
        return "cell cluster"
    if unit == "cells":
        return "cell"
    if "organoid" in target or "organoid" in unit:
        return "organoid"
    return "whole retina" if "whole retina" in target else "tissue"


DEPOSIT = {"35413909": ("P21", "GSE183206")}  # the single-cell lines of this source, at this stage, are the four deposited libraries (KAR-14)


def _project_rows():
    """Numbers computed by this project, each with the stored file it comes from."""
    signals = json.loads((RESULTS / "C6-SIGNALS-1.json").read_text(encoding="utf-8"))
    sheet = next(g for g in signals["gene_sheets"] if g["gene"] == "Gnat2")
    fall = re.search(r"\(([-+]?\d+\.\d+) log2", sheet["observed"]).group(1)
    rows = [
        dict(id="C6-P01", study="C5-SORTED/1, recomputed by C6-AUDIT/1 and C6-INFLUENCE/1", accession="GSE161622; GSE168503", pmid="33847261",
             model="rd1 (FVB) sorted cones vs BALB/c sorted cones", stage="P21", axis="RNA", target="cone", measure="Gnat2 RNA in 1,000 sorted cones per retina",
             direction=f"lower ({fall} log2)", n="6 retinas per group", unit="retina", linkage="none: no count and no function in the same retinas",
             method="FACS of cones labelled by a viral reporter; RNA-seq", gap="Genotype, strain and series change together.", background="FVB (case); BALB/c (control)",
             file="manifests/cycle6/results/C6-SIGNALS-1.json", verdict="LOWER stays, strain-confounded"),
        dict(id="C6-P02", study="D03-E4, recomputed by C6-AUDIT/1", accession="GSE183206", pmid="35413909", model="rd10 mouse vs wild type", stage="P21", axis="RNA",
             target="cone", measure="contrast of Gnat2 in computational cone calls", direction="below zero in 8 of 8 selections of the same 4 mice",
             n="4 mice, one library each", unit="mouse", linkage="none: no count and no function in the same animals",
             method="single-cell RNA-seq; cone calls from expression", gap="The calls of cones use marker genes of the same cascade. Two mice per group.",
             background="not extracted", file="manifests/cycle6/results/C6-AUDIT-1.summary.json", verdict="D03 stays F2"),
        dict(id="C6-P03", study="TREM2 RNA analysis recorded by the Observatory", accession="GSE183206", pmid="", model="rd10 mouse vs wild type", stage="P21", axis="RNA",
             target="whole retina", measure="a second analysis of the same four libraries", direction="not extracted", n="the same 4 mice", unit="mouse",
             linkage="the same libraries as D03", method="single-cell RNA-seq", gap="A reanalysis of the same series. It adds no animal.",
             background="not extracted", file="docs/discovery/observatory/REVIEW.md", verdict="not a verdict of this cycle"),
    ]
    with open(RESULTS / "panel_sensitivity.csv", encoding="utf-8", newline="") as handle:
        panel = [r for r in csv.DictReader(handle) if r["status"] == "COMPUTED" and ("rd10" in r["contrast"] or "P23H" in r["contrast"])]
    for number, r in enumerate(panel, 4):
        stage = (re.search(r"\bP\d+\b", r["contrast"]) or re.search(r"$", "")).group(0) or "not stated"
        rows.append(dict(id=f"C6-P{number:02d}", study="C5-ARTIFACT/1, recomputed by C6-PANEL/1", accession=r["dataset"], pmid="",
                         model=("rd10 mouse vs wild type" if "rd10" in r["contrast"] else "P23H heterozygous mouse vs wild-type littermates"), stage=stage, axis="RNA",
                         target="whole retina", measure="outcome genes of the cone cascade against reference genes, bulk retina",
                         direction=f"reading A {r['delta_A']}, reading B {r['delta_B']}; {r['token']}", n=f"{r['n_case']} against {r['n_control']}", unit="sample",
                         linkage="none: no count and no function in the same animals", method="bulk RNA, arrays or sequencing as deposited",
                         gap="Whole retina. The reference step and the panel step are of the same sign; the reading depends on the reference.",
                         background="not extracted", file="manifests/cycle6/results/panel_sensitivity.csv", verdict=f"{r['reading_A']} (main reading)"))
    return rows


def observations():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    by_pmid = {s["pmid"]: s for s in sources["sources"].values()}
    consulted = re.search(r"Read on (\d{4}-\d{2}-\d{2})", sources["kind"]).group(1)
    sex = {"TOM": "not stated in the text (TOM-10)", "MUR": "not stated in the text (MUR-16)"}
    out = []
    for origin, rows in (("AUTHOR_STATEMENT", claims()), ("PROJECT_RECALCULATION", _project_rows())):
        for r in rows:
            m, author = model_of(r["model"]), origin == "AUTHOR_STATEMENT"
            kind, axis = value_kind(r["axis"], r["direction"]), state_axis(r["axis"], r["target"], r["measure"])
            found = ages(r["stage"])
            source = by_pmid.get(r["pmid"], {})
            row = dict(
                id=r["id"], origin=origin, study=r.get("citation") or r["study"], version="C5-MEASURES/3" if author else "Cycle 6 stored result",
                pmid=r["pmid"] or "none", doi=r.get("doi", "") or "none",
                accession=r.get("accession") or (DEPOSIT[r["pmid"]][1] if author and DEPOSIT.get(r["pmid"], ("", ""))[0] == r["stage"] else "none"),
                locator=(f"{r['figure']}; line {r['line']}" if author else r["file"]), consulted=consulted if author else "2027-01-01",
                access=(f"open-access text, licence {source.get('license', 'not recorded')}" if author else "public deposit, as recorded in the exposure register"),
                species=m["species"], model=r["model"], model_key=m["key"], variant=m["variant"],
                background=r.get("background") or ("C57BL/6J (wild type named in the model line)" if "C57BL/6J" in r["model"] else "UNKNOWN: not extracted"),
                sex=sex.get(r["id"][:3], "UNKNOWN: not extracted"), stage=r["stage"], age_days=" ".join(map(str, found)) or "UNKNOWN", clock=m["clock"],
                treatment_or_control="as the model line states", tissue=m["tissue"], region="UNKNOWN: not extracted", subtype="UNKNOWN: not extracted",
                sampling_unit=r["unit"], n_biological=r["n"], n_technical="UNKNOWN: not extracted", litter_link=r["linkage"], technology=r["method"],
                scale=scale(r["target"], r["unit"]), reference="the comparison group of the model line", extraction_axis=r["axis"], state_axis=axis,
                target=r["target"], outcome=r["measure"], estimate=r["direction"], value_kind=kind, uncertainty="UNKNOWN: not extracted",
                biases=r["gap"], independence="see relations.csv", contrary_evidence="see temporal_edges.csv and the hypothesis table of O09",
                evidence_class="author statement, read and not reanalysed" if author else "F2, project recalculation: " + r["verdict"],
                limitations=r["gap"], followed_unit="UNKNOWN: the text does not say that one animal or one cell was followed",
            )
            row["missing_fields"] = " ".join(sorted(k for k, v in row.items() if str(v).startswith("UNKNOWN")))
            out.append(row)
    for row in out:
        row["R"] = r_scale(row, out)
    return out


def r_scale(row, rows):
    """The link in time behind one line. A description; it is not an evidence grade."""
    if row["value_kind"] == "NOT_APPLICABLE":
        return "NOT_APPLICABLE"
    if row.get("followed_unit") == "same cell" and row["state_axis"] == "native cone current" and row["value_kind"] in OBSERVED:
        return "R3"
    if row.get("followed_unit") in ("same animal", "same region") and row["value_kind"] in OBSERVED:
        return "R2"
    if row["age_days"] == "UNKNOWN":
        return "R_UNKNOWN"
    mine = set(row["age_days"].split())
    same = [o for o in rows if o["pmid"] == row["pmid"] and o["pmid"] != "none" and mine & set(o["age_days"].split()) and o["value_kind"] in OBSERVED]
    axes = {o["state_axis"] for o in same}
    if "native cone current" in axes and axes & {"outer segment", "cell body integrity"} and row in same:
        return "R1"
    return "R0"


def relation(a, b, proof=None):
    """One of the eight relation types, by the rule of the plan. `proof` is a recorded proof of independence, when one exists."""
    shared = set(re.split(r"; ", a["accession"])) & set(re.split(r"; ", b["accession"])) - {"none"}
    if shared:
        return "SAME_UNIT", "the same deposited libraries; not independent, whoever computed the number"
    if a["pmid"] == b["pmid"] != "none":
        if any("different animals" in x["litter_link"] for x in (a, b)):
            return "SAME_COHORT", "the source says different animals were used: not paired"
        group = lambda x: set(re.findall(r"\(([A-Z]{3}-\d+)\)", x["n_biological"]))
        if a["stage"] == b["stage"] and group(a) & group(b):
            return "SAME_COHORT", "the same groups by the legend; whether the same eyes were used is not stated"
        if set(a["age_days"].split()) & set(b["age_days"].split()) - {"UNKNOWN"} and group(a) & group(b):
            return "SAME_COHORT", "the same groups at a shared age; whether the same eyes were used is not stated"
        return "UNKNOWN", "the text does not say whether the same animals were used"
    if proof:
        return "INDEPENDENT_VERIFIED", proof
    return "CROSS_STUDY", "different sources; not joined by genotype, age or authors"


CRITICAL = {
    frozenset(("MUR-05", "KAR-06")): "A bridge between studies. The PNA label marks segments and does not necessarily count cell bodies.",
    frozenset(("MUR-05", "C6-P02")): "A bridge between studies: the count and the RNA come from different animals in different laboratories.",
    frozenset(("KAR-04", "KAR-06")): "The tomography was taken in other animals and does not pair with the four libraries.",
    frozenset(("C6-P02", "C6-P03")): "A second analysis of the same series does not multiply the sample of D03.",
    frozenset(("KAR-06", "C6-P02")): "The author statement and the project recalculation read the same four libraries: one origin.",
}


def relations(rows):
    live = [r for r in rows if r["value_kind"] in OBSERVED or r["id"] in ("C6-P03", "KAR-04")]
    out = []
    for a, b in combinations(live, 2):
        if a["model_key"] != b["model_key"]:
            continue
        kind, why = relation(a, b)
        out.append(dict(a=a["id"], b=b["id"], model=a["model_key"], axis_a=a["state_axis"], axis_b=b["state_axis"], relation=kind, basis=why,
                        independent="no" if kind != "INDEPENDENT_VERIFIED" else "yes", critical_example=CRITICAL.get(frozenset((a["id"], b["id"])), "")))
    return out


EVENTS = [  # curated readings of the claim lines; ages in days of the model's clock, None when the line gives none
    dict(model="rd10", event="ROD_LOSS", sources=["MUR-12"], last_without=None, first_with=28, basis="a summary sentence of the authors, not a measure of that paper",
         method="results text", unit="none: a statement without n"),
    dict(model="rd10", event="PHOTORECEPTOR_LAYER_THINNING", sources=["ROS-08"], last_without=None, first_with=63,
         basis="thickness at 9 weeks against 3 weeks in rd10; the sentence gives no wild-type value", method="tomography in vivo", unit="3 animals per age group"),
    dict(model="rd10", event="ROD_LOSS", sources=["ROS-10", "ROS-11"], last_without=None, first_with=35,
         basis="one row of somata at 5 weeks in the results, two layers for the same age in another line of the same source (kept as stated)",
         method="histology", unit="not stated"),
    dict(model="rd10", event="MOLECULAR_EXPRESSION_CHANGE", sources=["KAR-06"], last_without=None, first_with=21, basis="one age sampled",
         method="single-cell RNA-seq", unit="cone cells of 4 mice"),
    dict(model="rd10", event="SEGMENT_CHANGE", sources=["MUR-07"], last_without=None, first_with=21, basis="inner segment wider at the first age examined",
         method="whole mounts with a label of segments", unit="6 per group"),
    dict(model="rd10", event="SEGMENT_CHANGE", sources=["KAR-09"], last_without=None, first_with=59, basis="cones without outer segments, reported without a count",
         method="immunofluorescence", unit="not stated"),
    dict(model="rd10", event="CONE_ULTRASTRUCTURE_DAMAGE", sources=["MUR-10"], last_without=None, first_with=42, basis="electron microscopy at one age only",
         method="electron microscopy", unit="not stated"),
    dict(model="rd10", event="LABELLED_CONE_DENSITY_DECREASE", sources=["MUR-05", "MUR-06"], last_without=None, first_with=42,
         basis="density of PNA segment-labelled cells (not cone somata, MUR-03) decreased at P42; P21 called comparable qualitatively without an equivalence test, so last unaffected age is unknown and cell body loss is not established",
         method="whole mounts with a label of segments", unit="6 per group"),
    dict(model="rd10", event="CIRCUIT_RESPONSE_DECREASE", sources=["ROS-06"], last_without=None, first_with=35,
         basis="whole-retina flash response, not isolated from cones; text says amplitude increased until 3 weeks without a wild-type comparison at P21, so last unaffected age is unknown; 'older' is read as the next age examined (5 weeks)",
         method="full-field flash electroretinogram", unit="3 animals per age group"),
    dict(model="P23H", event="PHOTORECEPTOR_LAYER_THINNING", sources=["TOM-03"], last_without=None, first_with=28, basis="one age; rods and cones together",
         method="tomography", unit="eyes"),
    dict(model="P23H", event="SEGMENT_CHANGE", sources=["TOM-05"], last_without=None, first_with=28, basis="stated without n or a measurement",
         method="immunostaining of sections", unit="not stated"),
    dict(model="P23H", event="MOLECULAR_EXPRESSION_CHANGE", sources=["TOM-06"], last_without=None, first_with=49, basis="one age sampled",
         method="single-cell RNA-seq", unit="4 mice per group"),
    dict(model="PRPF31_organoid", event="CAPTURED_CONE_SHARE_CHANGE", sources=["BEL-04", "BEL-05"], last_without=None, first_with=85,
         basis="higher at day 85 and lower at day 285, one pooled library per condition: opposite signs, kept as stated", method="single-cell RNA-seq", unit="pooled library"),
]
NOT_MEASURED = {  # events of the vocabulary with no line, or a line that says none
    "rd10": {"CELL_LOSS": "MUR-05, MUR-06 count PNA segment-labelled cells, not cone somata (MUR-03, MUR-18); KAR-08, KAR-12, ROS-15 report no cone soma count",
             "CONE_CURRENT_REDUCTION": "ROS-16, KAR-11, MUR-14: no response isolated from cones, no electroretinogram", "SUBSTRATE_CHANGE": "no line",
             "OXIDATIVE_STRESS": "no line", "INFLAMMATION": "no line"},
    "P23H": {"CONE_CURRENT_REDUCTION": "TOM-08: no electroretinogram", "CELL_LOSS": "TOM-09: no cone count", "ROD_LOSS": "no count; layer thickness only",
             "SUBSTRATE_CHANGE": "TOM-07 is a transcript, not a flux", "OXIDATIVE_STRESS": "no line", "INFLAMMATION": "no line", "CIRCUIT_RESPONSE_DECREASE": "no line"},
    "PRPF31_organoid": {"CONE_CURRENT_REDUCTION": "BEL-08: photoreceptor activity not evaluated", "CELL_LOSS": "no line", "SEGMENT_CHANGE": "no line"},
}


def events():
    by = {r["id"]: r for r in claims()}
    out = []
    for number, e in enumerate(EVENTS, 1):
        first = by[e["sources"][0]]
        censor = "INTERVAL" if e["last_without"] is not None and e["first_with"] is not None else "LEFT_CENSORED" if e["first_with"] is not None else "RIGHT_CENSORED"
        out.append(dict(id=f"EV{number:02d}", model=e["model"], event=e["event"], clock=model_of(first["model"])["clock"], last_age_without_change=e["last_without"],
                        first_age_with_change=e["first_with"], censoring=censor, method=e["method"], time_resolution="the ages sampled by the source", detection_limit="UNKNOWN: not stated",
                        stage=first["stage"], unit_followed="none: each age is a different group; no unit is followed", sources=" ".join(e["sources"]),
                        pmid=first["pmid"], design="CROSS_SECTIONAL", basis=e["basis"], note="first detection, not biological onset"))
    for model, missing in NOT_MEASURED.items():
        for event, why in sorted(missing.items()):
            out.append(dict(id=f"EV-{model}-{event}", model=model, event=event, clock="", last_age_without_change=None, first_age_with_change=None, censoring="NOT_MEASURED",
                            method="", time_resolution="", detection_limit="", stage="", unit_followed="", sources="", pmid="", design="", basis=why, note=""))
    return out


def edges(table):
    seen, out = [e for e in table if e["censoring"] in ("INTERVAL", "LEFT_CENSORED")], []
    for a, b in combinations(seen, 2):
        if a["model"] != b["model"] or a["clock"] != b["clock"] or a["event"] == b["event"]:
            continue
        before = lambda x, y: y["last_age_without_change"] is not None and x["first_age_with_change"] <= y["last_age_without_change"]
        first, second, kind = (a, b, "BEFORE") if before(a, b) else (b, a, "BEFORE") if before(b, a) else (a, b, "ORDER_INDETERMINATE")
        level = "BETWEEN_AGE_GROUPS" if a["pmid"] == b["pmid"] else "BETWEEN_STUDIES"
        out.append(dict(model=a["model"], first=first["event"], second=second["event"], order=kind, level=level, first_event=first["id"], second_event=second["id"],
                        first_sources=first["sources"], second_sources=second["sources"], relation="inside one source: the same groups at a shared age where the legend says so, other animals at other ages"
                        if level == "BETWEEN_AGE_GROUPS" else "CROSS_STUDY",
                        basis=(f"{first['event']} is reported at day {first['first_age_with_change']}, an age at which {second['event']} is reported unchanged "
                               f"(day {second['last_age_without_change']})" if kind == "BEFORE" else "the intervals overlap or an onset is censored: the order cannot be read"),
                        same_unit="no", causal="no: an order of first detections in different animals"))
    return out


def graph(table, links):
    out = {}
    for model in sorted({e["model"] for e in table}):
        nodes = sorted({e["event"] for e in table if e["model"] == model and e["censoring"] != "NOT_MEASURED"})
        missing = sorted(e["event"] for e in table if e["model"] == model and e["censoring"] == "NOT_MEASURED")
        mine = [l for l in links if l["model"] == model]
        out[model] = dict(nodes=nodes, not_measured=missing,
                          edges=[dict(source=l["first"], target=l["second"], level=l["level"], relation=l["relation"], sources=f"{l['first_sources']} -> {l['second_sources']}")
                                 for l in mine if l["order"] == "BEFORE"],
                          indeterminate=sorted({" | ".join(sorted((l["first"], l["second"]))) for l in mine if l["order"] == "ORDER_INDETERMINATE"}),
                          all_links_indirect=all(l["level"] == "BETWEEN_STUDIES" or l["same_unit"] == "no" for l in mine))
    return out


def state_matrix(rows):
    cells = {}
    for r in rows:
        if r["state_axis"] == "design (no state)":
            continue
        key = (r["model_key"], r["stage"], r["state_axis"], r["scale"])
        cell = cells.setdefault(key, dict(model=key[0], stage=key[1], state_axis=key[2], scale=key[3], lines=0, observed=0, not_measured=0, unknown=0, ids=[], sources=set(), R=set()))
        cell["lines"] += 1
        cell["observed"] += r["value_kind"] in OBSERVED
        cell["not_measured"] += r["value_kind"] == "NOT_MEASURED"
        cell["unknown"] += r["value_kind"] == "UNKNOWN"
        cell["ids"].append(r["id"])
        cell["sources"].add(r["pmid"] if r["pmid"] != "none" else r["accession"])
        cell["R"].add(r["R"])
    return [dict(c, ids=" ".join(c["ids"]), sources=" ".join(sorted(c["sources"])), R=" ".join(sorted(c["R"]))) for _, c in sorted(cells.items())]


RANK = ("SAME_UNIT", "SAME_ANIMAL_OTHER_REGION", "PAIRED_EYES", "SAME_COHORT", "OVERLAP_POSSIBLE", "UNKNOWN", "CROSS_STUDY")


def together(rows, links):
    """For each model and pair of cone axes: the closest documented link between two observed lines."""
    axis_of, out = {r["id"]: r["state_axis"] for r in rows}, []
    for model in sorted({r["model_key"] for r in rows}):
        seen = {r["state_axis"] for r in rows if r["model_key"] == model and r["value_kind"] in OBSERVED}
        for a, b in combinations(CONE_AXES, 2):
            lack = [x for x in (a, b) if x not in seen]
            if lack:
                best, why = "NEVER_MEASURED", "no observed line for: " + ", ".join(lack)
            else:
                kinds = {l["relation"] for l in links if l["model"] == model and {axis_of[l["a"]], axis_of[l["b"]]} == {a, b}}
                best = next((k for k in RANK if k in kinds), "NO_PAIR")
                why = "closest link between any two observed lines of the two axes"
            out.append(dict(model=model, axis_a=a, axis_b=b, closest_link=best, basis=why,
                            same_animal_or_cell="yes" if best in RANK[:3] and a != b else "no"))
    return out


def situations(rows):
    has = lambda model, axis: [r["id"] for r in rows if r["model_key"] == model and r["state_axis"] == axis and r["value_kind"] in OBSERVED]
    models = sorted({r["model_key"] for r in rows} - {"organoid_no_disease"})  # not a disease model (CEL-02, CEL-10)
    molecular = {m: has(m, "relative expression") for m in models if has(m, "relative expression") and not has(m, "native cone current")}
    fewer = [r["id"] for r in rows if ("PNA" in r["outcome"] or "label" in r["outcome"]) and "decreas" in r["estimate"]]
    none = "NOT_OBSERVED_IN_THE_ATLAS"
    return [
        dict(situation="function preserved", found=none, lines=""),
        dict(situation="stress with residual function", found=none, lines=""),
        dict(situation="molecular change without a measured function", found="OBSERVED" if molecular else none,
             lines="; ".join(f"{m}: {' '.join(v)}" for m, v in molecular.items())),
        dict(situation="dysfunction with demonstrated viability", found=none, lines=""),
        dict(situation="cell present without a detectable response", found=none, lines=""),
        dict(situation="recovery observed", found=none, lines=""),
        dict(situation="fewer labelled cells (the loss of a label is not classed as death)", found="OBSERVED" if fewer else none, lines=" ".join(fewer)),
        dict(situation="loss confirmed by a count of cell bodies", found=none, lines=""),
    ]


WINDOWS = [  # what the lines say about recovery, model by model; every id is a line of the atlas
    dict(model="rd10", viability=["KAR-09", "MUR-06"], viability_text="cones present at day 59, without outer segments and without a count; labelled cones fewer at day 42",
         function=["ROS-06", "ROS-16"], function_text="whole-retina flash response abolished at later ages; no response isolated from cones", interventions="none in these lines",
         signal="NOT_MEASURED", missing_link="a cone response measured in the same unit before and after a change"),
    dict(model="P23H", viability=["TOM-06", "TOM-09"], viability_text="cone cells captured at day 49; no cone count in the text", function=["TOM-08"],
         function_text="no electroretinogram in the text", interventions="none in these lines", signal="NOT_MEASURED", missing_link="any functional measure of cones"),
    dict(model="rd1", viability=["C6-P01"], viability_text="1,000 cones sorted per retina at day 21", function=[], function_text="no light response in the same retinas",
         interventions="none in the groups compared here", signal="NOT_MEASURED", missing_link="any functional measure, and a wild type of the matching strain"),
    dict(model="PRPF31_organoid", viability=["BEL-04", "BEL-05"], viability_text="cells classed as cones captured at days 85 and 285, one pooled library per condition",
         function=["BEL-08"], function_text="photoreceptor activity not evaluated, as the authors state", interventions="none in these lines", signal="NOT_MEASURED",
         missing_link="a measure of photoreceptor activity, replicated lines and an isogenic control"),
    dict(model="PRPF31_organoid_AAV", viability=["ELI-06", "ELI-07"], viability_text="no cone-specific result; the authors state that lost cells are not recovered",
         function=["ELI-05"], function_text="spiking of ganglion cells under pulsed light, not extracted", interventions="vector delivery at day 180, as described by the authors (ELI-03)",
         signal="NOT_EXTRACTED", missing_link="the state of photoreceptors before delivery: reversal and prevention cannot be told apart"),
]


def windows(rows):
    by = {r["id"]: r for r in rows}
    out = []
    for w in WINDOWS:
        mine = [r for r in rows if r["model_key"] == w["model"] and r["value_kind"] in OBSERVED and r["state_axis"] in CONE_AXES + ("identity",)]
        sampled = sorted({int(a) for r in mine for a in r["age_days"].split() if a.isdigit()})
        gaps = [f"{a} to {b}" for a, b in zip(sampled, sampled[1:])]
        assert all(i in by for i in w["viability"] + w["function"]), w["model"]
        out.append(dict(model=w["model"], clock=mine[0]["clock"] if mine else "", ages_with_a_cone_observation=" ".join(map(str, sampled)) or "none",
                        first_stage_with_documented_recovery="none", last_stage_with_documented_recovery="none",
                        last_observation_of_viability=w["viability_text"], viability_lines=" ".join(w["viability"]), function=w["function_text"],
                        function_lines=" ".join(w["function"]) or "none", earlier_worsening_measured_in_the_same_unit="no", recovery_observed="NO_LINE_OF_RECOVERY",
                        response_direction="not applicable: no recovery line", signal_nature=w["signal"], interventions_described_by_the_authors=w["interventions"],
                        intervals_without_data="; ".join(gaps + [f"before {sampled[0]}", f"after {sampled[-1]}"]) if sampled else "every interval",
                        absence_is="absence of follow-up or of measurement, not a confirmed loss of the capacity to recover",
                        R=" ".join(sorted({r["R"] for r in mine})) or "R_UNKNOWN", window="WINDOW_NOT_ESTIMABLE", missing_link=w["missing_link"]))
    return out


def profiles(rows):
    """Sheets for the Explorer. Each line names its source; a sheet built from several experiments says so."""
    by = {r["id"]: r for r in rows}
    spec = {
        "rd10, day 21": dict(model="rd10", stage="P21", lines={"cell body integrity": ["MUR-05"], "outer segment": ["MUR-07"], "GNAT2": ["KAR-06", "C6-P02"],
                                                                "metabolism": [], "function": ["ROS-06", "ROS-16"], "recovery": []}),
        "rd10, day 42": dict(model="rd10", stage="P42", lines={"cell body integrity": ["MUR-06"], "outer segment": ["MUR-07", "MUR-10"], "GNAT2": [], "metabolism": [],
                                                                "function": ["ROS-06", "ROS-16"], "recovery": []}),
        "P23H, week 7": dict(model="P23H", stage="PW7", lines={"cell body integrity": ["TOM-09"], "outer segment": ["TOM-05"], "GNAT2": ["TOM-06"], "metabolism": ["TOM-07"],
                                                                "function": ["TOM-08"], "recovery": []}),
        "rd1 sorted cones, day 21": dict(model="rd1", stage="P21", lines={"cell body integrity": [], "outer segment": [], "GNAT2": ["C6-P01"], "metabolism": [],
                                                                            "function": [], "recovery": []}),
    }
    note = {"TOM-06": "the line names gene groups of the cascade, not Gnat2 by name", "TOM-07": "a transcript of one enzyme, not a flux",
            "ROS-06": "whole retina, not isolated from cones", "MUR-05": "a label of segments, not a count of cell bodies"}
    out = {}
    for name, s in spec.items():
        lines, sources = [], set()
        for field, ids in s["lines"].items():
            if not ids:
                lines.append(dict(field=field, value="NOT_MEASURED in the atlas for this model and stage", source="none", line="none", origin="none", note=""))
            for i in ids:
                r = by[i]
                sources.add(r["pmid"] if r["pmid"] != "none" else r["accession"])
                lines.append(dict(field=field, value=f"{r['outcome']}: {r['estimate']}", source=r["study"], line=i, origin=r["origin"], note=note.get(i, "")))
        out[name] = dict(model=s["model"], stage=s["stage"], lines=lines, experiments=len(sources), lines_from_different_experiments=len(sources) > 1,
                         warning="A composite sheet. Its lines come from different experiments and animals. It is not the observed trajectory of one cell."
                         if len(sources) > 1 else "One source. Whether its lines come from the same animals is not stated.",
                         missing=[l["field"] for l in lines if l["source"] == "none"])
    return out


RECOVERY_KINDS = {
    "preservation by a change in the rate of loss": "a slope that differs over time in the same unit",
    "partial recovery by an initial gain": "a gain at the start with the same later rate of loss",
    "sustained recovery": "an earlier worsening, a later improvement and its persistence in the same unit",
    "replacement of cells": "new cells in place of lost ones; not a recovery of the survivors",
    "compensation by the circuit": "a change downstream with the cone current unchanged",
    "assisted vision": "a response with a device or a vector; it does not establish restoration of the native cone current",
}


def recovery_kinds():
    records = json.loads((PRODUCTS / "O10" / "records.json").read_text(encoding="utf-8"))
    records = records["records"] if isinstance(records, dict) and "records" in records else records
    by = {str(r.get("pmid")): r for r in (records.values() if isinstance(records, dict) else records)}
    named = [dict(pmid=k, title=by[k]["title"], extent="title confirmed in PubMed by C6-NOVELTY/1; content not extracted; no line of the atlas")
             for k in ("36977418", "42842903", "28712537") if k in by]
    return dict(kinds=[dict(kind=k, needs=v, lines_in_the_atlas=0) for k, v in RECOVERY_KINDS.items()], records_named_not_extracted=named)


def overlap(rows):
    observatory = json.loads((ROOT / "manifests" / "discovery" / "observatory" / "sources.json").read_text(encoding="utf-8"))
    records = json.loads((PRODUCTS / "O10" / "records.json").read_text(encoding="utf-8"))
    records = records["records"] if isinstance(records, dict) and "records" in records else records
    novelty = {str(r.get("pmid")) for r in (records.values() if isinstance(records, dict) else records)}
    seven = sorted({r["pmid"] for r in rows if r["origin"] == "AUTHOR_STATEMENT"})
    seen = {str(p.get("pmid")) for p in observatory["papers"]}
    text = REUSE_NOTE.read_text(encoding="utf-8").splitlines()
    line = next((n for n, t in enumerate(text, 1) if "TREM2" in t and "GSE183206" in t), None)
    return dict(sources_of_the_claims=seven, also_in_the_observatory_index=sorted(set(seven) & seen), also_confirmed_in_c6_novelty=sorted(set(seven) & novelty),
                reuse_note=f"docs/discovery/observatory/REVIEW.md:{line}" if line else "not found",
                counting_rule="Each paper and each deposited series counts once. A press report, a preprint and the final article are one origin, "
                              "and a second analysis of a series is not a replication.")


def run():
    rows = observations()
    links, table = relations(rows), events()
    order, matrix, pairs, wins, sheets = edges(table), state_matrix(rows), together(rows, links), windows(rows), profiles(rows)
    web = graph(table, order)
    folder = PRODUCTS / "atlas"
    write_csv(folder / "observations.csv", rows, list(rows[0]))
    write_csv(folder / "relations.csv", links, list(links[0]))
    write_csv(folder / "state_matrix.csv", matrix, list(matrix[0]))
    write_csv(folder / "never_measured_together.csv", pairs, list(pairs[0]))
    write_json(folder / "cone_profiles.json", dict(id="C6-ATLAS/2 profiles", supersedes="C6-ATLAS/1 profiles", profiles=sheets, clinical_n=CLINICAL_N))
    write_csv(PRODUCTS / "O03" / "events.csv", table, list(table[0]))
    write_csv(PRODUCTS / "O03" / "temporal_edges.csv", order, list(order[0]))
    write_json(PRODUCTS / "O03" / "precedence_graph.json", dict(id="C6-ATLAS/2 graph", supersedes="C6-ATLAS/1 graph", graphs=web, clinical_n=CLINICAL_N))
    write_csv(PRODUCTS / "O05" / "recovery_windows.csv", wins, list(wins[0]))
    levels = Counter(l["level"] for l in order if l["order"] == "BEFORE")
    result = dict(
        id="C6-ATLAS/2", supersedes="C6-ATLAS/1", plan="manifests/cycle6/plans/C6-ATLAS-1.json", state="VERIFIED", grade=plan()["grade"],
        observations=dict(rows=len(rows), by_origin=dict(Counter(r["origin"] for r in rows)), by_value_kind=dict(Counter(r["value_kind"] for r in rows)),
                          by_state_axis=dict(Counter(r["state_axis"] for r in rows)),
                          axes_without_any_observed_line=sorted(set(plan()["state_axes"]) - {r["state_axis"] for r in rows if r["value_kind"] in OBSERVED}),
                          R=dict(Counter(r["R"] for r in rows))),
        relations=dict(rows=len(links), by_type={k: sum(l["relation"] == k for l in links) for k in plan()["relations"]["types"]},
                       critical_examples=[dict(pair=f"{l['a']} | {l['b']}", relation=l["relation"], note=l["critical_example"]) for l in links if l["critical_example"]]),
        matrix=dict(cells=len(matrix), pairs=len(pairs), closest_link=dict(Counter(p["closest_link"] for p in pairs)),
                    pairs_in_the_same_animal_or_cell=sum(p["same_animal_or_cell"] == "yes" for p in pairs)),
        situations=situations(rows),
        events=dict(rows=len(table), by_censoring=dict(Counter(e["censoring"] for e in table)), followed_units=0),
        edges=dict(rows=len(order), by_order=dict(Counter(l["order"] for l in order)),
                   before_by_level={k: levels.get(k, 0) for k in plan()["events"]["levels"]},
                   before=[f"{l['model']}: {l['first']} before {l['second']} ({l['level']}; {l['first_sources']} -> {l['second_sources']})" for l in order if l["order"] == "BEFORE"]),
        graphs={k: dict(nodes=len(v["nodes"]), edges=len(v["edges"]), indeterminate=len(v["indeterminate"]), all_links_indirect=v["all_links_indirect"]) for k, v in web.items()},
        windows=dict(rows=len(wins), by_window=dict(Counter(w["window"] for w in wins)), recovery_lines=sum(w["recovery_observed"] != "NO_LINE_OF_RECOVERY" for w in wins)),
        recovery_kinds=recovery_kinds(),
        profiles={k: dict(experiments=v["experiments"], composite=v["lines_from_different_experiments"], missing=v["missing"]) for k, v in sheets.items()},
        overlap=overlap(rows),
        expectation_of_the_plan=dict(stated=plan()["stated_before"],
                                     held=levels.get("SAME_CONE", 0) + levels.get("SAME_RETINA", 0) + levels.get("SAME_ANIMAL", 0) == 0
                                     and not any(r["R"] in ("R2", "R3") for r in rows) and all(w["window"] == "WINDOW_NOT_ESTIMABLE" for w in wins)),
        clinical_n=CLINICAL_N)
    write_json(RESULTS / "C6-ATLAS-2.json", result)
    return result


def window_status(worsening_in_unit, later_improvement, sustained=False, same_unit=True):
    """The recovery rule of the plan on four facts. Residual function, a lost follow-up or one isolated gain estimate no window and no limit."""
    if not same_unit:
        return "WINDOW_NOT_ESTIMABLE", "the earlier and the later measure are not from the same unit"
    if not worsening_in_unit:
        return "WINDOW_NOT_ESTIMABLE", "no earlier worsening measured in the unit: a later value alone is residual function or one gain, not recovery"
    if not later_improvement:
        return "WINDOW_NOT_ESTIMABLE", "no later improvement measured in the unit: the follow-up ends, which is not a limit of irreversibility"
    return ("CANDIDATE_WINDOW_SUSTAINED" if sustained else "CANDIDATE_WINDOW_ONE_OBSERVATION"), "limits of observation only; not a biological threshold of irreversibility"
