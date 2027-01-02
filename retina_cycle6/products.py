"""The ten products of Cycle 6 in one inventory (`cycle6_products.json`) and the coverage table of gate C6-10.

Row counts are read from the delivered files. Observed rows and simulated rows are counted apart and never added.
"""

import csv
import json

from . import CLINICAL_N, DATA, RESULTS, ROOT
from .util import write_csv, write_json

FOLDER, TARGET, COVERAGE = DATA / "products", DATA / "cycle6_products.json", DATA / "coverage.csv"
STATES = ("PLANNED", "RUNNING", "VERIFIED", "PARTIAL", "BLOCKED", "FAILED")


def _count(path):
    full = ROOT / path
    if not full.is_file():
        return None
    if full.suffix == ".csv":
        with open(full, encoding="utf-8", newline="") as handle:
            return sum(1 for _ in csv.DictReader(handle))
    return 1


SPEC = [
    dict(id="O01", question="Is there a molecular signature of cone dysfunction that holds across contexts and is linked to a measured function?",
         code="retina_cycle6/signals.py", command="python -m retina_cycle6 panels --inputs <folder>", plan="C6-SIGNALS/1", evidence="F2 exploratory, post hoc",
         inputs="the pinned tables of analyses already exposed (exposure register)", reproduction="recomputed from values by sample",
         observed=["manifests/cycle6/products/O01/signature_candidates.csv"], simulated=["manifests/cycle6/products/O01/synthetic_example_F1.json"],
         outputs=["docs/cycle6/SIGNALS.md"], tests="tests/cycle6/test_panels.py", state="PARTIAL",
         components={"descriptive level (direction by context)": "VERIFIED", "out-of-sample level": "VERIFIED, descriptive", "functional level": "BLOCKED: no light response in the same unit as the RNA"},
         verdict="no validated signature; Gnat2 lower in 8 of 10 contexts, a difference of RNA between groups", limitation="No context links RNA to a measured cone function.",
         next_action="a cone light response and RNA from the same unit (M3 of PRIORITIES.md)"),
    dict(id="O02", question="Is the rise of Pde6c evidence of compensation, or do rival explanations fit as well?", code="retina_cycle6/signals.py",
         command="python -m retina_cycle6 panels --inputs <folder>", plan="C6-SIGNALS/1", evidence="F2 exploratory, post hoc",
         inputs="the pinned tables of analyses already exposed", reproduction="recomputed from values by sample",
         observed=["manifests/cycle6/products/O02/compensation_evidence.csv", "manifests/cycle6/products/O02/rival_explanations.csv"], simulated=[],
         outputs=["docs/cycle6/SIGNALS.md"], tests="tests/cycle6/test_panels.py", state="VERIFIED", components={},
         verdict="not described as compensation: the large rise appears only where the two groups are different strains",
         limitation="Genotype, strain and series are one column of the design.", next_action="wild-type cones of the matching strain (M9)"),
    dict(id="O03", question="In what order were events first detected, and in which unit?", code="retina_cycle6/atlas.py", command="python -m retina_cycle6 atlas",
         plan="C6-ATLAS/1", evidence="descriptive; author statements not reanalysed", inputs="manifests/cycle5/measures/CONE_MEASURES.csv (frozen)",
         reproduction="deterministic, offline", observed=["manifests/cycle6/products/O03/events.csv", "manifests/cycle6/products/O03/temporal_edges.csv"], simulated=[],
         outputs=["manifests/cycle6/products/O03/precedence_graph.json", "docs/cycle6/EVIDENCE_ATLAS.md"], tests="tests/cycle6/test_atlas.py", state="VERIFIED", components={},
         verdict="four ordered pairs in rd10, all between different animals; none inside one cone, retina or animal",
         limitation="Every event is cross-sectional; first detection is not biological onset. Evidence rows of earlier cycles are not merged.", next_action="a series that follows identified cones (path 06)"),
    dict(id="O04", question="How do the reading rules behave on tables whose truth is known, and can a mean change without any cell changing?",
         code="retina_cycle6/sim_generator.py; retina_cycle6/sim_evaluator.py; retina_cycle6/models.py", command="python -m retina_cycle6 simulate",
         plan="C6-MODELS/1", evidence="F1, arbitrary units", inputs="none: synthetic tables from new seeds", reproduction="deterministic for the recorded seeds",
         observed=[], simulated=["manifests/cycle6/products/O04/bias_benchmark.csv", "manifests/cycle6/products/O04/mixture_demo.json"],
         outputs=["docs/cycle6/SIMULATION_REPORT.md"], tests="tests/cycle6/test_models.py", state="VERIFIED", components={},
         verdict="no verdict by plan; each rule has a scenario that defeats it in nearly every table", limitation="Synthetic. It tests the reading, not biology.",
         next_action="none inside F1; the separating measurements are in O09"),
    dict(id="O05", question="Is any window of recovery estimable from the lines available?", code="retina_cycle6/atlas.py", command="python -m retina_cycle6 atlas",
         plan="C6-ATLAS/1", evidence="descriptive", inputs="manifests/cycle5/measures/CONE_MEASURES.csv (frozen) and stored results of Cycle 6", reproduction="deterministic, offline",
         observed=["manifests/cycle6/products/O05/recovery_windows.csv"], simulated=[], outputs=["docs/cycle6/EVIDENCE_ATLAS.md"], tests="tests/cycle6/test_atlas.py",
         state="VERIFIED", components={}, verdict="WINDOW_NOT_ESTIMABLE for every model; no line of recovery",
         limitation="Absence of follow-up or of measurement, not evidence that recovery is impossible.", next_action="a cone response before and after in the same unit"),
    dict(id="O06", question="Do molecular profiles group by mechanism across genotypes, or by platform, stage and strain?", code="retina_cycle6/models.py",
         command="python -m retina_cycle6 simulate", plan="C6-MODELS/1", evidence="F2 descriptive", inputs="C5-MEASURES/3 claims and stored results of Cycle 6",
         reproduction="deterministic, offline", observed=["manifests/cycle6/products/O06/mechanism_profiles.csv"], simulated=[],
         outputs=["manifests/cycle6/products/O06/stability_report.json", "docs/cycle6/CAUSAL_MODELS.md"], tests="tests/cycle6/test_models.py", state="PARTIAL",
         components={"descriptive matrix": "VERIFIED", "clustering": "NOT_RUN: no row has three directly measured axes, the criterion of the plan"},
         verdict="descriptive only; no grouping was computed", limitation="Only structure is measured directly in any row.",
         next_action="rows with three directly measured axes"),
    dict(id="O07", question="Which pairs of explanations give the same observations, and what would separate them?", code="retina_cycle6/models.py",
         command="python -m retina_cycle6 simulate", plan="C6-MODELS/1", evidence="F1 for the pairs; published sources placed in the frame are descriptive",
         inputs="none for the pairs; the seven papers of C5-MEASURES/3 for the frame", reproduction="exact arithmetic, deterministic",
         observed=["manifests/cycle6/products/O07/published_sources_in_the_frame.csv"], simulated=["manifests/cycle6/products/O07/identifiability.csv"],
         outputs=["manifests/cycle6/products/O07/survival_function.json", "docs/cycle6/CAUSAL_MODELS.md"], tests="tests/cycle6/test_models.py", state="VERIFIED", components={},
         verdict="in the observed data every pair is indistinguishable; in the toy model (F1) 10 of 15 hypothesis pairs separate under stated assumptions",
         limitation="A toy model; the seven published sources cannot be placed in the survival and function frame.", next_action="the measurements of O09"),
    dict(id="O08", question="What do public references cover, and is any coexpression network supported?", code="retina_cycle6/strategy.py",
         command="python -m retina_cycle6 prioritize --inputs <folder> --offline", plan="C6-STRATEGY/1", evidence="metadata; correlations F2 exploratory, post hoc",
         inputs="the pinned sorted-cone tables; the open-access text of the atlas article; GEO titles", reproduction="deterministic from the cache; the searches are dated",
         observed=["manifests/cycle6/products/O08/public_reference_coverage.csv", "manifests/cycle6/products/O08/coexpression_edges.csv",
                   "manifests/cycle6/products/O08/studies_used_more_than_once.csv"], simulated=[],
         outputs=["docs/cycle6/COHORT_ELIGIBILITY.md"], tests="tests/cycle6/test_strategy.py", state="PARTIAL",
         components={"coverage and register of reuse": "VERIFIED", "correlations across retinas": "VERIFIED; network UNAVAILABLE (no group can reach the threshold)",
                     "expression tables of the human atlas": "BLOCKED: hosts outside the network policy; 0 cells and 0 donors examined"},
         verdict="no network; a correlation across retinas is not coexpression within a cell", limitation="The human atlas was read as metadata only.",
         next_action="aggregate expression tables by cell type from an allowed host"),
    dict(id="O09", question="Which hypothesis is best supported in each context, and which measurement would change a decision?", code="retina_cycle6/strategy.py",
         command="python -m retina_cycle6 prioritize --inputs <folder> --offline", plan="C6-STRATEGY/1", evidence="judgments on stated criteria; no evidence grade",
         inputs="C5-MEASURES/3 claims, stored results of Cycle 6, C6-MODELS/1 for the count of separated pairs", reproduction="deterministic",
         observed=["manifests/cycle6/products/O09/hypothesis_evidence.csv", "manifests/cycle6/products/O09/measurement_priority.csv"], simulated=[],
         outputs=["docs/cycle6/PRIORITIES.md"], tests="tests/cycle6/test_strategy.py", state="VERIFIED", components={},
         verdict="no global ranking; dominance inside each context; the first measurement changes with the weights",
         limitation="Levels are judgments; a position is not a probability.", next_action="repeat the scan with the keys not read (M10), then the paired measurements"),
    dict(id="O10", question="Was each candidate contribution published before, and which article proposal deserves critical reading?", code="retina_cycle6/novelty.py",
         command="python -m retina_cycle6 search --date <date> --offline", plan="C6-NOVELTY/1 and 1a", evidence="literature search; adds no evidence grade",
         inputs="PubMed and Europe PMC through public interfaces; open-access text where available", reproduction="dated queries; the cache replays them offline",
         observed=["manifests/cycle6/products/O10/novelty_matrix.csv"], simulated=[],
         outputs=["manifests/cycle6/products/O10/article_sheets.json", "docs/cycle6/NOVELTY.md", "docs/cycle6/INTERNAL_DRAFT.md"], tests="tests/cycle6/test_novelty.py",
         state="PARTIAL", components={"recorded search and matrix": "VERIFIED", "five article sheets": "VERIFIED", "internal draft": "VERIFIED as an internal draft; not submitted, not published",
                                      "external critical review": "PENDING"},
         verdict="no label of originality; 4 CLOSE_PRIOR_WORK, 2 UNKNOWN, 1 PRIOR_WORK_FOUND, 1 METHOD_KNOWN", limitation="Embase, Scopus, Web of Science, patents and conference abstracts were not searched.",
         next_action="critical reading of proposal B by a person"),
]


def entries():
    out = []
    for s in SPEC:
        assert s["state"] in STATES, s["id"]
        observed = {p: _count(p) for p in s["observed"]}
        simulated = {p: _count(p) for p in s["simulated"]}
        files = s["observed"] + s["simulated"] + s["outputs"]
        out.append(dict(
            id=s["id"], question=s["question"], code=s["code"], command=s["command"], allowed_inputs=s["inputs"], reproduction_level=s["reproduction"],
            technical_state=s["state"], provenance=f"plan {s['plan']} under manifests/cycle6/plans, written before the analysis", evidence_class=s["evidence"], verdict=s["verdict"],
            output_files=files, missing_files=[f for f in files if not (ROOT / f).is_file()], test=s["tests"], limitation=s["limitation"], next_action=s["next_action"],
            source=s["inputs"], rows_observed=sum(v or 0 for k, v in observed.items() if k.endswith(".csv")), rows_simulated=sum(v or 0 for k, v in simulated.items() if k.endswith(".csv")),
            rows_by_file={**observed, **simulated}, components=s["components"] or {"whole product": s["state"]}))
    return out


def coverage(items):
    real = lambda e: "yes: " + str(e["rows_observed"]) + " rows from open data or published lines" if e["rows_observed"] else "not applicable: synthetic by design"
    f1 = {"O01": "yes: synthetic example kept apart", "O02": "yes: association that disappears when groups are separated", "O03": "yes: invented events for the edge rule",
          "O04": "yes: the product itself", "O05": "yes: invented lines for the scale", "O06": "yes: incomplete matrix stays descriptive", "O07": "yes: exact arithmetic of the frame",
          "O08": "yes: invented archive answers and series records", "O09": "yes: dominance and duplication checks", "O10": "yes: validators on invented sheets"}
    support = {"O01": "a difference of RNA between groups; no link to function", "O02": "rival explanations not excluded", "O03": "order between different animals only",
               "O04": "none claimed: F1", "O05": "none: no recovery line", "O06": "descriptive", "O07": "F1 statements of what cannot be told apart", "O08": "no network supported",
               "O09": "judgments, components stored", "O10": "a recorded search; no label of originality"}
    return [dict(product=e["id"], implementation=e["technical_state"], test_F1=f1[e["id"]], execution_on_real_data=real(e), scientific_support=support[e["id"]],
                 gap="; ".join(f"{k}: {v}" for k, v in e["components"].items() if not v.startswith("VERIFIED")) or e["limitation"]) for e in items]


def write():
    items = entries()
    table = coverage(items)
    write_json(TARGET, dict(id="RC6/1 products", schema=1, note="One entry per product. Observed and simulated rows are counted apart.", products=items, clinical_n=CLINICAL_N))
    write_csv(COVERAGE, table, list(table[0]))
    return dict(products=len(items), states={e["id"]: e["technical_state"] for e in items}, missing={e["id"]: e["missing_files"] for e in items if e["missing_files"]})
