"""One local INTERNAL DRAFT for article proposal B, built from verified tables, and the validator of test T26.

Every number of the Results is read from a stored file at build time and carries the tag of that file. The draft states no
authors, affiliations, funding, ethics approval, conflicts or submission, because none exists.
"""

import csv
import json
import re

from . import DATA, DOCS, RESULTS, ROOT
from .novelty import FORBIDDEN

TARGET = DOCS / "INTERNAL_DRAFT.md"
SOURCES = {  # tag -> (file, grade)
    "S1": ("manifests/cycle6/results/panel_sensitivity.csv", "F2"),
    "S2": ("manifests/cycle6/results/C6-PANEL-1.json", "F2"),
    "S3": ("manifests/cycle6/results/C6-SIGNALS-1.json", "F2"),
    "S4": ("manifests/cycle6/results/C6-INFLUENCE-1.json", "F2"),
    "S5": ("manifests/cycle6/results/audit_table.csv", "F2"),
    "S6": ("manifests/cycle6/results/C6-MODELS-1.json", "F1"),
    "S7": ("manifests/cycle6/products/O10/novelty_matrix.csv", "search"),
}
REFERENCES = {"R1": "35413909", "R2": "37873318", "R3": "33847261", "R4": "27551484", "R5": "36977418"}
NOT_STATED = "not stated in this draft"
PUBLICATION_WORDS = ("accepted for publication", "published in", "in press", "under review at", "submitted to the journal")


def _csv(path):
    with open(ROOT / path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def facts():
    panel, meta, signals, influence = _csv(SOURCES["S1"][0]), _json(SOURCES["S2"][0]), _json(SOURCES["S3"][0]), _json(SOURCES["S4"][0])
    audit, models, matrix = _csv(SOURCES["S5"][0]), _json(SOURCES["S6"][0]), _csv(SOURCES["S7"][0])
    done = [p for p in panel if p["status"] == "COMPUTED"]
    kinds = lambda key: {k: sum(p[key].startswith(k) for p in done) for k in ("ARTIFACT", "SURVIVES", "INDETERMINATE")}
    gene = {g["gene"]: g for g in influence["I5_per_gene"]}
    yard = {r["measure"]: r for r in influence["I10_wild_type_yardstick"]["rows"]}
    second = {r["gene"]: r for r in influence["I12_second_model"]["rows"]}
    sizes = list(influence["I2_gene_subsets"]["by_size"].values())
    stab, refs = signals["direction_stability"], signals["reference_genes"]
    verdicts = [v for row in audit for v in row.values() if v in ("MATCH", "MISMATCH", "NOT_RECOMPUTED")]
    twin = models["benchmark"]["twin_scenarios"]["verdicts"]["3v3 A_recorded"]
    total = lambda g: sum(stab[g][k] for k in ("HIGHER", "LOWER", "NOT_COMPUTABLE", "ZERO"))
    one = influence["I4_retina_removal"]["primary"]["one_retina"]
    sheet = next(x for x in _json("manifests/cycle6/products/O10/article_sheets.json")["sheets"] if x["id"] == "B")
    notes = _json("manifests/cycle6/products/O10/nearest_studies.json")["claims"]
    claims = {key: notes[key]["label"] for key in sheet["novelty_rows"]}
    return dict(
        contrasts=len(done), series=len({p["dataset"] for p in done}), reference_dominant=sum(p["token"] == "REFERENCE_DOMINANT" for p in done),
        both_negative=sum(float(p["reference_step"]) < 0 and float(p["panel_step"]) < 0 for p in done), a=kinds("reading_A"), b=kinds("reading_B"), c=kinds("reading_C"),
        smallest_holm=meta["smallest_holm_p"] if not isinstance(meta["smallest_holm_p"], dict) else meta["smallest_holm_p"].get("exact"), any_below=meta["any_step_below_1_20_after_holm"],
        discordant=sum(v["token"] == "REFERENCE_DISCORDANT" for v in refs.values()), reference_contexts=sum(v["token"] in ("REFERENCE_DISCORDANT", "REFERENCE_CONCORDANT") for v in refs.values()),
        gnat2_lower=stab["Gnat2"]["LOWER"], gnat2_total=total("Gnat2"), gnat2_rel=stab["Gnat2"]["relative_LOWER"], gnat2_rel_total=stab["Gnat2"]["relative_LOWER"] + stab["Gnat2"]["relative_HIGHER"],
        pde6c_higher=stab["Pde6c"]["HIGHER"], pde6c_lower=stab["Pde6c"]["LOWER"], pde6c_total=total("Pde6c"), functional=signals["functional_level"],
        contrast=influence["contrast"], d_gnat2=gene["Gnat2"]["difference"], p_gnat2=gene["Gnat2"]["p"]["exact"], h_gnat2=gene["Gnat2"]["p_holm_of_12"]["exact"],
        d_pde6c=gene["Pde6c"]["difference"], d_opn1sw=gene["Opn1sw"]["difference"], below=sum(s["primary_below_zero"] for s in sizes), subsets=sum(s["subsets"] for s in sizes),
        one_retina=one["removals"], one_retina_up=one["at_or_above_zero"], low=one["range"][0], high=one["range"][1],
        wt_pde6c=yard["Pde6c"]["C57BL6J_P35_minus_BALBc_P21"], wt_gnat2=yard["Gnat2"]["C57BL6J_P35_minus_BALBc_P21"], yard_gnat2=yard["Gnat2"]["reading"], yard_pde6c=yard["Pde6c"]["reading"],
        second_gnat2=second["Gnat2"]["difference"], second_n=f"{second['Gnat2']['n']['case']} against {second['Gnat2']['n']['control']}", second_p=second["Gnat2"]["p"]["exact"],
        match=verdicts.count("MATCH"), mismatch=verdicts.count("MISMATCH"), not_recomputed=verdicts.count("NOT_RECOMPUTED"), audited=len(verdicts),
        twin_a=twin["global_proportional_ARTIFACT"], twin_b=twin["pure_composition_ARTIFACT"],
        labels={k: sum(v == k for v in claims.values()) for k in sorted(set(claims.values()))}, claims=len(claims),
        queries=len(matrix))


def references():
    records = _json("manifests/cycle6/products/O10/records.json")["records"]
    out = {}
    for tag, pmid in REFERENCES.items():
        r = records[pmid]
        kind = " Preprint." if "Preprint" in r["types"] else ""
        out[tag] = f"[{tag}] {r['first_author']} et al. {r['title']} {r['journal']}, {r['year']}.{kind} DOI {r['doi']}. PMID {pmid}."
    return out


def text():
    f, refs = facts(), references()
    return f"""# Reference genes, panel choice and cell composition in marker-adjusted readings of cone transcripts in mouse retinal degeneration: a reanalysis of public data

Status: INTERNAL DRAFT for critical reading inside the project. Not peer reviewed. Not submitted, deposited or published anywhere.
Authors: {NOT_STATED}
Affiliations: {NOT_STATED}
Funding: {NOT_STATED}
Ethics approval: {NOT_STATED}; the work reanalyses public animal data and uses no human or patient record
Conflicts of interest: {NOT_STATED}
Computational assistance: the code, the analyses and this text were produced with an AI coding assistant (Claude Code) under the direction of the repository owner. No person has yet reviewed the text line by line.
Evidence grades: F2 (retrospective reanalysis of data collected by others) for the results on public data; F1 (synthetic) for the simulation, reported in its own paragraph. clinical_n = 0.

## Abstract

Whole-retina RNA from degenerating retinas can mix a change of cell composition with a change of expression per cell. A common correction divides cone
transcripts by cone identity genes. We asked how much such a corrected reading depends on the choice of the reference genes and of the outcome panel.
In {f['contrasts']} contrasts from public whole-retina series, the change between two corrected readings came mostly from the reference in {f['reference_dominant']} of {f['contrasts']} contrasts.
The two identity genes disagreed in {f['discordant']} of {f['reference_contexts']} contexts. In sorted cones, the sign of a six-gene panel depended on the genes kept:
{f['below']} of {f['subsets']} gene subsets were below zero. Gnat2 RNA was lower in {f['gnat2_lower']} of {f['gnat2_total']} contexts; no context held a light response in the unit of its RNA.
All analyses are exploratory and were run by one party who knew the earlier results. The corrected readings are not stable enough to carry a biological conclusion without
an independent measure of composition.

## Introduction

In retinitis pigmentosa models, rods die first and cones follow. RNA from the whole retina therefore changes for two reasons at once: there are fewer photoreceptors,
and the remaining cells may express genes differently. Single-cell work in the rd10 mouse reports lower cone phototransduction transcripts at an early stage [R1], and
deconvolution methods address composition in bulk retina [R2]. Reports on cone survival and cone function in these models [R3] [R4] [R5] show that a live cone and a
responding cone are different observations. An earlier cycle of this project registered a marker-based rule and called most whole-retina contrasts an artefact of
composition. Here we test how far that reading depends on choices made inside the rule. Prior work was searched before writing; the search and its limits are in
`docs/cycle6/NOVELTY.md` [S7].

## Methods

Data. Public series only, each pinned by digest in the exposure register (`docs/cycle6/EXPOSURE_REGISTER.md`): {f['series']} whole-retina series giving {f['contrasts']} contrasts, and sorted-cone series
({f['contrast']}, and a second model). The reported n counts sample columns per group (animals, retinas, or pooled samples as each series reports — e.g. GSE94534 pools two retinas per sample and GSE3249 does not state animals per replicate); cells and libraries are never counted as animals.

Three readings. Reading A divides the outcome genes by the registered reference. Reading B uses two identity genes as the reference. Reading C widens the outcome panel.
The reference step is the change from A to B and the panel step the change from B to C; the two add up to the total by construction.

Sorted cones. Differences are log2 differences of group means. P values are exact, by full enumeration of the assignments of retinas to groups, with Holm correction inside
each stated family. We recomputed the panel for every subset of its genes and after leaving retinas out.

Plans. Each analysis has a plan written before it ran (`docs/cycle6/PROTOCOLS.md`). All are extensions on data already read, so they are exploratory and post hoc.

Simulation. Synthetic tables with a known truth were made by one module and read by another. They test the reading rule, not biology.

## Results

1. Whole retina. In {f['contrasts']} contrasts, the reference step was the larger one in {f['reference_dominant']} of {f['contrasts']}, and both steps were negative in {f['both_negative']} of {f['contrasts']} [S1].
2. Reading A gave {f['a']['ARTIFACT']} ARTIFACT, {f['a']['SURVIVES']} SURVIVES and {f['a']['INDETERMINATE']} INDETERMINATE; reading B gave {f['b']['ARTIFACT']}, {f['b']['SURVIVES']} and {f['b']['INDETERMINATE']}; reading C gave {f['c']['ARTIFACT']}, {f['c']['SURVIVES']} and {f['c']['INDETERMINATE']} [S1].
3. No step was below 1/20 after correction (any below: {str(f['any_below']).lower()}; smallest corrected p {f['smallest_holm']}) [S2].
4. The two identity genes, Arr3 and Rxrg, moved in discordant ways in {f['discordant']} of {f['reference_contexts']} contexts [S3].
5. Gnat2 RNA was lower in {f['gnat2_lower']} of {f['gnat2_total']} contexts, and lower relative to the identity genes in {f['gnat2_rel']} of {f['gnat2_rel_total']} where that could be computed. Pde6c was higher in {f['pde6c_higher']} and lower in {f['pde6c_lower']} of {f['pde6c_total']} [S3].
6. No context held a cone light response in the unit of its RNA (functional level: {f['functional']}) [S3].
7. Sorted cones ({f['contrast']}). Gnat2 differed by {f['d_gnat2']} (exact p {f['p_gnat2']}; after correction {f['h_gnat2']}), Pde6c by {f['d_pde6c']} and Opn1sw by {f['d_opn1sw']} [S4].
8. Of {f['subsets']} subsets of the six genes, {f['below']} gave a panel difference below zero. Leaving one retina out ({f['one_retina']} removals) kept it between {f['low']} and {f['high']}, with {f['one_retina_up']} at or above zero [S4].
9. Between two wild-type groups of different strain and age, Pde6c differed by {f['wt_pde6c']} and Gnat2 by {f['wt_gnat2']}. Against that yardstick the Pde6c difference is {f['yard_pde6c']} and the Gnat2 difference {f['yard_gnat2']} [S4].
10. In the second sorted model, Gnat2 differed by {f['second_gnat2']} with {f['second_n']} retinas (exact p {f['second_p']}) [S4].
11. Separate code recomputed {f['match']} of {f['audited']} recorded values of the earlier cycle with {f['mismatch']} mismatches; {f['not_recomputed']} could not be recomputed for lack of access or custody [S5].
12. Simulation (F1, arbitrary units). Two synthetic scenarios with opposite truths, a proportional change in every cell and a pure change of composition, give the same tables. With three against three the rule called ARTIFACT in {f['twin_a']} tables of the first and {f['twin_b']} of the second [S6].
13. Prior work. The search holds {f['queries']} recorded queries. The {f['claims']} claims linked to this proposal are labelled {', '.join(f'{k} {v}' for k, v in f['labels'].items() if v)} [S7].

## Discussion

The corrected reading moves more with the reference than with the outcome panel, and the two genes used as reference often disagree with each other. A ratio to such a
reference cannot separate fewer cones from cones that express less. In sorted cones, where composition matters less, the sign of the panel follows the genes chosen:
an opsin and Pde6c pull in opposite directions. The sign is stable to the choice of retinas, so the instability comes from the panel, not from one outlying animal.

The lower Gnat2 RNA is the most repeatable signal. It is a difference of RNA between groups. It says nothing about the amount or activity of the protein, and no context
links it to a measured response to light. The rise of Pde6c appears where the two groups are different strains, and two wild-type groups of different strain and age differ by a
comparable amount; it should not be described as compensation on these data.

The simulation makes the same point from the other side: the rule cannot tell a global change from a change of composition when both give the same table. This is a property
of the reading, shown on synthetic tables; it adds no biological evidence.

What would change these conclusions: an independent measure of composition in the same samples (counts of labelled cones, or sorted cells), wild-type cones of the strain
of the mutant, and a cone light response in the unit of the RNA.

## Limitations

- Every analysis is exploratory, on data already read, by one party who knew the results. The audit is an internal computational check, not an independent review.
- Groups are small (three to six per group), and exact tests with such groups cannot reach small p values after correction.
- In the sorted-cone series genotype, strain and series change together. No wild-type cone of the mutant's strain is available.
- The series hold no independent measure of cell composition and no function in the same unit.
- Cited papers were read at the extent recorded in the search log (title, abstract or terms in open full text); their data were not reanalysed unless stated.
- The literature search covered PubMed and Europe PMC only. It supports no statement about what has or has not been published elsewhere.
- Mouse models only. Nothing here applies to patients.

## Data and code availability

All inputs are public and pinned by digest. Code: `retina_cycle6/`. Plans: `manifests/cycle6/plans/`. Results: `manifests/cycle6/results/` and `manifests/cycle6/products/`.
Rebuild this draft with `python -m retina_cycle6 report`.

## Figures

- Figure 1. For each whole-retina contrast, readings A, B and C with the reference step and the panel step. Table: `{SOURCES['S1'][0]}`.
- Figure 2. Sorted cones: log2 difference by gene, and the share of gene subsets below zero. Table: `{SOURCES['S4'][0]}`.
- Figure 3 (F1). Verdicts of the rule on twin synthetic scenarios. Table: `{SOURCES['S6'][0]}`.

Figures 1 and 2 are drawn, with the same tables beside them, in the local Explorer (`docs/cycle6/explorer/index.html`, view "Panels and genes").

## Sources of the numbers

{chr(10).join(f'- [{k}] `{v[0]}` ({v[1]})' for k, v in SOURCES.items())}

## References

{chr(10).join(refs.values())}
"""


def validate(page, sources=SOURCES, records=None, root=ROOT):
    """T26. Return the list of faults of a draft: numbers without origin, missing citations, F1 mixed with F2, originality words, publication claims."""
    records = _json("manifests/cycle6/products/O10/records.json")["records"] if records is None else records
    faults, section = [], lambda name: (re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", page, re.S | re.M) or [None, ""])[1]
    if "Status: INTERNAL DRAFT" not in page or "Not submitted" not in page:
        faults.append("the status line does not say INTERNAL DRAFT and not submitted")
    faults += [f"publication claim: '{w}'" for w in PUBLICATION_WORDS if w in page.lower()]
    for field in ("Authors", "Affiliations", "Funding", "Conflicts of interest"):
        line = re.search(rf"^{field}: (.*)$", page, re.M)
        if not line or not line[1].startswith(NOT_STATED):
            faults.append(f"{field} must read '{NOT_STATED}': nothing may be invented")
    if not re.search(r"^Computational assistance: \S", page, re.M):
        faults.append("computational assistance is not recorded")
    results = section("Results")
    for line in filter(None, (l.strip() for l in results.splitlines())):
        tags = re.findall(r"\[(S\d+)\]", line)
        body = re.sub(r"^\d+\.\s", "", re.sub(r"\[S\d+\]", "", line))
        if re.search(r"\d", body) and not tags:
            faults.append(f"number without origin: {line[:60]}")
        for tag in tags:
            if tag not in sources:
                faults.append(f"unknown source tag {tag}")
            elif not (root / sources[tag][0]).is_file():
                faults.append(f"source file of {tag} is missing")
        grades = {sources[t][1] for t in tags if t in sources} - {"search"}
        if len(grades) > 1:
            faults.append(f"F1 and F2 in one statement: {line[:60]}")
        if "F1" in grades and "F1" not in line:
            faults.append(f"a synthetic statement is not marked F1: {line[:60]}")
    number = lambda s: set(re.findall(r"\d+(?:\.\d+)?", s))
    loose = number(section("Abstract")) - number(results)
    if loose:
        faults.append(f"numbers of the abstract absent from the results: {sorted(loose)}")
    cited, listed = set(re.findall(r"\[(R\d+)\]", page.split("## References")[0])), dict(re.findall(r"^\[(R\d+)\].*?PMID (\d+)\.", section("References"), re.M))
    faults += [f"citation {c} has no reference" for c in sorted(cited - set(listed))]
    faults += [f"reference {c} is never cited" for c in sorted(set(listed) - cited)]
    faults += [f"reference {c}: PMID {p} is not a confirmed record" for c, p in listed.items() if p not in records]
    plain = page.lower().replace("novelty", "")
    faults += [f"the word '{w}' claims originality" for w in FORBIDDEN if w in plain]
    if "NOVELTY.md" not in page:
        faults.append("the recorded search is not cited")
    for figure, path in re.findall(r"^- (Figure \d+).*?Table: `([^`]+)`", section("Figures"), re.M):
        if not (root / path).is_file():
            faults.append(f"{figure} points to a missing table")
    return faults


def register_as_publication(page):
    """A draft cannot be registered as a publication: this always refuses."""
    raise ValueError("an internal draft is not a publication: no DOI, no journal, no submission exists")


def write():
    page = text()
    faults = validate(page)
    if faults:
        raise ValueError("the draft does not pass its validator: " + "; ".join(faults))
    TARGET.write_text(page, encoding="utf-8")
    return dict(file=str(TARGET.relative_to(ROOT)), words=len(page.split()), faults=faults)
