"""Build the local Cone State Explorer: one HTML file, no network, no telemetry, data taken from the verified tables.

The page never writes anything. Its synthetic bench (F1) computes in the browser and cannot change an observed record.
"""

import csv
import json

from . import CLINICAL_N, DATA, DOCS, RESULTS
from .gates import GATES

TEMPLATE, TARGET, PRODUCTS = __file__.replace("explorer.py", "explorer_template.html"), DOCS / "explorer" / "index.html", DATA / "products"

THREE = {  # for each product: what was observed, what was inferred, what was not measured
    "O01": ("Gnat2 RNA is lower in 8 of 10 contexts.", "Nothing about protein activity or light response: RNA between groups only.", "A cone light response in the same unit as the RNA."),
    "O02": ("Pde6c is much higher only where the two groups are different strains; it is lower in the second sorted model and in the single-cell rd10 data.",
            "No compensation is inferred; strain and genotype cannot be told apart in that contrast.", "Wild-type cones of the matching strain."),
    "O03": ("In rd10, a change of cone RNA and of the inner segment is reported at day 21, when the density of labelled cones is called comparable.",
            "An order of first detections between different animals. Not an order inside one cone, and not a cause.", "Any unit followed over time."),
    "O04": ("Nothing observed: synthetic tables in arbitrary units.", "A mean can fall by 57.14 per cent with no cell changing; each reading rule has a scenario that defeats it.", "Not applicable: F1."),
    "O05": ("No line of recovery in any model of this atlas.", "Nothing: every window is WINDOW_NOT_ESTIMABLE.", "An earlier worsening and a later improvement measured in the same unit."),
    "O06": ("18 profile rows; only structure is measured directly in any row.", "No grouping was computed: the criterion of the plan was not met.", "Rows with three directly measured axes."),
    "O07": ("None of the seven published sources gives a cone count and a cone response from the same unit.",
            "Survival-only and response-only changes give the same output in the toy model; 10 of 15 hypothesis pairs separate only under stated assumptions.",
            "The separating measurements listed in the priorities."),
    "O08": ("84 correlations across retinas in sorted-cone libraries; the human atlas read as metadata only (0 cells examined).",
            "No network: with six retinas no pair can reach the threshold after correction.", "Aggregate expression tables by cell type; paired observations inside one cell."),
    "O09": ("13 of 24 hypothesis-by-context cells have at least one source; 11 have none.", "Ranks by dominance inside one context; positions are not probabilities.",
            "The measurements on the frontier of the second table."),
    "O10": ("21 dated queries; 76 confirmed records.", "Labels of prior work: 4 close, 2 unknown, 1 found, 1 method known. No label of originality.", "Embase, Scopus, Web of Science, patents, conference abstracts; critical reading by a person."),
}
LIMITS = [
    "Research use only. No diagnosis, prognosis, dosing or treatment advice. clinical_n = 0.",
    "F1 is synthetic and says nothing new about biology. F2 is a retrospective reading of data collected by others. Nothing here is F3 or F4.",
    "RNA is not protein activity, and neither is a light response. A thicker retina is not a retina that sees.",
    "Author statements were read, not reanalysed. Project numbers sit in separate rows.",
    "No spatial information was extracted from these sources. The gap is shown; nothing is interpolated and no retina is drawn.",
    "Animal ages are not converted to human time.",
    "The atlas reads seven papers and six project rows. Evidence rows recorded by earlier cycles (for example light responses of degenerating rd10 cones, PMID 36977418) are not merged into it.",
]


def _csv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def data():
    signals, influence = _json(RESULTS / "C6-SIGNALS-1.json"), _json(RESULTS / "C6-INFLUENCE-1.json")
    atlas = _json(RESULTS / "C6-ATLAS-2.json") if (RESULTS / "C6-ATLAS-2.json").is_file() else _json(RESULTS / "C6-ATLAS-1.json")
    strategy = _json(RESULTS / "C6-STRATEGY-2.json") if (RESULTS / "C6-STRATEGY-2.json").is_file() else _json(RESULTS / "C6-STRATEGY-1.json")
    products = _json(DATA / "cycle6_products.json")["products"]
    panels = _csv(RESULTS / "panel_sensitivity.csv")
    done = [p for p in panels if p["status"] == "COMPUTED"]
    gnat2 = signals["direction_stability"]["Gnat2"]
    sizes = influence["I2_gene_subsets"]["by_size"].values()
    below, subsets = sum(s["primary_below_zero"] for s in sizes), sum(s["subsets"] for s in sizes)
    keep = ("id", "origin", "study", "pmid", "accession", "locator", "species", "model_key", "variant", "stage", "state_axis", "value_kind", "outcome", "estimate",
            "n_biological", "sampling_unit", "technology", "biases", "evidence_class", "R", "missing_fields")
    observations = [{k: r[k] for k in keep} for r in _csv(PRODUCTS / "atlas" / "observations.csv") if r["state_axis"] != "design (no state)"]
    home = [
        dict(q="Which signals persist?",
             a=f"Gnat2 RNA is lower in {gnat2['LOWER']} of {gnat2['LOWER'] + gnat2['HIGHER'] + gnat2['NOT_COMPUTABLE'] + gnat2['ZERO']} contexts, and lower relative to the identity genes "
               f"in {gnat2['relative_LOWER']} of {gnat2['relative_LOWER'] + gnat2['relative_HIGHER']} where that can be computed. It is a difference of RNA between groups."),
        dict(q="Which depend on the markers?",
             a=f"In whole retina the reference genes explain more of the change than the outcome genes in {sum(p['token'] == 'REFERENCE_DOMINANT' for p in done)} of {len(done)} contrasts. "
               f"In sorted rd1 cones the sign of the panel depends on the genes kept: {below} of {subsets} gene subsets are below zero and the rest are not."),
        dict(q="Which observations are missing?",
             a=f"{strategy['hypothesis_table']['states']['INSUFFICIENT_DATA']} of {strategy['hypothesis_table']['rows']} hypothesis-by-context cells have no source. "
               f"Pairs of cone measures documented in the same animal or cell: {atlas['matrix']['pairs_in_the_same_animal_or_cell']} (for {atlas['matrix']['closest_link'].get('UNKNOWN', 0)} pairs the link is not stated). No context has a cone light response in the unit of its RNA."),
        dict(q="Is there direct evidence of reversibility?",
             a=f"No. {atlas['windows']['rows']} models, {atlas['windows']['recovery_lines']} lines of recovery; every window is WINDOW_NOT_ESTIMABLE. "
               "This is absence of measurement, not evidence that recovery is impossible."),
    ]
    frame = _json(PRODUCTS / "O07" / "survival_function.json")
    exact = lambda v: v["exact"] if isinstance(v, dict) and "exact" in v else v
    return dict(
        meta=dict(id="RC6/1 Cone State Explorer", grades="F1 (synthetic) and F2 (retrospective) only", clinical_n=CLINICAL_N,
                  source="built by `python -m retina_cycle6 explorer` from the verified tables under manifests/cycle6"),
        home=home, limits=LIMITS,
        products=[dict(id=p["id"], question=p["question"], state=p["technical_state"], evidence=p["evidence_class"], verdict=p["verdict"], command=p["command"],
                       components=p["components"], files=p["output_files"], test=p["test"], limitation=p["limitation"], next=p["next_action"],
                       rows_observed=p["rows_observed"], rows_simulated=p["rows_simulated"], observed=THREE[p["id"]][0], inferred=THREE[p["id"]][1], missing=THREE[p["id"]][2])
                  for p in products],
        observations=observations,
        matrix=_csv(PRODUCTS / "atlas" / "state_matrix.csv"),
        together=[p for p in _csv(PRODUCTS / "atlas" / "never_measured_together.csv") if p["closest_link"] != "NEVER_MEASURED"],
        together_summary=atlas["matrix"],
        panels=[{k: p[k] for k in ("dataset", "contrast", "n_case", "n_control", "status", "delta_A", "delta_B", "delta_C", "reference_step", "panel_step", "token",
                                   "reading_A", "reading_B", "reading_C")} for p in panels],
        genes=[dict(gene=g["gene"], difference=g["difference"], n=f"{g['n']['case']} against {g['n']['control']} retinas", p=g["p"]["exact"], p_holm=g["p_holm_of_12"]["exact"])
               for g in influence["I5_per_gene"]],
        genes_note=f"{influence['label'] if isinstance(influence.get('label'), str) else 'Sorted cones, rd1 against BALB/c'}. Unit: retina. Genotype, strain and series change together. "
                   f"{below} of {subsets} gene subsets of the panel are below zero.",
        removal=[dict(panel=name, removal=kind, removals=v["removals"], low=v["range"][0], high=v["range"][1], at_or_above_zero=v["at_or_above_zero"])
                 for name, block in influence["I4_retina_removal"].items() if isinstance(block, dict) for kind, v in block.items() if isinstance(v, dict) and "range" in v],
        reuse=_csv(PRODUCTS / "O08" / "studies_used_more_than_once.csv"),
        hypotheses=_csv(PRODUCTS / "O09" / "hypothesis_evidence.csv"), measures=_csv(PRODUCTS / "O09" / "measurement_priority.csv"),
        events=[e for e in _csv(PRODUCTS / "O03" / "events.csv")], edges=_csv(PRODUCTS / "O03" / "temporal_edges.csv"),
        windows=_csv(PRODUCTS / "O05" / "recovery_windows.csv"), profiles=_json(PRODUCTS / "atlas" / "cone_profiles.json")["profiles"],
        frame=dict(conditions=[{k: exact(v) for k, v in c.items()} for c in frame["conditions"]],
                   counterexamples=[{k: exact(v) for k, v in c.items()} for c in frame["counterexamples"]], assumptions=frame["assumptions"], units=frame["units"]),
        mixture=_json(PRODUCTS / "O04" / "mixture_demo.json"),
        gates=[dict(gate=g[0], name=g[1], status=g[2], reason=g[3], page=g[4]) for g in GATES],
    )


def build():
    payload = json.dumps(data(), sort_keys=True, ensure_ascii=False).replace("</", "<\\/")
    from pathlib import Path
    page = Path(TEMPLATE).read_text(encoding="utf-8")
    assert page.count("/*DATA*/") == 1
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(page.replace("/*DATA*/", payload), encoding="utf-8")
    return dict(file=str(TARGET.relative_to(DOCS.parent.parent)), bytes=TARGET.stat().st_size)
