"""The closing pages of Cycle 6: FINAL_REPORT.md, PLAIN_LANGUAGE.md, NEGATIVE_RESULTS.md and VERIFICATION.md.

Numbers are read from the stored results at build time. The four plain answers are the same object the Explorer shows.
"""

import csv
import json

from . import DATA, DOCS, RESULTS, ROOT
from .gates import GATES

VERIFICATION = DATA / "verification.json"
NOT_COMPLETE = [
    "An independent audit has not happened. Every check in this cycle was run by the party that wrote the code and knew the results.",
    "O01: the functional level is blocked. No dataset read in this cycle holds a cone light response in the unit of its RNA.",
    "O06: clustering was not run. No row has three directly measured axes, the criterion of the plan.",
    "O08: the expression tables of the human atlas were not read (hosts outside the network policy); 0 cells and 0 donors were examined.",
    "O10: the draft has not been read critically by a person. The search did not cover Embase, Scopus, Web of Science, patents or conference abstracts.",
    "Audit: three targets stay blocked (the P23H execution and the Mueller report by access; CONE-M1/1 with its sealed seed by custody).",
    "Atlas: the 40 evidence rows of the Observatory audit of an earlier cycle (`docs/discovery/observatory/audit/Evidence.csv`) were not merged. One of them (row RESIDUAL, PMID 36977418) records light responses of degenerating rd10 cones, so 'no observed line' for an axis refers to the sources of this atlas only.",
    "Explorer: flows ran in a headless browser; a visual review by a person is pending.",
]


def _csv(path):
    with open(ROOT / path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def _table(header, rows):
    clean = lambda v: str(v).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(clean(c) for c in r) + " |" for r in rows])


def context():
    from . import explorer, manuscript, products
    f = manuscript.facts()
    strategy = _json("manifests/cycle6/results/C6-STRATEGY-2.json") if (ROOT / "manifests/cycle6/results/C6-STRATEGY-2.json").is_file() else _json("manifests/cycle6/results/C6-STRATEGY-1.json")
    atlas = _json("manifests/cycle6/results/C6-ATLAS-2.json") if (ROOT / "manifests/cycle6/results/C6-ATLAS-2.json").is_file() else _json("manifests/cycle6/results/C6-ATLAS-1.json")
    models = _json("manifests/cycle6/results/C6-MODELS-2.json") if (ROOT / "manifests/cycle6/results/C6-MODELS-2.json").is_file() else _json("manifests/cycle6/results/C6-MODELS-1.json")
    ident = _csv("manifests/cycle6/products/O07/identifiability.csv")
    hyp = [r for r in ident if r["pair"].count("C6-") == 2]
    measures = {r["id"]: r for r in _csv("manifests/cycle6/products/O09/measurement_priority.csv")}
    edges = [e for e in _csv("manifests/cycle6/products/O03/temporal_edges.csv") if e["order"] == "BEFORE"]
    notes = _json("manifests/cycle6/products/O10/nearest_studies.json")["claims"]
    return dict(f=f, strategy=strategy, atlas=atlas, models=models, measures=measures, edges=edges, notes=notes, items=products.entries(), coverage=products.coverage(products.entries()),
                home=explorer.data()["home"], pairs=len(hyp), separable=sum(r["status"] == "DISTINGUISHABLE_UNDER_ASSUMPTIONS" for r in hyp),
                inconclusive=sum(r["status"] == "INCONCLUSIVE_BY_UNCERTAINTY" for r in hyp), open_data=sorted({r["in_open_data"] for r in ident}),
                panel=_json("manifests/cycle6/results/C6-PANEL-1.json"), influence=_json("manifests/cycle6/results/C6-INFLUENCE-1.json"))


def answers(c):
    f, s, a, m = c["f"], c["strategy"], c["atlas"], c["measures"]
    tokens = c["influence"]["summary_tokens"]
    frontier = s["measurement_table"]["frontier"]
    orders = s["measurement_table"]["orders"]
    first_place = s["measurement_table"].get("first_place", {k: [v[0]] for k, v in orders.items()})
    name = lambda key: f"{key} ({m[key]['measurement']})"
    names = lambda keys: " and ".join(name(k) for k in keys)
    return [
        ("01", "Does the relative Gnat2 signal persist in the recorded selections, and what does it say about protein activity?",
         f"It persists as RNA. Gnat2 is lower in {f['gnat2_lower']} of {f['gnat2_total']} contexts and lower relative to the identity genes in {f['gnat2_rel']} of {f['gnat2_rel_total']} where that can be computed. "
         f"In sorted rd1 cones the log2 difference is {f['d_gnat2']} (exact p {f['p_gnat2']}, {f['h_gnat2']} after correction), and {f['second_gnat2']} in the second sorted model ({f['second_n']} retinas, exact p {f['second_p']}). "
         "In the rd10 single-cell data the adjusted difference is below zero in 8 of 8 selections, which are 8 readings of the same 4 mice and count once. "
         "About protein activity it says nothing: no context measured the protein, its activity or a light response in the unit of the RNA."),
        ("02", "How much of the change in C5-ARTIFACT comes from the reference, how much from the panel, and how much cannot be computed?",
         f"Between the registered reading and the identity-only reading, the reference step is the larger one in {f['reference_dominant']} of {f['contrasts']} contrasts and both steps are negative in {f['both_negative']} of {f['contrasts']}. "
         f"No step is below 1/20 after correction (smallest corrected p {f['smallest_holm']}). What cannot be computed: the true share due to cell composition, because no series holds an independent count of cones; "
         "and any gene a platform does not measure (listed by contrast in the column `genes_not_usable` of `panel_sensitivity.csv`). The verdicts of C5-ARTIFACT/1 stay as recorded."),
        ("03", "Does the sorted-cone result depend on opsins, genetic background, selection or composition?",
         f"Demonstrated by arithmetic: the sign of the six-gene panel depends on the genes kept ({f['below']} of {f['subsets']} subsets below zero; opsin-dependent: {str(tokens['OPSIN_DEPENDENT']).lower()}; "
         f"mixed directions: {str(tokens['MIXED_DIRECTIONS']).lower()}) and does not depend on which retinas are kept ({f['one_retina_up']} of {f['one_retina']} single removals at or above zero). "
         f"Pde6c differs by {f['d_pde6c']} and Opn1sw by {f['d_opn1sw']}. Not separable: genotype, strain and series change together, and two wild-type groups of different strain and age differ in Pde6c by {f['wt_pde6c']} "
         f"(the rd1 difference is {f['yard_pde6c']}; for Gnat2 it is {f['yard_gnat2']}). Only compatible with the data, not shown: an effect of the rd1 genotype on Gnat2, a shift of the share of S and M cones, and compensation by Pde6c."),
        ("04", "Which opposite explanations give the same data, and which measurement separates them?",
         f"In the synthetic frame a proportional change in every cell and a pure change of composition give the same tables; the rule calls both ARTIFACT ({f['twin_a']} and {f['twin_b']} tables, F1). "
         "Losing half of the cones and halving the response of each cone give the same summed signal (F1). "
         f"In the toy model (F1), of {c['pairs']} pairs of hypotheses {c['separable']} separate under stated assumptions and {c['inconclusive']} stay inconclusive. In the open data (F2) every pair is {', '.join(c['open_data'])}. "
         f"Measurements on the frontier: {'; '.join(name(k) for k in frontier)}. Each separates pairs only under the assumptions written in `CAUSAL_MODELS.md`."),
        ("05", "Is there evidence of functional recovery in the same cell, only residual function, or only association between studies?",
         f"None of recovery. The atlas holds {a['windows']['recovery_lines']} lines of recovery in {a['windows']['rows']} models and no unit followed over time. What exists is residual function without a cone-isolated measure "
         "(a whole-retina flash response in the rd10 mouse that rises up to 3 weeks and is abolished in older mice, the next age examined being 5 weeks; ROS-06), and a record of an earlier cycle of this repository: some degenerating rd10 cones retained light responses at an advanced stage "
         "(PMID 36977418; `docs/discovery/observatory/audit/Evidence.csv`, row RESIDUAL: cells pooled, number of mice unresolved, selected recordable cones, no longitudinal recovery rate). "
         "That row was not re-read in this cycle and is not merged into the atlas. It is residual function, not recovery. Model, region and interval of a recovery: none can be stated."),
        ("06", "Which hypotheses lost strength, which gained limited support, and which stay blocked?",
         f"Lost strength as a description: compensation by Pde6c (higher in {f['pde6c_higher']} and lower in {f['pde6c_lower']} of {f['pde6c_total']} contexts; the large rise sits inside the range between two wild-type groups of different strain and age). D01 stays REFUTED. "
         f"Limited support, by dominance inside one context: {'; '.join(s['hypothesis_table']['strict_rankings'])}. {s['hypothesis_table']['states']['INSUFFICIENT_DATA']} of {s['hypothesis_table']['rows']} cells have no source at all. "
         "Blocked: D02, G4 and G6, whose contracts are unchanged. What would change each state is in the column `observation_that_would_invert` of `hypothesis_evidence.csv`; for G4 it is the per-library matrices of the rd10 single-cell series."),
        ("07", "What is the next analysis with permitted data, the most useful access request, and the most informative collaboration?",
         f"Next analysis: {name('M10')}; it reads public metadata only. Most useful access request: the per-library matrices of GSE183206 before aggregation, which the deposit does not hold "
         f"({name('M1')}); a draft of the request is in `manifests/cycle6/strategy/paths.json` and was not sent. Most informative collaboration (joint first when separation is weighted double): {names(first_place['separation doubled'])}."),
        ("08", "What did Cycle 6 add beyond the publications and Cycle 5?",
         f"An audit by separate code ({f['match']} of {f['audited']} values matching, {f['mismatch']} mismatches, {f['not_recomputed']} not recomputable); the split of the Cycle 5 reading into a reference step and a panel step; "
         "the sorted-cone sign traced to single genes with a wild-type yardstick; a benchmark where each reading rule meets the scenario that defeats it; an atlas that shows which cone measures are not found together in the sources read; and a recorded literature search. "
         f"Negative results: no contrast survives, no step passes correction, no coexpression edge, no recovery window, 0 eligible cohorts in the Cycle 5 screen (whose recall on known cohorts is {s['screen']['recall']}). "
         "Infeasible or blocked: C5-WITHIN/1, clustering of profiles, the functional level, G4, D02, G6. Limits of the search: PubMed and Europe PMC only; no result is a statement of originality."),
        ("09", "Is there a signature linked to measured function, or only a difference of RNA between groups? Does PDE6C have independent support for a compensatory association?",
         f"Only a difference of RNA between groups; the functional level is {f['functional']}. PDE6C has no independent support for compensation: its direction is mixed "
         f"({f['pde6c_higher']} higher, {f['pde6c_lower']} lower of {f['pde6c_total']}), and its large rise appears only where the two groups are different strains."),
        ("10", "Was the sequence of events observed in the same unit or rebuilt between studies? Which recovery intervals can be reported?",
         f"Neither: {len(c['edges'])} pairs have a readable order and all {a['edges']['by_order'].get('ORDER_INDETERMINATE', 0)} pairs are indeterminate "
         "(in C6-ATLAS/2, removing the unsupported P21 baselines on MUR-05/06 and ROS-06 reduced the 4 cross-animal BEFORE edges of C6-ATLAS/1 to 0). "
         "None is inside one cone, one retina or one animal. No recovery interval can be reported: every window is WINDOW_NOT_ESTIMABLE."),
        ("11", "Do molecular profiles cross genotypes, or follow platform, stage and background? How much public data was actually processed?",
         f"Not separable here. The lower Gnat2 RNA appears across genotypes, but each context is also its own platform, stage and strain. The profile matrix has {c['models']['profiles']['rows']} rows and was not clustered "
         f"({c['models']['profiles']['clustering']}). Processed: {f['series']} whole-retina series ({f['contrasts']} contrasts), two sorted-cone series (19 retinas in four groups), one rd10 single-cell series "
         "(4 mice, one aggregated matrix), and 87 statements of seven open-access papers. From the human atlas: 0 cells, metadata only."),
        ("12", "Which hypothesis is best supported in each context, which measurement would most reduce uncertainty, and which article proposal deserves critical review now?",
         f"By context: {'; '.join(s['hypothesis_table']['strict_rankings'])}; the P23H context has no strict ranking. No hypothesis is best across contexts, and none is compared between contexts. "
         f"Measurement: it depends on the weights. With equal weights {names(first_place['equal'])} comes first; with separation weighted double, joint first: {names(first_place['separation doubled'])}. "
         "Article proposal for critical review now: B (composition and normalisation), as an internal draft in `INTERNAL_DRAFT.md`."),
    ]


def contributions(c):
    f, label = c["f"], lambda key: c["notes"][key]["label"]
    return [
        ["Reference step and panel step of a marker-adjusted reading", "`manifests/cycle6/results/C6-PANEL-1.json`", f"reference step larger in {f['reference_dominant']} of {f['contrasts']} contrasts",
         "one contrast where the panel step is the larger", "with an independent count of cones, readings A and B would agree", f"added to this repository in this cycle; search label {label('N02')}"],
        ["Sorted-cone sign traced to single genes, with a wild-type yardstick", "`manifests/cycle6/results/C6-INFLUENCE-1.json`", f"{f['below']} of {f['subsets']} gene subsets below zero",
         "the sign is stable when retinas are removed, so one animal does not explain it", "wild-type cones of the mutant's strain would show whether the Pde6c difference is strain", f"added to this repository in this cycle; search label {label('N03')}"],
        ["Lower Gnat2 RNA across contexts", "`manifests/cycle6/results/C6-SIGNALS-1.json`", f"lower in {f['gnat2_lower']} of {f['gnat2_total']} contexts", "two contexts where it is higher",
         "a cone response that is normal in the same unit would cut the link to function", f"agrees with published single-cell work (PMID 35413909); the rd10 single-cell context is that paper's own data and is not a replication; search label {label('N01')}"],
        ["A reading rule cannot tell a global change from a change of composition", "`manifests/cycle6/results/C6-MODELS-1.json`", f"ARTIFACT in {f['twin_a']} and {f['twin_b']} tables of the twin scenarios (F1)",
         "with subtype profiles the pair separates, except for a change of capture", "not applicable: a property of the rule on synthetic tables", f"F1 only; search label {label('N08')}"],
        ["No two cone measures in one animal among the sources read; no supported precedence order between events", "`manifests/cycle6/results/C6-ATLAS-2.json`", f"0 pairs documented in the same animal or cell; {len(c['edges'])} ordered pairs ({c['atlas']['edges']['by_order'].get('ORDER_INDETERMINATE', 0)} indeterminate)",
         "the Observatory audit of an earlier cycle holds a row for PMID 36977418 (light responses of degenerating rd10 cones) that this atlas did not merge", "merging that row adds a cone response line for rd10; whether it pairs with structure in one unit is not known", f"added to this repository in this cycle; search label {label('N06')}"],
    ]


def final_report():
    c = context()
    gates = _table(["Gate", "Name", "Status", "Reason", "Evidence"], [[g[0], g[1], g[2], g[3], f"`{g[4]}`"] for g in GATES])
    paths = _table(["Id", "State", "Verdict", "Main files", "Test"], [[e["id"], e["technical_state"], e["verdict"], "; ".join(f"`{x}`" for x in e["output_files"][:3]), f"`{e['test']}`"] for e in c["items"]])
    cover = _table(["Product", "Implementation", "F1 test", "Execution on real data", "Scientific support", "Gap"], [list(r.values()) for r in c["coverage"]])
    v = _json("manifests/cycle6/verification.json") if VERIFICATION.is_file() else None
    checks = _table(["Kind", "Name", "Exit", "Reading"], [[r["kind"], r["name"], r["exit"], r["class"]] for r in v["runs"]]) if v else "Not recorded yet: run the verifications and `python -m retina_cycle6 report`."
    page = f"""# Cycle 6: final report

Grades: F1 (synthetic) and F2 (retrospective reanalysis) only. clinical_n = 0. Research use; no clinical guidance.

## Short synthesis for the owner

Three things are kept apart.

- Implementation: the ten products exist and are accounted for ({sum(e['technical_state'] == 'VERIFIED' for e in c['items'])} VERIFIED, {sum(e['technical_state'] == 'PARTIAL' for e in c['items'])} PARTIAL, each partial one with its blocked part named). The command line, the products file and the local Explorer work offline.
- Audit: an internal check by separate code reproduced {c['f']['match']} of {c['f']['audited']} recorded values with {c['f']['mismatch']} mismatches. It is not an independent review; that is pending.
- The biological question: not solved. The open data do not tell a cone that is alive and silent from a cone that is gone, or a change of expression from a change of composition. The cycle shows why, and which measurements would separate them under stated assumptions (shown on synthetic tables, F1).

The cycle is not complete in full. Still owed or blocked:

{chr(10).join('- ' + x for x in NOT_COMPLETE)}

## The four plain answers (the same text the Explorer shows)

{chr(10).join(f"- **{h['q']}** {h['a']}" for h in c['home'])}

## Gates

{gates}

## Delivery paths

{paths}

Inventory of the ten products: `manifests/cycle6/cycle6_products.json`. Explorer: `docs/cycle6/explorer/index.html`. Plain-language page: `PLAIN_LANGUAGE.md`.

## Coverage of the deliverables (gate C6-10)

{cover}

A documentary front needs no invented biological test. The gate counts deliverables; it changes the state of no blocked computation.

## Questions 01 to 12

{chr(10).join(f"### {n}. {q}{chr(10)}{chr(10)}{text}{chr(10)}" for n, q, text in answers(c))}
## Candidate contributions

No row is presented as a discovery. The last column gives the label of the recorded search (`NOVELTY.md`); `UNKNOWN` means no prior work was found in a limited search, not that none exists.

{_table(['Result', 'Path', 'Computation that supports it', 'Main counterexample', 'Prediction that could contradict it', 'Standing'], contributions(c))}

## Verifications

{checks}

Details, environment and what each failure means: `VERIFICATION.md`.

## What was not checked

- No person other than the author of the code reviewed any analysis, page or figure.
- The Explorer was not tested with a screen reader or on a physical phone.
- Cited papers were read at the extent recorded in the search log; their data were not reanalysed unless a project row says so.
- The reserved and held datasets were not opened, so nothing is known about them.
- The English text was not compared with a Portuguese original.
- The evidence rows of the Observatory audit of an earlier cycle were not merged into the atlas, and the negative registers and Origins were not crossed line by line.

## Next concrete action

First, merge the evidence rows of the Observatory audit into the atlas under a new plan written first (one of them bears on residual cone function). Then repeat the Cycle 5 scan reading the design keys it skipped (M10). Depends on: public archive metadata only, under a new plan written first. Stop condition: if the scan again returns no cohort with paired measures,
record it and move to the access request for the per-library matrices of the rd10 single-cell series, which needs the owner's decision to send.
"""
    (DOCS / "FINAL_REPORT.md").write_text(page, encoding="utf-8")
    return page


def plain_language():
    c = context()
    f, a = c["f"], c["atlas"]
    page = f"""# Cycle 6 in plain language

This page is for a reader who is not a vision scientist. It describes mouse and cell-culture data collected by other groups and a computer simulation. It is not medical advice.

## Alive is not the same as seeing

A cone is the retinal cell used for daylight and colour vision. In retinitis pigmentosa, cones can stay alive for a long time after rods die.
Keeping a cone alive and keeping its ability to answer to light are two different things, and a study can measure one without the other:

| | The cone answers to light | The cone does not answer |
|---|---|---|
| The cone is alive | function preserved | alive but silent: the case where recovery would be conceivable |
| The cone is gone | not possible | loss |

A count of cells says which row. Only a measure of the light response says which column. In the data read here, no animal is documented with both.

## 1. What we learned from existing data

- One cone gene (Gnat2, part of the chain that turns light into a signal) has lower RNA in {f['gnat2_lower']} of {f['gnat2_total']} comparisons. RNA is the message, not the working protein. None of the data read here holds the light response of the same cones, so this does not show that they see less.
- A common correction for "fewer cells" depends heavily on which genes are used as the yardstick: in {f['reference_dominant']} of {f['contrasts']} comparisons most of the change came from the yardstick itself.
- A gene sometimes described as compensating (Pde6c) goes up mainly when the two groups of mice are different strains. Two healthy groups of different strain and age differ by a similar amount. It should not be called compensation on these data.
- Across the seven papers and this project's own readings (six models), no pair of cone measures is documented in the same animal ({a['matrix']['pairs_in_the_same_animal_or_cell']} of {a['matrix']['pairs']} possible pairs; for {a['matrix']['closest_link'].get('UNKNOWN', 0)} the link between the two measures is not stated). The order of events was pieced together from different animals.
- No study among those read shows a cone that stopped answering and then answered again. Recovery windows: none can be estimated. This is a gap in measurement, not proof that recovery is impossible.
- An earlier cycle of this repository recorded one paper (PMID 36977418, not re-read here) in which some badly damaged cones of the rd10 mouse still answered to light. That is residual function, not recovery, and it is not yet merged into the atlas.

## 2. What could be shown only in the simulator

- An average can fall by more than half with no cell changing, just because the mix of cells changed (84 to 36 in the worked example). The Explorer lets you move the numbers.
- "Every cell expresses less" and "the mix of cells changed" can produce exactly the same table. The correction rule cannot tell them apart; it gave the same answer for both in about 95 of 100 simulated tables.
- Losing half of the cones and halving the answer of every cone give the same total signal.

The simulator tests the reasoning. It adds no biological evidence.

## 3. What still needs paired data, formal access or a physical experiment

- The light response and the RNA of the same cones. This is the measurement that would test whether the gene signal is linked to function.
- A count of cones and a cone-specific response in the same animals over time. This is what a recovery window needs.
- Healthy cones from the same strain as the mutant mice, to tell strain from disease.
- The separate files of each mouse in one public dataset; the deposit holds only the merged file. A request is drafted and was not sent.
- A reading of this work by someone who did not write it.

## What is new and what is not

- Agrees with published work: lower cone phototransduction RNA in the rd10 mouse. One of our readings uses that paper's own data, so it is not a replication.
- Added to this repository in this cycle (no statement about the literature): the split of the correction into two steps, the gene-by-gene trace in sorted cones, the atlas of what is not found measured together in the papers read.
- Could be a contribution, not yet judged: the methodological point about the yardstick (article proposal B, an internal draft). Nearby published work exists.
- Prior work not verified: two items have the label UNKNOWN after a limited search. That label means "not found in PubMed and Europe PMC", nothing more.

Nothing here has been tested in people.
"""
    (DOCS / "PLAIN_LANGUAGE.md").write_text(page, encoding="utf-8")
    return page


def negative_results():
    c = context()
    f, s, a = c["f"], c["strategy"], c["atlas"]
    rows = [
        ["D01", "REFUTED in an earlier cycle; unchanged", "manifests of the earlier cycle (read-only)"],
        ["C5-ARTIFACT/1 readings", f"no contrast SURVIVES in reading A, B or C ({f['a']['SURVIVES']}, {f['b']['SURVIVES']}, {f['c']['SURVIVES']})", "`manifests/cycle6/results/panel_sensitivity.csv`"],
        ["C6-PANEL/1", f"no step below 1/20 after correction; smallest corrected p {f['smallest_holm']}", "`manifests/cycle6/results/C6-PANEL-1.json`"],
        ["C6-SIGNALS/1 (O01)", f"no validated signature; functional level {f['functional']}", "`manifests/cycle6/results/C6-SIGNALS-1.json`"],
        ["C6-SIGNALS/1 (O02)", f"Pde6c direction mixed: higher {f['pde6c_higher']}, lower {f['pde6c_lower']} of {f['pde6c_total']}; compensation not supported", "`manifests/cycle6/products/O02/compensation_evidence.csv`"],
        ["C6-INFLUENCE/1", f"the sorted-cone panel is fragile to the choice of genes ({f['below']} of {f['subsets']} subsets below zero)", "`manifests/cycle6/results/C6-INFLUENCE-1.json`"],
        ["C5-WITHIN/1", "INFEASIBLE by low coverage; reproduced as infeasible, no decomposition forced", "`AUDIT.md`"],
        ["C6-MODELS/1 (O06)", c["models"]["profiles"]["clustering"], "`manifests/cycle6/products/O06/stability_report.json`"],
        ["C6-MODELS/1 (O07)", f"every pair of explanations is {', '.join(c['open_data'])} in the open data", "`manifests/cycle6/products/O07/identifiability.csv`"],
        ["C6-STRATEGY/1 (O08)", "84 correlations, 0 edges; network UNAVAILABLE", "`manifests/cycle6/products/O08/coexpression_edges.csv`"],
        ["Cycle 5 screen", f"{s['screen']['eligible']} eligible of {s['screen']['rows']} rows; recall on known cohorts {s['screen']['recall']}, so zero eligible is not absence", "`COHORT_ELIGIBILITY.md`"],
        [a["id"] + " (O03)", f"{a['edges']['by_order'].get('ORDER_INDETERMINATE', 0)} of {a['edges']['rows']} pairs of events have an indeterminate order; none ordered inside one unit", "`manifests/cycle6/products/O03/temporal_edges.csv`"],
        ["C6-ATLAS/1 (O05)", f"{a['windows']['rows']} models, every window WINDOW_NOT_ESTIMABLE", "`manifests/cycle6/products/O05/recovery_windows.csv`"],
        ["C6-NOVELTY/1 (O10)", "no label of originality; two items UNKNOWN after a limited search", "`NOVELTY.md`"],
    ]
    blocked = [
        ["P23H execution, Mueller report", "BLOCKED_BY_ACCESS", "the inputs are not public"],
        ["CONE-M1/1, sealed seed", "BLOCKED_BY_CUSTODY", "reserved; not opened"],
        ["G4", "BLOCKED", "the deposit of the rd10 single-cell series holds one aggregated matrix; per-library files are absent"],
        ["D02, G6", "BLOCKED", "contracts unchanged; required paired measures absent from every open dataset of the repository"],
        ["Human atlas expression tables", "NOT_READ", "hosts outside the network policy"],
        ["Independent audit", "PENDING", "no reviewer other than the author"],
    ]
    errors = [
        "`retina_origins verify` fails on main in this environment (`ValueError: Diverging Replay`); it predates this branch, was not investigated and was not masked.",
        "CPython 3.12.3 was used; the reference environment names 3.12.14.",
        "A plain replay of the Cycle 5 artifact code reproduces the result file byte for byte and regenerates its page with 457 lines against 530 frozen; the frozen page was left as it is.",
        "The pair table of O07 was changed after a first result; both attempts are kept in the result file and the change is marked post hoc.",
        "A relation of the atlas first came out UNKNOWN for two readings of the same four libraries; the rule was corrected before anything was committed.",
    ]
    page = f"""# Cycle 6: negative results, blocked items and errors

A negative or infeasible result is a result. Nothing here was regenerated to make a check pass, and the registers of earlier cycles were not edited.

## Negative and null results

{_table(['Analysis', 'Result', 'Where'], rows)}

## Blocked or not run

{_table(['Item', 'State', 'Why'], blocked)}

## Errors and deviations on record

{chr(10).join('- ' + e for e in errors)}
"""
    (DOCS / "NEGATIVE_RESULTS.md").write_text(page, encoding="utf-8")
    return page


TESTS = [
    ("T01", "changed files, diverging plan, wrong revision, missing hashes stop the dependent computation", "test_custody.py; test_results.py"),
    ("T02", "a reserved cohort or alias is refused before any content is read", "test_custody.py; test_strategy.py"),
    ("T03", "libraries, eyes, regions and cells never multiply the number of animals", "test_audit.py; test_atlas.py"),
    ("T04", "log2, CPM, zero, floor, missing values and rounding follow each contract", "test_audit.py; test_panels.py"),
    ("T05", "exact enumeration for the stated group sizes, ties and strata", "test_exact.py"),
    ("T06", "a contrast with threshold 0.10 is not called significant at 0.05", "test_panels.py; test_review.py"),
    ("T07", "eight selections and four inversions computed from the input", "test_audit.py"),
    ("T08", "INFEASIBLE kept; illegitimate decomposition blocked; shared reference and outcome detected", "test_audit.py; test_panels.py"),
    ("T09", "the A/B/C decomposition closes numerically", "test_panels.py"),
    ("T10", "confounding of strain and genotype, incompatible ages, inversion when Opn1sw is removed", "test_panels.py; test_audit.py"),
    ("T11", "pure mixture, global suppression and vanishing markers give distinct failures and abstentions", "test_models.py"),
    ("T12", "the atlas refuses to promote RNA to protein, clinical response or reversibility", "test_atlas.py; test_product.py"),
    ("T13", "shared sources create no fictitious replication", "test_strategy.py; test_atlas.py"),
    ("T14", "figures and tables agree with the generated files", "test_results.py; test_product.py"),
    ("T15", "the offline mode works with the network refused", "test_product.py"),
    ("T16", "two runs reproduce the deterministic part; the historical inventory is intact", "test_product.py; test_results.py"),
    ("T17", "O01: no validated dysfunction signature without a linked functional measure", "test_panels.py"),
    ("T18", "O02: an isolated rise of Pde6c across strains never yields protective compensation", "test_panels.py"),
    ("T19", "O03: overlapping intervals keep the order unknown; cross-sections are not tracking", "test_atlas.py"),
    ("T20", "O04: 84, 36, -48 and 57.14 per cent in both examples", "test_models.py; test_product.py"),
    ("T21", "O05: residual function, lost follow-up or one gain give no window and no irreversible limit", "test_atlas.py; test_product.py"),
    ("T22", "O06: an incomplete matrix stays descriptive; absence is not zero", "test_models.py"),
    ("T23", "O07: same aggregate, different survival and response, different readings", "test_models.py"),
    ("T24", "O08: cell means give no within-cell correlation; a large atlas adds no processed observation", "test_strategy.py"),
    ("T25", "O09: duplicating a publication does not raise a hypothesis; ties stay visible", "test_strategy.py"),
    ("T26", "O10: numbers without origin, missing citations, F1 mixed with F2, originality claims; a draft is not a publication", "test_novelty.py; test_product.py"),
    ("T27", "integration: ten IDs once, deliverables exist, Explorer and final report agree, no real output holds demo values", "test_product.py"),
]


def verification():
    v = _json("manifests/cycle6/verification.json") if VERIFICATION.is_file() else None
    runs = _table(["Kind", "Name", "Exit", "Last lines of the output", "Reading"], [[r["kind"], r["name"], r["exit"], r["tail"], r["class"]] for r in v["runs"]]) if v else "Not recorded yet."
    b = (v or {}).get("browser", {})
    page = f"""# Cycle 6: verification

Who ran it: the same party that wrote the code, knowing the results. This is an internal check. An independent audit is pending (gate C6-9 stays BLOCKED on that point).

## Environment

{chr(10).join(f'- {k}: {x}' for k, x in (v or {}).get('environment', {}).items()) or 'Not recorded yet.'}

## Commands and results

Revision checked: `{(v or {}).get('revision', 'not recorded')}`. Each row is one command run from the repository root.

{runs}

Classes: PASS; PRE-EXISTING (fails on main as well, recorded at the baseline, not caused by this branch); REGRESSION (caused by this branch); ENVIRONMENT; MISSING INPUT. A skipped test is not a pass.

## Deterministic replay

{(v or {}).get('replay', 'Not recorded yet.')}

## Explorer

Static checks (structure of the file, in `tests/cycle6/test_product.py`): one file, no external address in a resource, language and viewport declared, a tab list, the F1 panel labelled.

Navigation evidence (headless Chromium, real clicks and keys): {b.get('summary', 'not recorded')}

Not done: a screen reader, a physical phone, a visual review by a person.

## Tests T01 to T27

The map is by file. `python -m unittest discover -s tests/cycle6` runs all of them.

{_table(['Test', 'Requirement', 'Files under tests/cycle6'], TESTS)}

## Commands documented with their final arguments

```sh
export PYTHONDONTWRITEBYTECODE=1 RETINA_HOME="$(mktemp -d)" RETINA_C6_WORK="$(mktemp -d)"
python -m retina_cycle6 --help
python -m retina_cycle6 run --profile offline-minimal          # no network, no inputs
python -m retina_cycle6 run --products O03,O05                 # selection by product
python -m retina_cycle6 fetch <folder outside the repository>  # NETWORK: pinned public tables
python -m retina_cycle6 run --profile audit --inputs <folder>
python -m retina_cycle6 run --profile public --inputs <folder> --date 2027-01-01
python -m retina_cycle6 verify
python -m unittest discover -s tests/cycle6
```

A command that lacks its inputs answers `BLOCKED` with the argument that would unblock it, and exits with a non-zero code.
"""
    (DOCS / "VERIFICATION.md").write_text(page, encoding="utf-8")
    return page


def write():
    return dict(pages=[p.__name__ for p in (final_report, plain_language, negative_results, verification) if p()])


def record_verification(tsv, browser, revision, environment, replay, notes=None):
    """Store the volatile part of the verification (exit codes of one run) apart from the reproducible results."""
    known = {("verify", "retina_origins"): "PRE-EXISTING: fails on main in this environment as well (baseline of block 1)",
             ("suite", "origins"): "PRE-EXISTING: one error, the same replay check as the verifier"}
    runs = []
    for line in open(tsv, encoding="utf-8").read().splitlines():
        part = line.split("\t")
        if len(part) < 4 or (part[0], part[1]) == ("verify", "retina_cycle5"):
            continue
        code = part[2].replace("exit ", "")
        runs.append(dict(kind=part[0], name=part[1], exit=code, tail=" ".join(part[3].split())[-150:],
                         **{"class": "PASS" if code == "0" else known.get((part[0], part[1]), "REGRESSION: to be fixed before this file is kept")}))
    shots = json.load(open(browser, encoding="utf-8"))
    summary = "; ".join(f"{v['name']}: {v['tabs']} views opened, {len(v['errors'])} console errors, {len(v['external_requests'])} requests outside the file, "
                        f"widest horizontal overflow {max(v['horizontal_overflow_px'].values())} px, arrow and End keys move between views, a filter and a source panel opened, "
                        f"the four presets of the mixture bench each give an observed mean of {v['presets']['capture only'][0]}, Restore returns the example: {str(v['restored_equals_example']).lower()}"
                        for v in shots)
    data = dict(id="RC6/1 verification", kind="volatile record of one run; the reproducible results are the other files of manifests/cycle6", revision=revision,
                environment=environment, runs=runs, replay=replay, browser=dict(summary=summary, screenshots="taken in the session's scratch folder; not kept in the repository"),
                notes=notes or [], independent_audit="PENDING")
    VERIFICATION.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return data
