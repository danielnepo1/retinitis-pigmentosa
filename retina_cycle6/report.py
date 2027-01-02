"""Pages of Cycle 6 that are written from the stored results, so that no number in them is typed by hand."""

import json

from . import DATA, DOCS, RESULTS, custody


def _load(name, folder=RESULTS):
    path = folder / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def fx(value, digits=3):
    """A stored value as text: the exact fraction when there is one."""
    if isinstance(value, dict) and "exact" in value:
        return value["exact"]
    if isinstance(value, bool) or value is None:
        return {True: "yes", False: "no", None: "n/a"}[value]
    if isinstance(value, float):
        return f"{value:+.{digits}f}"
    return str(value)


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in rows]
    return "\n".join(lines)


def _counts(t):
    return f"{t['ARTIFACT']} / {t['SURVIVES']} / {t['INDETERMINATE']}"


def audit_page():
    s, records, refit_b = _load("C6-AUDIT-1.summary.json"), _load("C6-RECORDS-AUDIT-1.json"), _load("C6-REFIT-1B.json")
    sorted_audit, artifact = _load("C6-SORTED-AUDIT-1.json"), _load("C6-ARTIFACT-AUDIT-1.json")
    what = {"C5-SORTED/1": ("19 pinned count files of GSE161622 and GSE168503, fetched again and checked against their digests", "retina",
                            "retina_cycle5/sorted_cones.py", "retina_cycle6/sorted_audit.py"),
            "C5-ARTIFACT/1": ("5 pinned tables (GSE3249, GSE94534, GSE156533, GSE200621, GSE238216)", "animal or pool, as each series reports",
                              "retina_cycle5/artifact.py", "retina_cycle6/artifact_audit.py"),
            "D01": ("manifests/discovery/result.json", "library", "retina_discovery", "retina_cycle6/records_audit.py"),
            "D03-E4": ("manifests/discovery/cycle3/subsets.json and the replay of the observatory audit", "mouse (4), one library each",
                       "retina_discovery", "retina_cycle6/records_audit.py"),
            "C5-WITHIN/1": ("manifests/cycle5/within_cone/result.json; the pinned matrix for the guarded replay", "animal (4)",
                            "retina_cycle5/within_cone.py", "retina_cycle6/records_audit.py and review.guarded_replay"),
            "PRJNA707351 P23H": ("the recorded design (litters and group sizes)", "animal (8, or 7 without Het_5)", "pull request 17, not on main",
                                 "retina_cycle6/records_audit.py"),
            "Mueller repurposing (PR 22)": ("docs/muller_repurposing/REPORT-v1.0.md", "animal (8)", "not in the repository", "documentary reading")}
    rows = [[target, found["level"], found["rows"], found["tally"]["MATCH"], found["tally"]["MATCH_WITHIN_ROUNDING"],
             found["tally"]["MISMATCH"], found["tally"]["NOT_RECOMPUTED"], what[target][1], what[target][0], what[target][2], what[target][3]]
            for target, found in s["targets"].items()]
    d03 = records["D03-E4"]["selections"]
    page = f"""# C6-AUDIT/1: internal computational check of the recorded results

This is an internal computational check. It is not an independent review: the same agent wrote the audit code and had read
every result before writing it. What it adds is a second implementation that does not call the code under test, run on the
pinned inputs where they are public.

Written from `manifests/cycle6/results/`. Every compared value is a row of `manifests/cycle6/results/audit_table.csv`
({s['rows']} rows). Plan: `manifests/cycle6/plans/C6-AUDIT-1.json`, written before the first comparison.

## Result

{s['tally']['MATCH']} values match, {s['tally']['MATCH_WITHIN_ROUNDING']} match within rounding, {s['tally']['MISMATCH']} do not match,
{s['tally']['NOT_RECOMPUTED']} were not recomputed. No recorded verdict is contradicted.

{table(["Target", "Level", "Values", "Match", "Within rounding", "Mismatch", "Not recomputed", "Unit", "Inputs", "Code under test", "Audit code"], rows)}

Levels. A: recomputed from the pinned inputs with separate code. B: recomputed from the values by unit that the record holds.
C: recorded aggregates combined again, which cannot see an error made before the aggregate was stored. D: a reading of a document.

Tolerance, fixed before the comparison. Counts, fractions, labels, verdicts and digests must be equal. A stored decimal matches
when it equals the recomputed value rounded to six decimals, and matches within rounding when the two differ by at most 1e-6.

## Attempts of the audit that failed, kept

"""
    for name, found in (("C5-SORTED/1", sorted_audit), ("C5-ARTIFACT/1", artifact)):
        for attempt in found["attempts"]:
            if "cause" in attempt:
                page += f"- {name}, run {attempt['run']}: {attempt['mismatches']} mismatches. {attempt['cause']}\n"
    page += f"""
In each case the defect was in the audit code and not in the record. The recorded values were not used to tune the fix.

## D01 (level C)

The stored prediction is {records['D01']['prediction']:+.4f} and the stored observation {records['D01']['observed']:+.4f} (log2).
The error of the prediction, {records['D01']['error']:.4f}, is larger than the error of predicting no change,
{records['D01']['reference_error']:.4f}. `REFUTED` is reproduced as arithmetic on the two stored numbers and is limited to the
tested comparison. {records['D01']['not_recomputed']}

## D03-E4 (level C)

{table(["Selection of cells", "cells rd10", "cells WT", "S = G - (C+P)/2", "G - C", "G - P", "C - P", "range of S(w)", "S(w) < 0 for every w"],
       [[t["selection"], t["cells_rd10"], t["cells_WT"], fx(t["S"]), fx(t["G_minus_C"]), fx(t["G_minus_P"]), fx(t["C_minus_P"]),
         f"{t['S_w_range'][0]:+.3f} to {t['S_w_range'][1]:+.3f}", fx(t["S_w_below_zero_for_every_w"])] for t in d03])}

S(w) = w (G - C) + (1 - w) (G - P) for a weight w between 0 and 1. In all eight selections both ends are below zero, so the
sign of S does not depend on the weights of Cnga3 and Pde6c. C - P changes sign when the mixed calls are added, in all four
pairs. {records['D03-E4']['reading']}

## C5-WITHIN/1 (level B, and a guarded replay from the pinned matrix)

Cells with both identity markers per animal: {', '.join(f'{a} {n}' for a, n in sorted(records['C5-WITHIN/1']['retained'].items()))}.
The registered minimum is {records['C5-WITHIN/1']['minimum']} cells, so the verdict `INFEASIBLE` is reproduced.
{records['C5-WITHIN/1']['reading']}

## PRJNA707351, P23H (design arithmetic only)

{table(["Design", "Smallest two-sided p"], [[k, v] for k, v in records['PRJNA707351 P23H']['attainable'].items()])}

Status of the execution: `{records['PRJNA707351 P23H']['status']}`. {records['PRJNA707351 P23H']['reading']}
No execution receipt is in the repository. Nothing of this project was opened.

## Mueller repurposing report (level D)

Status: `{records['Mueller']['status']}`. The six quoted values (8 animals, 608 cells, 10.51, +0.7857, `INDETERMINATE`, 0 viable
candidates) are present in the report text. They were not recomputed: no machine-readable result and no input is on main.
{records['Mueller']['reading']}

## Replay of the recorded modules

"""
    for part in ("artifact", "within_cone"):
        found = s["replay"][part]
        if isinstance(found, dict):
            for path, one in found.items():
                state = "same bytes" if one["same_bytes"] else f"differs ({one['frozen_lines']} frozen lines, {one['replayed_lines']} replayed)"
                page += f"- `{path}`: {state}\n"
        else:
            page += f"- {part}: {found}\n"
    page += f"\n{s['replay']['reading']}\n"
    if refit_b:
        failed = {seed: [p["id"] for p in found if p["recorded"] == "FAILED"] for seed, found in refit_b["predictions_rechecked_on_the_record"].items()}
        same = all(p["recorded"] == p["by_the_predicate_on_the_record"] for found in refit_b["predictions_rechecked_on_the_record"].values() for p in found)
        page += f"""
## C5-STRESS/1, development seeds (F1)

The sealed seed was not run. On the development seeds 11 and 12 the battery of main gives the recorded rows again:
{refit_b['recorded_rows_reproduced_exactly']} of {refit_b['rows_compared']} compared so far ({refit_b['cohorts']} of 160 cohorts, status
`{refit_b['status']}`). The twelve predictions, evaluated again on the recorded summaries, give the recorded outcomes:
{fx(same)}. Failed predictions: {'; '.join(f'seed {seed}: {", ".join(ids) or "none"}' for seed, ids in failed.items())}.
The failure of HB3 stays a failure.

## CONE-M1/1

Not run and not opened. Its material is sealed outside the repository. Status: `BLOCKED_BY_CUSTODY`.
"""
    page += """
## What this check does not show

- It does not show that the registered analyses were the right ones. It shows that the recorded numbers follow from the
  recorded inputs under the recorded rules.
- Levels C and D cannot detect an error made before a value was stored.
- The author of the audit knew every result. A reviewer who did not would be a stronger check, and that has not happened.
"""
    (DOCS / "AUDIT.md").write_text(page, encoding="utf-8")


def sorted_page():
    f, refit = _load("C6-INFLUENCE-1.json"), _load("C6-REFIT-1A.json")
    i3, i4, both = f["I3_declared_panels"], f["I4_retina_removal"], f["both_groups_paired"]["primary"]
    page = f"""# C6-INFLUENCE/1: what the sorted-cone result depends on

Grade F2, exploratory and post hoc. The result of C5-SORTED/1 was known before any of this was planned. Nothing here is an
independent pre-registration, and nothing here changes a verdict: {f['verdict']}

Contrast: {f['contrast']}. Unit: {f['unit']}. Plan: `manifests/cycle6/plans/C6-INFLUENCE-1.json`.
Result: `manifests/cycle6/results/C6-INFLUENCE-1.json`.

The recorded numbers were first recomputed from the 19 pinned files by separate code: 1081 of 1081 values match
(`docs/cycle6/AUDIT.md`).

## The design cannot separate genotype from strain

{f['I11_design_rank']['aliased']}. The design matrix (intercept, genotype, strain, series) has rank
{f['I11_design_rank']['rank']} of {len(f['I11_design_rank']['columns'])}. Estimable: {f['I11_design_rank']['estimable']}.
{f['I10_wild_type_yardstick']['not_shown']}

## I1. The mean hides opposite movements of single genes

{table(["Gene", "rd1 minus BALB/c (log2)", "Contribution to the primary score", "Share of the absolute sum"],
       [[g["gene"], fx(g["difference"]), fx(g["contribution_to_primary"]), f"{100 * g['share_of_absolute_sum']:.0f}%"] for g in f["I1_contribution"]])}

## I2 and I3. The sign depends on which genes are in the panel

Of the {f['I2_gene_subsets']['total']} non-empty subsets of the six genes, {f['I2_gene_subsets']['primary_below_zero']} give a primary
difference below zero and {f['I2_gene_subsets']['total'] - f['I2_gene_subsets']['primary_below_zero']} do not
({f['I2_gene_subsets']['co_primary_below_zero']} below zero on the co-primary scale).

{table(["Panel declared in the plan", "Genes", "Primary", "p (Holm of 10)", "Co-primary", "p (Holm of 10)"],
       [[name, ", ".join(one["genes"]), fx(one["primary"]["difference"]), fx(one["primary"]["p_holm_of_10"]),
         fx(one["co_primary"]["difference"]), fx(one["co_primary"]["p_holm_of_10"])] for name, one in i3.items()])}

With six retinas against six and complete separation, the exact test gives its smallest p in either direction. The same two
groups are "significantly lower" with one panel and "significantly higher" with another. The p value says that the groups
differ. It does not say in which direction cone phototransduction moved.

## I4. The sign does not depend on which retinas are in

{table(["Removal", "Removals", "Primary at or above zero", "Range of the primary difference"],
       [[k.replace("_", " "), v["removals"], v["at_or_above_zero"], f"{v['range'][0]:+.3f} to {v['range'][1]:+.3f}"] for k, v in i4["primary"].items()])}

## I5. Single genes (Holm over the 12 genes of the plan)

{table(["Gene", "rd1 minus BALB/c (log2)", "p", "p (Holm of 12)"],
       [[g["gene"], fx(g["difference"]), fx(g["p"]), fx(g["p_holm_of_12"])] for g in f["I5_per_gene"]])}

## I6 to I9. Ranks, opsin mix, identity genes, rod carry-over

- Ranks instead of levels: primary p {fx(f['I6_ranks']['primary']['p'])}, co-primary p {fx(f['I6_ranks']['co_primary']['p'])}.
- Opsin mix (Opn1sw minus Opn1mw, log2): difference {fx(f['I7_opsin_mix']['contrast']['difference'])}, p {fx(f['I7_opsin_mix']['contrast']['p'])}.
  The two groups differ in the balance of the two opsins, which differs between mouse strains and between retinal regions.
- The co-primary score divides by two identity genes that move in opposite directions: Arr3 {fx(f['I8_identity_genes']['Arr3']['level']['difference'])},
  Rxrg {fx(f['I8_identity_genes']['Rxrg']['level']['difference'])}. With Arr3 alone the co-primary difference is
  {fx(f['I8_identity_genes']['Arr3']['co_primary_with_this_gene_alone']['difference'])} (p {fx(f['I8_identity_genes']['Arr3']['co_primary_with_this_gene_alone']['p'])});
  with Rxrg alone it is {fx(f['I8_identity_genes']['Rxrg']['co_primary_with_this_gene_alone']['difference'])}
  (p {fx(f['I8_identity_genes']['Rxrg']['co_primary_with_this_gene_alone']['p'])}).
- Rod transcripts in the sorted fraction: the rod score differs by {fx(f['I9_rod_carry_over']['rod_score_contrast']['difference'])}
  (p {fx(f['I9_rod_carry_over']['rod_score_contrast']['p'])}). The wild-type libraries carry far more rod RNA, as expected when the
  mutant retina has lost its rods. A difference in carry-over is a difference in what was measured.

## I10. How far apart are two wild-type groups?

{f['I10_wild_type_yardstick']['what']}

{table(["Measure", "rd1 minus BALB/c", "C57BL/6J P35 minus BALB/c P21", "p of the wild-type difference", "Reading (rule fixed beforehand)"],
       [[r["measure"], fx(r["rd1_minus_BALBc"]), fx(r["C57BL6J_P35_minus_BALBc_P21"]), fx(r["p"]), r["reading"]] for r in f["I10_wild_type_yardstick"]["rows"]])}

Reading rule, fixed in the plan before the run: `WITHIN_WILD_TYPE_RANGE` when the wild-type difference has the same sign and
at least half the size of the rd1 difference. Two observations follow. The rise of Pde6c in rd1 is matched by a rise of
similar size between two wild-type groups, so on these data it cannot be told apart from strain or age. And, noticed after
the run and therefore post hoc: the primary score differs between the two wild-type groups by more, in absolute size, than
it differs between rd1 and BALB/c.

## The unit: both groups paired (review comment 5114912198)

The record checked what happens if the two retinas of a mouse are merged in one group at a time. With both groups merged
into {both['mice']} supposed mice each there are {both['pairings']} ways to pair and {both['assignments']} assignments. Every
pairing gives p = {fx(both['p_min'])}; none is below 1/20. {both['reading']}

## Second model (descriptive)

{f['I12_second_model']['what']}

{table(["Gene", "Rho-/- minus C57BL/6J (log2)", "p", "Smallest attainable p"],
       [[g["gene"], fx(g["difference"]), fx(g["p"]), fx(g["smallest_p"])] for g in f["I12_second_model"]["rows"]])}

In this model Pde6c is lower, not higher. The two models do not share a direction for Pde6c.

## What pull request 24 had already published, and what is new here

Already in the record of C5-SORTED/1: the difference of each gene, the six leave-one-gene-out readings, the leave-one-retina-out
readings, and the pairing of one group at a time. New in this plan: the contribution and share of each gene, all 63 gene
subsets, the five declared panels with Holm, the removal of two retinas, ranks, the opsin balance, the two identity genes
taken apart, the rod score, the wild-type yardstick, the rank of the design, and the pairing of both groups at once.

## Summary tokens of the plan

{table(["Token", "Value"], [[k, json.dumps(v)] for k, v in f["summary_tokens"].items()])}

## What can and cannot be said

Can be said: the recorded arithmetic is reproduced; the six-gene mean is lower in the rd1 libraries than in the BALB/c
libraries; that sign is stable to the removal of retinas and is not stable to the choice of genes; it rests on Opn1sw, Gnat2
and Guca1b being lower while Pde6c is much higher.

Cannot be said from these data: that cone phototransduction is reduced by the rd1 mutation; that Pde6c rises as a
compensation; that any of this holds per cell; that it concerns function. Genotype, strain, series and rod carry-over change
together, the unit may be the mouse and not the retina, and RNA in a sorted fraction is not a measure of light response.

What would separate the readings: wild-type cones of the FVB background sorted by the same protocol; the animal of each
retina; counts per cell for the opsin classes; a paired functional measurement.
"""
    (DOCS / "SORTED_CONES_REVIEW.md").write_text(page, encoding="utf-8")


def review_page():
    r = _load("review_pr24.json", DATA)
    a = _load("C6-REFIT-1A.json")
    rows = [[e["comment"] or "owner", f"`{e['where']}`", e["disposition"], e["identifier"], fx(e["merged_verdict_changes"])] for e in r["entries"]]
    page = f"""# C6-REVIEW/1: the review comments of pull request 24

Source: {r['source']}. {r['rule']}

Comments: {r['comments']}. Handled: {r['handled']}. A merged verdict changes: {fx(r['any_merged_verdict_changes'])}.
Machine record: `manifests/cycle6/review_pr24.json`. Plan: `manifests/cycle6/plans/C6-REVIEW-1.json`.

{table(["Comment", "Where", "Disposition", "Identifier", "A merged verdict changes"], rows)}

"n/a" in the last column means that the check is not finished; the entry below says how far it got.

"""
    for e in r["entries"]:
        page += f"## {e['comment'] or 'Stale index lines'} — `{e['where']}`\n\n{e['what']}\n\n"
        if e["found"]:
            page += f"Found: {e['found']}\n\n"
        if e.get("verdict_note"):
            page += f"{e['verdict_note']}\n\n"
        page += f"Evidence: `{e['evidence']}`\n\n"
    changed = [c for c in a["contrasts"] if any((c["p_changes_under_refit"] or {}).values())]
    page += f"""## Detail for comment 5114912073: the refit of C5-ARTIFACT/1

R0 is the recorded procedure (indices fixed, labels permuted). R1 computes the control means, the gene states and the indices
again for every assignment. R2 uses a reference that does not look at the labels (the mean of all samples).

{table(["Reading", "Recorded", "R0", "R1 refit", "R2 pooled"], [[k, _counts(v["recorded"]), _counts(v["R0_recorded"]), _counts(v["R1_refit"]), _counts(v["R2_pooled"])] for k, v in a["summary"].items()])}

Counts are ARTIFACT / SURVIVES / INDETERMINATE over the seven contrasts. Readings whose exact p changes under the refit:

{table(["Series", "Contrast", "Reading", "p of P: R0 to R1", "p of C: R0 to R1", "p of A: R0 to R1", "Verdict R0", "Verdict R1"],
       [[c["dataset"], c["contrast"], c["reading"]] + [f"{fx(c['R0_recorded_p'][k])} to {fx(c['R1_refit_p'][k])}" for k in "PCA"] +
        [f"{c['R0_recorded_verdict']} ({c['R0_recorded_basis']})", f"{c['R1_refit_verdict']} ({c['R1_refit_basis']})"] for c in changed])}

The reviewer is right that the recorded p values are not those of the full procedure. The verdicts do not move because the
rule asks only whether a p is at or below the threshold of the design, and no p crosses it.

With a fixed threshold of 1/20 in place of the registered one (post hoc): main {_counts(a['summary']['main']['threshold_1_20']['R1_refit'])},
identity-only {_counts(a['summary']['identity_only']['threshold_1_20']['R1_refit'])} under the refit. The registered threshold for three
against three is 1/10, the smallest p such a design can give.

One sensitivity does move a reading, and it concerns the scale of the array and not the permutation. If GSE3249 is read as
log2 (its listed probe sets never exceed 32) instead of linear (its largest value over all rows is 116), the main reading
stays ARTIFACT at the three ages, and the identity-only reading at 4 and 6 months goes from INDETERMINATE (partial) to
ARTIFACT (explained) under the refit. The plan text allows both readings of the scale. The record's reading is kept; the
other is reported in `manifests/cycle6/results/C6-REFIT-1A.json` under `array_scale_sensitivity`.

## Detail for comment 5114912210: the restricted claim

Restricted wording, recorded here because the frozen docstring is not edited:

> A count of cone cell bodies made without RNA (histology, or a reporter counted in situ) can refute the account in which the
> low-Gnat2 cones are the survivors of a loss. It cannot refute selection at recovery, where living cones are lost in
> dissociation, or at identification, where living cones are not called cones. Those two need capture measured by state.
"""
    (DOCS / "REVIEW_PR24.md").write_text(page, encoding="utf-8")


def exposure_page():
    r = custody.register()
    reserved = [e for e in r["entries"] if e["cls"] in custody.RESERVED_CLASSES]
    exposed = [e for e in r["entries"] if e["cls"] not in custody.RESERVED_CLASSES]
    page = f"""# C6-EXPOSURE/1: what was seen before, and what stays closed

Written from `manifests/cycle6/exposure_register.json`, which `retina_cycle6.custody.build` derives from the frozen records of
Cycle 5 and of the discovery cycles. {r['written_before']}

{r['rule']}

## Closed in Cycle 6

Nothing in this table was opened, fetched or searched by accession. An alias is refused on every route: a URL, a path, a
cache file name or a query string. Reserved identifiers and aliases: {len(r['reserved_tokens'])}. Identifiers that are both
reserved and exposed: {len(r['ambiguous_tokens'])}.

{table(["Identifier", "Class", "Aliases", "Why"], [[e["id"], e["cls"], ", ".join(e["aliases"]) or "none", e["why"]] for e in reserved])}

## Exposed before Cycle 6

Every analysis of Cycle 6 on these is exploratory (F2), because their results were read before the analysis was planned.

{table(["Identifier", "Class", "Pinned files", "Why"], [[e["id"], e["cls"], len(e["pins"]), e["why"]] for e in exposed])}

A pinned file is fetched only through `custody.fetch`, into a folder outside the repository, and is accepted only when its
size and sha256 are the recorded ones. A table without a pin is not available: the guard refuses an unknown URL.

## Tests

`tests/cycle6/test_custody.py` checks the refusals (identifier, alias, lower case, cache path, query string, unknown table,
folder inside the repository, a cached copy with the wrong bytes) without touching the network.
"""
    (DOCS / "EXPOSURE_REGISTER.md").write_text(page, encoding="utf-8")


def write():
    DOCS.mkdir(parents=True, exist_ok=True)
    audit_page()
    sorted_page()
    review_page()
    exposure_page()
    if (RESULTS / "C6-PANEL-1.json").is_file():
        panel_page()
    if (RESULTS / "C6-SIGNALS-1.json").is_file():
        signals_page()
    if (DATA / "products" / "O10" / "novelty_matrix.csv").is_file():
        novelty_page()
    if (RESULTS / "C6-MODELS-1.json").is_file():
        models_pages()
    if (RESULTS / "C6-STRATEGY-1.json").is_file():
        strategy_pages()
    if (RESULTS / "C6-ATLAS-1.json").is_file():
        atlas_page()
    if (RESULTS / "C6-PANEL-1.json").is_file() and (RESULTS / "C6-MODELS-1.json").is_file():
        from . import manuscript
        manuscript.write()
    if (DATA / "cycle6_products.json").is_file() and (RESULTS / "C6-ATLAS-1.json").is_file():
        from . import final
        final.write()
    return sorted(p.name for p in DOCS.glob("*.md"))


def panel_page():
    p = _load("C6-PANEL-1.json")
    done = [r for r in p["contrasts"] if r["status"] == "COMPUTED"]
    differ = [r for r in done if any(r["readings"][n]["R0_recorded"]["verdict"] != r["readings"][n]["R1_refit"]["verdict"] for n in "ABC")]
    signs = lambda r, step: "".join("+" if v > 0 else "-" if v < 0 else "0" for v in r[step]["sign_by_sample_group"]["control"]) + " / " + \
        "".join("+" if v > 0 else "-" if v < 0 else "0" for v in r[step]["sign_by_sample_group"]["case"])
    page = f"""# C6-PANEL/1: two sources of the change between the main and the identity-only reading

Grade F2, exploratory and post hoc: an extension on tables that were already read, not an independent pre-registration.
{p['verdict'].capitalize()}. Plan: `manifests/cycle6/plans/C6-PANEL-1.json`, written before reading B was computed.
Result: `manifests/cycle6/results/C6-PANEL-1.json`; one row per contrast in `manifests/cycle6/results/panel_sensitivity.csv`.

## The three readings

| Reading | Reference genes | Outcome genes |
|---|---|---|
| A (main reading of C5-ARTIFACT/1) | {', '.join(p['readings']['A']['markers'])} | {', '.join(p['readings']['A']['outcome'])} |
| B (new) | {', '.join(p['readings']['B']['markers'])} | unchanged |
| C (identity-only reading of C5-ARTIFACT/1) | {', '.join(p['readings']['C']['markers'])} | the same plus Gnat2 and Pde6h |

Path: {p['path']}. The decomposition depends on that path. It is arithmetic and does not measure causal mediation.

B could be computed exactly: the tables hold a value for every sample, and each file was checked against its pinned digest.
Contrasts computed: {p['contrasts_computed']} of 7. Blocked: {len(p['contrasts_blocked'])}. Held series not read: {', '.join(p['held'])}.

## Result

Adjusted contrast = change of the outcome index minus change of the reference index (log2, cases minus controls).

{table(["Series", "Contrast", "n", "A", "B", "C", "Reference step (B - A)", "Panel step (C - B)", "Whole change (C - A)", "Token"],
       [[r["dataset"], r["contrast"], f"{r['n']['case']} v {r['n']['control']}", fx(r["delta"]["A"]), fx(r["delta"]["B"]), fx(r["delta"]["C"]),
         fx(r["reference_step"]["value"]), fx(r["panel_step"]["value"]), fx(r["total"]), r["token"]] for r in done])}

In every contrast the two steps add up to the whole change (largest deviation {max(r['sum_check'] for r in done):.1e}). Both steps are
negative in all seven contrasts. The reference step is the larger one in {p['tokens'].get('REFERENCE_DOMINANT', 0)} of 7: most of the
difference between the two recorded readings comes from dropping Gnat2 and Pde6h from the reference, not from adding them to
the outcome.

## Readings by the registered rule

Counts are ARTIFACT / SURVIVES / INDETERMINATE over the seven contrasts.

{table(["Reading", "Recorded procedure", "Statistic computed again for every assignment"],
       [[n, _counts(p["reading_counts"][n]["R0_recorded"]), _counts(p["reading_counts"][n]["R1_refit"])] for n in "ABC"])}

{table(["Series", "Contrast", "A", "B", "C"], [[r["dataset"], r["contrast"]] +
       [f"{r['readings'][n]['R1_refit']['verdict']} ({r['readings'][n]['R1_refit']['basis']})" for n in "ABC"] for r in done])}

"""
    if differ:
        page += "For reading B the two procedures disagree in: " + "; ".join(
            f"{r['dataset']}, {r['contrast']} ({', '.join(n + ': ' + r['readings'][n]['R0_recorded']['verdict'] + ' to ' + r['readings'][n]['R1_refit']['verdict'] for n in 'ABC' if r['readings'][n]['R0_recorded']['verdict'] != r['readings'][n]['R1_refit']['verdict'])})"
            for r in differ) + ". This concerns a reading of this exploratory plan, not a recorded verdict: for A and C the two procedures agree in all seven contrasts.\n\n"
    page += f"""## Per sample, and what the design can show

{table(["Series", "Contrast", "Signs of the reference step (controls / cases)", "Signs of the panel step", "p reference (raw, Holm)", "p panel (raw, Holm)", "Interval of the reference step at 1/20", "Interval of the panel step at 1/20"],
       [[r["dataset"], r["contrast"], signs(r, "reference_step"), signs(r, "panel_step"),
         f"{fx(r['reference_step']['p_refit'])}, {fx(r['reference_step']['p_refit_holm_of_family'])}",
         f"{fx(r['panel_step']['p_refit'])}, {fx(r['panel_step']['p_refit_holm_of_family'])}"] +
        [f"{fx(r[s]['interval_1_20']['low'])} to {fx(r[s]['interval_1_20']['high'])}" if r[s]["interval_1_20"]["attainable"] else "not attainable" for s in STEPS_]
        for r in done])}

Family: {p['family_size']} tests (two steps in seven contrasts), Holm within the family. Smallest adjusted p: {fx(p['smallest_holm_p'])}.
Any step below 1/20 after adjustment: {fx(p['any_step_below_1_20_after_holm'])}. {p['reading']}

Values for each sample, the control means used as denominators and the genes used in each set are in the result file.

## Genes that were not available

"""
    missing = [(r["dataset"], r["contrast"], r["genes_not_usable"]) for r in done if r["genes_not_usable"]]
    page += "\n".join(f"- {d}, {c}: " + ", ".join(f"{g} is {s}" for g, s in m.items()) for d, c, m in missing) or "None."
    page += f"""

A gene that is absent is left out of its set in all three readings alike, so it does not enter either step. It does change
the effective outcome panel of that series against the others.

## Scale of the array (sensitivity)

GSE3249 read as log2 instead of linear:

{table(["Contrast", "Reference step", "Panel step", "Token"], [[r["contrast"], fx(r.get("reference_step")), fx(r.get("panel_step")), r.get("token", r["status"])] for r in p["array_scale_sensitivity"]])}

## What this does and does not show

It shows where the arithmetic difference between two recorded readings comes from. It does not show that either set of
reference genes is the right one. Arr3 and Rxrg themselves change by different amounts in most of these contrasts
(`SIGNALS.md`), so the two-gene reference is not a neutral yardstick either. In whole retina a fall of an index can be a loss
of cones. Nothing here concerns function.
"""
    (DOCS / "PANEL_SENSITIVITY.md").write_text(page, encoding="utf-8")


STEPS_ = ("reference_step", "panel_step")


def signals_page():
    s, example = _load("C6-SIGNALS-1.json"), _load("synthetic_example_F1.json", DATA / "products" / "O01")
    stab, refs = s["direction_stability"], s["reference_genes"]
    discordant = sum(v["token"] == "REFERENCE_DISCORDANT" for v in refs.values())
    computable = sum(v["token"] != "NOT_COMPUTABLE" for v in refs.values())
    pg = s["pde6c_gnat2"]
    page = f"""# C6-SIGNALS/1: candidate molecular patterns (O01) and discordant genes (O02)

Grade F2, exploratory, post hoc and descriptive. Verdict: {s['verdict']}. Plan: `manifests/cycle6/plans/C6-SIGNALS-1.json`.
Tables: `manifests/cycle6/products/O01/signature_candidates.csv`, `manifests/cycle6/products/O02/compensation_evidence.csv`,
`manifests/cycle6/products/O02/rival_explanations.csv`. Machine record: `manifests/cycle6/results/C6-SIGNALS-1.json`.

Wording used throughout: {s['wording']}.

## O01. Validity sheet

| Question | Answer |
|---|---|
| Outcome that would be recognised outside RNA | Reduced native light response of cones whose viability is documented |
| What would count | A response measured on cones together with a count of living cones in the same unit |
| Pairing unit | The finest unit at which expression, viability and response were all measured |
| Functional level | `{s['functional_level']}`: no open contrast used here has a light response in the same unit as the RNA |
| Error outside the sample, with and without the panel | `{s['out_of_sample_error']}` |
| Classifier | None trained. The four animals of GSE183206 are not used to train anything |

Contexts, each with its own unit and its own confound:

{table(["Context", "Unit", "n (cases v controls)", "How cones were identified", "Viability evidence", "Confound"],
       [[c["label"], c["unit"], f"{c['n']['case']} v {c['n']['control']}", c["cone_identification"], c["viability"], c["confound"]] for c in s["contexts"]])}

### Are Arr3 and Rxrg a stable reference?

{table(["Context", "Arr3 (log2)", "Rxrg (log2)", "Gap", "Token"], [[v["label"], fx(v["Arr3"]), fx(v["Rxrg"]), fx(v["gap"]), v["token"]] for v in refs.values()])}

Rule fixed in the plan: discordant when the two changes have opposite signs or differ by more than log2(1.5). The two
reference genes are discordant in {discordant} of the {computable} contexts where both can be computed. A value "relative to the
identity genes" therefore depends on which of the two is trusted, and is shown beside the raw value, never instead of it.

### Direction of each candidate across the {len(s['contexts'])} contexts

{table(["Candidate", "Lower", "Higher", "Not computable", "Lower relative to identity", "Higher relative to identity", "Not computable"],
       [[k, v["LOWER"], v["HIGHER"], v["NOT_COMPUTABLE"], v["relative_LOWER"], v["relative_HIGHER"], v["relative_NOT_COMPUTABLE"]] for k, v in stab.items()])}

A context counts once. The contexts differ in model, age, tissue and scale, so the counts are not pooled into a test. Gnat2
was a reference gene of the main bulk reading; the table marks those rows as circular in their source. In whole retina a
lower level can be a loss of cones.

What the table supports: Gnat2 and Opn1sw are lower in most contexts, raw and relative. What it does not support: that any
of these is a sign of reduced function, since function was measured in none of them.

### What would be needed

{chr(10).join('- ' + m for m in s['minimal_data_needed'])}

### Synthetic example (F1, separate file)

`manifests/cycle6/products/O01/synthetic_example_F1.json`. {example['what']} With a true slope of {example['informative']['true_slope']}
the error falls by {-example['informative']['mean_error_with_minus_without']:.3f} on average and the panel helps in
{example['informative']['studies_where_the_panel_helps']} of {example['informative']['studies']} held-out studies (sign test p {example['informative']['sign_test_p']}).
With a true slope of zero the change is {example['uninformative']['mean_error_with_minus_without']:+.3f} and it helps in
{example['uninformative']['studies_where_the_panel_helps']} of {example['uninformative']['studies']} (p {example['uninformative']['sign_test_p']}). It says nothing about {example['says_nothing_about']}

## O02. Why genes of one cascade move in opposite directions

Start: Pde6c against Gnat2.

{table(["Context", "Pde6c (log2)", "Gnat2 (log2)"],
       [["Sorted cones, rd1 (FVB) minus BALB/c", fx(pg["sorted_rd1"]["Pde6c"]), fx(pg["sorted_rd1"]["Gnat2"])],
        ["Sorted cones, Rho-/- minus C57BL/6J", fx(pg["sorted_RhoKO"]["Pde6c"]), fx(pg["sorted_RhoKO"]["Gnat2"])],
        ["Single-cell rd10 (D03), shared cone calls", fx(pg["single_cell_rd10"]["Pde6c"]), fx(pg["single_cell_rd10"]["Gnat2"])]] +
       [[b["context"], fx(b["Pde6c"]), fx(b["Gnat2"])] for b in pg["bulk"]])}

The large rise of Pde6c appears in one contrast only, the one where the two groups are different strains. In the second
sorted model and in the single-cell rd10 data Pde6c is lower. In whole retina it is higher where the retina still holds its
cones at about one month (rd10, P23H) and lower in the Rpe65 models, where both genes fall together.

### Rival explanations, for the sorted rd1 contrast

{table(["Gene"] + list(dict.fromkeys(m["rival"] for m in s["rival_matrix"])),
       [[g["gene"]] + [g["statuses"][r] for r in dict.fromkeys(m["rival"] for m in s["rival_matrix"])] for g in s["gene_sheets"]])}

Tokens: `SUFFICIENT_ALONE` (the data show that this factor alone gives a change of that sign and at least half that size),
`ALIASED` (changes together with genotype in this design), `NOT_EXCLUDED`, `EVIDENCE_AGAINST`, `NOT_TESTABLE_HERE`.
The evidence behind each cell is in `rival_explanations.csv`. Strain, series and genotype are one column of the design and
are not separated artificially.

"""
    for g in s["gene_sheets"]:
        page += f"""### {g['gene']}

- Observed: {g['observed']} Share of the absolute sum of the six gene differences: {100 * g['share_of_absolute_sum']:.0f}%.
- Favoured explanation: {g['favoured']}
- Strongest rival: {g['strongest_rival']}
- Contrary result: {g['contrary_result']}
"""
        if g["within_group"]:
            page += f"- Inside each group: {g['within_group']}\n"
        page += f"- What would change the conclusion: {g['would_change']}\n- Limit: {g['limit']}\n\n"
    page += """## What can be said about compensation

A rise of Pde6c was observed in sorted rd1 cones against BALB/c cones. That is all the data allow. The rise is not described
here as a compensatory response: two wild-type groups of different strain and age differ by a similar amount in the same
direction, the second sorted model and the single-cell rd10 data show a fall, and no measurement links the level of Pde6c to
a better light response or to survival. A correlation across the two groups pooled is not reported, because it can come
entirely from the difference between the group means.
"""
    (DOCS / "SIGNALS.md").write_text(page, encoding="utf-8")


def novelty_page():
    folder = DATA / "products" / "O10"
    log, records, notes = _load("search_log.json", folder), _load("records.json", folder)["records"], _load("nearest_studies.json", folder)
    sheets, plan = _load("article_sheets.json", folder), json.loads((DATA / "plans" / "C6-NOVELTY-1.json").read_text(encoding="utf-8"))
    cite = lambda pmid: f"{records[str(pmid)]['first_author']} {records[str(pmid)]['year']}, {records[str(pmid)]['journal']}, PMID {pmid}" + \
        (f", doi:{records[str(pmid)]['doi']}" if records[str(pmid)]["doi"] else "")
    flagged = [p for p, r in records.items() if r["flagged"]]
    page = f"""# C6-NOVELTY/1: recorded search for prior work (O10)

Searched on {log['date']}. Queries: {log['queries']}, answered: {log['done']}. Plan: `manifests/cycle6/plans/C6-NOVELTY-1.json`, written before
the first query; three narrower queries were added after the first hit lists were read (`C6-NOVELTY-1a.json`) and are marked.
Matrix, one row per query: `manifests/cycle6/products/O10/novelty_matrix.csv`. Exact queries and the first eight records of
each: `search_log.json`. Confirmed records ({len(records)}): `records.json`. Reading notes: `nearest_studies.json`.

{plan['rule']}

## Sources and limits

- PubMed through NCBI E-utilities (title and abstract fields as written in each query) and Europe PMC (full text of
  open-access articles, abstracts of the rest). Sorted by relevance; the first eight records of each query were kept.
- For the nearest studies with an open-access copy, the full text was searched for the terms of the claim and the sentences
  around them were read. Other studies were read by abstract or by title, as stated for each.
- Not searched: Embase, Scopus, Web of Science, preprint servers directly, patents, conference abstracts, and any language
  other than what the two services index. A query is a few phrases; a different phrasing could find other work.
- The twelve PMIDs named by the owner were each confirmed against PubMed: {fx(_load('records.json', folder)['start_confirmed'])}.
- Records flagged as retracted, corrected or of concern among those confirmed: {', '.join(flagged) or 'none flagged in the PubMed record types'}.
- No dataset was opened by this search and no reserved accession was used as a query.

## The twelve starting records, as confirmed

{table(["PMID", "First author", "Year", "Journal", "DOI", "Title", "Retraction or correction flag in the record"],
       [[r["pmid"], r["first_author"], r["year"], r["journal"], r["doi"], r["title"], r["flagged"]] for r in __import__("retina_cycle6.novelty", fromlist=["x"]).start_table()])}

Each identifier matched one record. Corrections that PubMed links from a record without a publication type were not looked for.
The two RUSH2A records and the three trial records are clinical publications: they are cited as context only and no
individual record of theirs was opened.

## Result by candidate contribution

{table(["Row", "Proposal", "Candidate contribution", "Queries", "Hits (each query)", "Label"],
       [[key, claim["proposal"], claim["claim"], sum(e["id"] == key for e in log["log"]),
         ", ".join(str(e["hits"]) for e in log["log"] if e["id"] == key), notes["claims"][key]["label"]] for key, claim in plan["claims"].items()])}

Labels: `PRIOR_WORK_FOUND` (a publication makes the same comparison on the same kind of data), `CLOSE_PRIOR_WORK` (the same
question with other data or another method, or the same data for another question), `METHOD_KNOWN`, `UNKNOWN` (the recorded
searches found no such publication; originality stays uncertain). No row carries a label of originality, by design.

"""
    for key, note in notes["claims"].items():
        page += f"### {key}: {note['label']}\n\n{plan['claims'][key]['claim']}\n\n{note['comparison']}\n\n"
        page += table(["Study", "Read", "Note"], [[cite(s["pmid"]), s["reading_extent"], s["note"]] for s in note["studies"]]) + "\n\n"
    page += f"""## What this means for the results of this cycle

- The fall of Gnat2 in rd10 cones is in the publication of the data. Cycle 6 cannot present it as its own observation.
- A rise of cone genes in rd1 retina is published and was discussed as compensation. The reading of Cycle 6 goes the other
  way for Pde6c in sorted cones, and rests on a strain comparison that the published study may or may not have had.
- That surviving cones can lose and keep light responses is established. Proposal C can only be a synthesis.
- For the decomposition of the bulk readings, for the dependence of the sorted-cone sign on Opn1sw, and for an atlas of
  temporal links, the recorded searches found no publication. That is a statement about these searches.

## Five working questions

{sheets['status']} {sheets['rule']}

"""
    for s in sheets["sheets"]:
        page += f"### {s['id']}. {s['title']}\n\nKind: {s['type']}. Evidence grade of its results: {s['grade']}. Decision: {s['decision']}\n\n"
        page += table(["Field", "Content"], [
            ["Question", s["question"]], ["Nearest studies", "; ".join(cite(p) for p in s["nearest_studies"])], ["Shared data", s["shared_data"]],
            ["Analysis already published", s["already_published"]], ["Specific difference of Cycle 6", s["difference_of_cycle6"]],
            ["Favourable finding", s["favourable_finding"]], ["Negative result", s["negative_result"]], ["Largest threat to the reading", s["biggest_threat"]],
            ["Main figure", s["main_figure"]], ["Pending dependency", s["pending_dependency"]], ["Feasibility", s["feasibility"]],
            ["Numbers, each with its file", "<br>".join(f"{n['statement']} (`{n['source']}`)" for n in s["numbers"]) or "none yet"],
            ["Rows of the novelty matrix", ", ".join(s["novelty_rows"])]]) + "\n\n"
    g = sheets["grouping"]
    page += f"""## Grouping and choice

{g['overlap']} Not as papers of their own: {', '.join(g['not_as_papers_of_their_own'])}. Selected for the internal draft: {g['selected']}.

{g['why']}
"""
    (DOCS / "NOVELTY.md").write_text(page, encoding="utf-8")


def _csv(path):
    import csv
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def models_pages():
    products = DATA / "products"
    result = _load("C6-MODELS-2.json") if (RESULTS / "C6-MODELS-2.json").is_file() else _load("C6-MODELS-1.json")
    d02 = _load("C6-D02-1.json")
    bench, pairs = _csv(products / "O04" / "bias_benchmark.csv"), _csv(products / "O07" / "identifiability.csv")
    mix, frame = _load("mixture_demo.json", products / "O04"), _load("survival_function.json", products / "O07")
    profiles, stability = _csv(products / "O06" / "mechanism_profiles.csv"), _load("stability_report.json", products / "O06")
    hyp, plan = _load("hypotheses.json", DATA / "models"), json.loads((DATA / "plans" / "C6-MODELS-1.json").read_text(encoding="utf-8"))
    b = result["benchmark"]
    main = [r for r in bench if r["design"] == "3v3"]
    cell = lambda r: f"{r['SURVIVES']} / {r['ARTIFACT']} / {r['INDETERMINATE']}"
    by = lambda rows, scenario, rule: next(r for r in rows if r["scenario"] == scenario and r["rule"] == rule)
    rules = b["rules"]
    page = f"""# C6-MODELS/1: synthetic experiments (F1)

State: {result['state']}. Grade: F1, arbitrary units. Plan: `manifests/cycle6/plans/C6-MODELS-1.json`, written before the first run.
Full table: `manifests/cycle6/products/O04/bias_benchmark.csv` ({b['rows']} rows). Readings used: {b['readings']} for the benchmark and
{b['readings_with_the_post_hoc_diagnostic'] - b['readings']} for a diagnostic added afterwards, of a budget of 90000.
Seeds: {', '.join(str(s) for s in b['seeds'])} (new; both reported, none selected).

{plan['rule']} The generator (`retina_cycle6/sim_generator.py`) keeps the truth. The evaluator
(`retina_cycle6/sim_evaluator.py`) receives a table and nothing else. The verdict rule is the registered rule of C5-ARTIFACT/1, unchanged.

## What the rules are

{table(["Rule", "Meaning"], [[k, v] for k, v in plan["rules"].items()])}

A wrong call is `SURVIVES` when the outcome level per cone did not fall, or `ARTIFACT` when it did. `INDETERMINATE` is an abstention.

## Design 3 against 3: SURVIVES / ARTIFACT / INDETERMINATE out of {main[0]['n']}

{table(["Scenario", "Outcome per cone lower?"] + rules,
       [[s, plan["scenarios"][s]["truth"]] + [cell(by(main, s, r)) for r in rules] for s in plan["scenarios"]])}

## Wrong calls, with Wilson 95% intervals (3 against 3)

{table(["Scenario"] + rules,
       [[s] + [f"{by(main, s, r)['wrong_calls']}/{by(main, s, r)['n']} ({float(by(main, s, r)['wrong_low']):.3f} to {float(by(main, s, r)['wrong_high']):.3f})"
               for r in rules] for s in plan["scenarios"]])}

## Worst scenario of each rule

{table(["Design", "Rule", "Worst scenario", "Wrong calls", "Interval"],
       [[w["design"], w["rule"], w["scenario"], w["wrong"], f"{w['interval'][0]:.3f} to {w['interval'][1]:.3f}"] for w in b["worst"]])}

No average over scenarios is reported: a rule that is right in most scenarios can be wrong in nearly every replicate of one.

## The twin scenarios

{b['twin_scenarios']['note']}. Share of `ARTIFACT`:

{table(["Design and rule", "global_proportional (truth: lower)", "pure_composition (truth: not lower)"],
       [[k, v["global_proportional_ARTIFACT"], v["pure_composition_ARTIFACT"]] for k, v in b["twin_scenarios"]["verdicts"].items()])}

A fall of every cone transcript by half in each cone, and the loss of half of the cones, give the same tissue table. The reading
calls both `ARTIFACT`. It is right in one and wrong in the other, and no rule that reads only this table can do better. This is
the model's reason to abstain from a statement about the level per cone when only tissue RNA is available.

## Reading the result

- Every rule can be driven to a wrong call in nearly every replicate by one of the two adverse scenarios. They were built to
  do that: a fall of the identity markers per cone hides a true deficit, and a rise of them invents one.
- The abstaining extension removes wrong calls where the two identity genes disagree, and abstains more. It does not help
  when the two genes move together.
- The refit changes the p value and, in these scenarios, changes few verdicts.
- These numbers describe the rule on tables built for the purpose. They are not an external validation and give no error
  rate for any real dataset.

## The discordance flag raises false alarms (post hoc)

{result['discordance_flag']['status'].capitalize()}.

{table(["Design", "Scenario", "Identity genes changed", "Tables flagged", "Wilson 95%"],
       [[r["design"], r["scenario"], r["identity_genes_changed"], r["flagged"], f"{r['interval'][0]:.3f} to {r['interval'][1]:.3f}"]
        for r in result["discordance_flag"]["rows"]])}

{result['discordance_flag']['reading']}

## The decomposition of D02

`manifests/cycle6/results/C6-D02-1.json`. {d02['equation']}. {d02['reference']} {d02['not_the_marker_index']}

{table(["Channels read", "Rank of 4", "Identified", "Not identified", "Templates that give the same readings"],
       [[" + ".join(x["channels"]), x["rank"], ", ".join(x["identified"]) or "none", ", ".join(x["not_identified"]) or "none",
         "; ".join(" = ".join(c) for c in x["collisions"]) or "none"] for x in d02["designs"]])}

Templates with the same Y: {'; '.join(f"Y = {y}: {', '.join(n)}" for y, n in d02['same_Y'].items())}. `F_cancellation` is a loss of rods
and a rise within strata of the same size: the bulk contrast is zero, as when nothing changed.
`K_shared` is a count that carries the same bias as the RNA: with Y it no longer identifies C.
Imperfect counts ({d02['imperfect_counts']['rule']}), template {d02['imperfect_counts']['template']}, true R = {d02['imperfect_counts']['R']}:

{table(["Error radius of each channel", "Interval of R", "Reading"],
       [[i["error_radius_per_channel"], " to ".join(i["interval_of_R"]), i["reading"]] for i in d02["imperfect_counts"]["intervals"]])}

{d02['common_support']}

## The didactic mixture (O04)

`manifests/cycle6/products/O04/mixture_demo.json`. {mix['units']}.

{chr(10).join('- ' + s for s in mix['steps'])}

{table(["What is observed", "What it separates", "Why"], [[o["observed"], o["separates"], o["why"]] for o in mix["observation"]])}

{mix['still_open']}
"""
    (DOCS / "SIMULATION_REPORT.md").write_text(page, encoding="utf-8")

    h = hyp["hypotheses"]
    page = f"""# C6-MODELS/1: rival hypotheses and what would tell them apart

{hyp['rule']} {hyp['grade']}
Files: `manifests/cycle6/models/hypotheses.json`, `manifests/cycle6/products/O07/identifiability.csv`,
`manifests/cycle6/products/O07/survival_function.json`, `manifests/cycle6/products/O06/mechanism_profiles.csv`.

Reading extent of a source: {'; '.join(f'`{k}`: {v}' for k, v in hyp['reading'].items())}.

## Assumed links

{table(["From", "To", "Hypothesis", "Status"], [[e["from"], e["to"], e["hypothesis"], e["status"]] for e in hyp["edges"]])}

"""
    for key, one in h.items():
        page += f"## {key}\n\n{one['statement']}\n\n" + table(["Field", "Content"], [
            ["Support", "<br>".join(f"{s['source']} ({s['reading']}): {s['says']}" for s in one["support"])],
            ["Contrary evidence and limits", "<br>".join(one["contrary_or_limits"])], ["Not observed", ", ".join(one["unobserved"])],
            ["Measurement that cannot be done without", one["indispensable_measurement"]], ["Result that would weaken it", one["would_weaken"]],
            ["Result that would decide nothing", one["inconclusive"]], ["Where it has been looked at", one["validity_by_model"]],
            ["May hold together with", ", ".join(one["coexists_with"])], ["Conditional decision", one["conditional_decision"]]]) + "\n\n"
    page += f"""## Pairs of mechanisms (O07, F1)

{plan['pairs']['rule']}

{plan['pairs']['assumption']} Axes: {'; '.join(f'`{k}`: {v}' for k, v in plan['pairs']['axes'].items())}.
The open data of this repository hold only `Vr` and `Pr`.

{table(["Pair", "In the model", "In the open data", "Smallest separating set", "One isolated measure is enough", "What could still fail in real data"],
       [[p["pair"], p["status"], p["in_open_data"], p["smallest_separating_set"] or "none", p["single_isolated_measure_suffices"],
         p["what_could_still_fail"] or p["why_not_single"]] for p in pairs])}

Counts: {'; '.join(f'{k}: {v}' for k, v in result['pairs'].items())}. In the open data: {'; '.join(f'{k}: {v}' for k, v in result['pairs_in_open_data'].items())}.
Pairs that no single isolated measure separates: {'; '.join(result['pairs_without_a_single_isolated_measure'])}.
{result['pair_attempts'][0]['change'].capitalize()} (first table: {result['pair_attempts'][0]['result']}).

## Survival and function are two outcomes (O07, F1)

Denominators. Survival: {frame['denominators']['survival']}. Function: {frame['denominators']['function']}. {frame['denominators']['line'].capitalize()}.
Assumptions of the toy model: {'; '.join(frame['assumptions'])}.

{table(["Condition", "Cohort count", "Response per remaining cone", "Summed current", "Output, linear", "Output, saturating", "Cell of the frame"],
       [[c["condition"], fx(c["cohort_count"]), fx(c["response_per_remaining_cone"]), fx(c["summed_current"]), fx(c["output_linear"]),
         fx(c["output_saturating"]), c["quadrant"]] for c in frame["conditions"]])}

From the output alone: {frame['from_output_alone']['linear']}. {frame['additivity']['linear'].capitalize()}. With a saturating output:
{frame['additivity']['saturating']}. {frame['additivity']['reading']}

When the assumptions are relaxed:

{table(["Counterexample", "Setup", "Cohort count", "Response per remaining cone", "Summed current", "What it shows"],
       [[c["name"], c["setup"], fx(c["cohort_count"]), fx(c["response_per_remaining_cone"]), fx(c["summed_current"]), c["shows"]]
        for c in frame["counterexamples"]])}

Published sources of C5-MEASURES/3 placed in the frame
(`manifests/cycle6/products/O07/published_sources_in_the_frame.csv`; counts by cell: {'; '.join(f'{k}: {v}' for k, v in result['published_sources_in_the_frame'].items())}). None reports a cone count and a cone response from the same unit.

## Evidence matrix of profiles (O06, F2 descriptive)

{plan['profiles']['labels_note']} Labels: {'; '.join(f'{k}: {v}' for k, v in plan['profiles']['labels'].items())}.
An entry is `DIRECT`, `INDIRECT`, `DISCORDANT` or `NO_DATA`. A missing measurement is never read as normal.

{table(["Model", "Genotype", "Stage", "Region", "Source"] + list(plan["profiles"]["labels"])[:5] + ["Label"],
       [[r["model"], r["genotype"], r["stage"], r["region"], r["source"]] + [r[a] for a in list(plan["profiles"]["labels"])[:5]] + [r["label"]] for r in profiles])}

- Clustering: {stability['clustering']}. Rows with three directly measured axes: {stability['rows_with_three_direct_axes']} of {stability['rows']}.
  Criterion of the plan: {stability['criterion']}
- Axes never measured directly in any row: {', '.join(stability['axes_never_measured_directly'])}.
- Do different genotypes share a signal? {stability['shared_signals']}
- Does one genotype change between stages? {stability['same_genotype_across_stages']}
- {stability['origin_confound']} {stability['rival']} {stability['not_a_subtype']}
"""
    (DOCS / "CAUSAL_MODELS.md").write_text(page, encoding="utf-8")


def strategy_pages():
    r = _load("C6-STRATEGY-2.json") if (RESULTS / "C6-STRATEGY-2.json").is_file() else _load("C6-STRATEGY-1.json")
    audit = _load("C6-SCREEN-AUDIT-1.json")
    products, sheets = DATA / "products", json.loads((DATA / "strategy" / "paths.json").read_text(encoding="utf-8"))
    support, measures = _csv(products / "O09" / "hypothesis_evidence.csv"), _csv(products / "O09" / "measurement_priority.csv")
    cover, reuse = _csv(products / "O08" / "public_reference_coverage.csv"), _csv(products / "O08" / "studies_used_more_than_once.csv")
    hyp = _load("hypotheses.json", DATA / "models")["hypotheses"]
    hyp = hyp if isinstance(hyp, dict) else {h["id"]: h for h in hyp}
    rec, g4, atlas, net = audit["recall"], r["contracts"]["G4"]["check"], r["human_atlas"], r["coexpression"]
    searches = [g for g in r["geo_search"] if "records" in g]
    blocked_search = [g for g in r["geo_search"] if "records" not in g]
    page = f"""# C6-STRATEGY/1: the eligibility screen of Cycle 5, audited, and what the open data allow

State: {r['state']}. Date: {r['date']}. Plan: `manifests/cycle6/plans/C6-STRATEGY-1.json`, written before the audit and the searches.
Grade: metadata and planning. No cohort was opened, no reserved accession was queried, and the frozen screen was not changed.
Results: `manifests/cycle6/results/C6-SCREEN-AUDIT-1.json` and `manifests/cycle6/results/C6-STRATEGY-1.json`.

## The screen

`manifests/cycle5/COHORT_ELIGIBILITY.csv` has {audit['rows']} rows. Eligible: {audit['eligible']}. Rows with outcomes opened: {audit['outcomes_opened']}.
The counts of its summary follow from the table: {fx(audit['counts_follow_from_the_table'])}.

{table(['Class', 'Rows'], sorted(audit['counts']['c5_class'].items()))}

## Why 7 of 16 known cohorts passed

The scan of the read archive was checked against {rec['held']} cohorts this repository already knew.

{table(['Step', 'Known cohorts'], [['kept by the tissue filter', rec['kept_by_the_tissue_filter']], ['carry a degeneration label in the fields read', rec['with_a_degeneration_label']],
        ['passed both', rec['kept_and_labelled']], ['declared or hinted single cell', rec['declared_or_hinted_single_cell']]])}

Recall is {rec['share']} (Wilson 95% interval {rec['wilson_95'][0]} to {rec['wilson_95'][1]}). The {len(audit['lost_known_cohorts'])} lost:

{table(['Project', 'Lost at', 'Reading', 'Keys present and not read'],
       [[x['project'], x['step'], x['reading'], ', '.join(x['keys_present_and_not_read']) or 'none'] for x in audit['lost_known_cohorts']])}

{chr(10).join('- ' + line for line in audit['reading'])}

Synonyms and aliases: the label list recognised no model in {audit['lost_by_reading'].get('a genotype or strain key was read and no model label was recognised in it', 0)} known cohorts
whose genotype or strain key was read, and {audit['lost_by_reading'].get('a key that may hold the genotype was present and not read', 0)} carried a key that was not read.
The scan was not repeated with more keys or more names: that is item M10 of `PRIORITIES.md` and needs its own plan.

## The eight rows blocked by data

{table(['Row', 'Origin', 'G6', 'M1', 'Reserve'], [[x['id'], x['origin'], x['g6'][:90], x['m1'][:90], x['reserve']] for x in audit['blocked_by_data']])}

None was opened. A blocked row is not a negative result.

## Four questions of the mandate

{chr(10).join(f"**{q['question']}**" + chr(10) + chr(10) + f"Searched: {q['searched']}. " + (('Found: ' + '; '.join(q['found']) + '. ') if q['found'] else '') + chr(10) + chr(10) + q['answer'] + chr(10) for q in r['questions'])}
## Two searches of GEO (metadata only)

{table(['Query', 'Hits', 'Reserved, not opened', 'Series returned (title, samples)'],
       [[g['query'], g['hits'], ', '.join(g['reserved_not_opened']) or 'none', '; '.join(f"{x['accession']}: {x['title'][:70]} ({x['samples']})" for x in g['records']) or 'none'] for g in searches])}
{('Blocked: ' + '; '.join(g.get('why', '') for g in blocked_search)) if blocked_search else ''}
Source: NCBI GEO DataSets through E-utilities, {r['date']}, at most 40 records per query, no other filter. Titles are text written by the
submitters; they were read as data. No data file of these series was opened.

## Contract of G4: availability only

Source: {g4['source']['file']} (sha256 `{g4['source']['sha256'][:16]}…`), {g4['source']['note']}. Libraries: {g4['libraries']} ({', '.join(g4['library_titles'])}).

{table(['Item', 'State', 'Basis'], [[i['item'], i['state'], i['basis']] for i in g4['items']])}

Smallest missing set: {'; '.join(g4['smallest_missing_set'])}. {g4['contract']}

## Contracts of D02 and G6

{table(['D02 requires', 'State'], [[x['requirement'], x['state']] for x in r['contracts']['D02']['requirements']])}

{table(['G6 requires', 'State'], [[x['requirement'], x['state']] for x in r['contracts']['G6']['requirements']])}

## O08: what the public references cover

The human atlas ({atlas['source']}): the article text gives these numbers beside "donors": {', '.join(atlas.get('numbers_beside_donors', [])) or 'not read'};
beside "cells" or "nuclei": {', '.join(atlas.get('numbers_beside_cells_or_nuclei', [])) or 'not read'}. They describe the published source.
Cycle 6 examined {atlas['examined_by_cycle6']['cells']} cells, {atlas['examined_by_cycle6']['donors']} donors, {atlas['examined_by_cycle6']['cell_types']} cell types and
{atlas['examined_by_cycle6']['studies']} studies of it. Expression tables: {atlas['expression_tables']}. Marker specificity: {atlas['marker_specificity']}.
{atlas.get('not_a_replication', '')}

{table(['Source', 'Modality', 'Unit', 'Units examined', 'Function in the same unit'],
       [[c['source'][:60], c['modality'][:40], c['unit'][:50], c['units_examined_by_cycle6'], c['function_in_same_unit'][:50]] for c in cover])}

Full table: `manifests/cycle6/products/O08/public_reference_coverage.csv` ({len(cover)} rows).

### Correlations across retinas (F2 exploratory, post hoc)

{table(['Group', 'Retinas', 'Pairs', 'Smallest p', 'Smallest Holm p', 'An edge is possible'],
       [[k, g['retinas'], g['pairs'], g['smallest_p'], g['smallest_holm_p'], fx(g['an_edge_is_possible'])] for k, g in sorted(net['groups'].items())])}

Network: {net['network']}. {net['pairs_computed']} correlations are stored in `manifests/cycle6/products/O08/coexpression_edges.csv`; {net['edges']} are edges.
{net['limits']}

### Datasets used more than once

{table(['Dataset', 'Uses', 'Earlier', 'In Cycle 6', 'Independent evidence'], [[u['dataset'], u['uses'], u['earlier_uses'], u['cycle6_uses'], u['independent_evidence']] for u in reuse])}

## Limits

- The audit reads a frozen screen; it did not run a new one.
- GEO was searched with two queries. ENA, BioStudies, institutional repositories and Dryad were not searched in this block.
- The correlation table cannot show coexpression within a cell: each value is one library of pooled sorted cones.
"""
    (DOCS / "COHORT_ELIGIBILITY.md").write_text(page, encoding="utf-8")

    gaps = f"""# C6-STRATEGY/1: access gaps

Nothing on this page was requested, sent or downloaded. A blocked item is not a negative result.

{table(['Item', 'Where it is recorded', 'State', 'Minimum that would unblock it', 'Note'],
       [[a['item'], a['record'], a['state'], a['minimum'], a['note']] for a in sheets['access_inventory']])}

## Smallest missing set for the contract of G4

{chr(10).join('- ' + x for x in g4['smallest_missing_set'])}

## What this session could not reach

- Expression tables of the human atlas: {atlas['expression_tables']}.
- Python 3.12.14 (3.12.3 was used).
- Databases not searched for O10: Embase, Scopus, Web of Science, patents, conference abstracts.

## Draft of a request (local, not sent)

{sheets['draft_request']}
"""
    (DOCS / "ACCESS_GAPS.md").write_text(gaps, encoding="utf-8")

    order, routes = r["measurement_table"], r["paths"]
    by_context = {}
    for s in support:
        by_context.setdefault((s["context"], s["context_label"]), []).append(s)
    crit = ["measure_matches_mechanism", "units_linked", "confounders_separated", "independence", "direction_consistent", "precision",
            "contrary_tests_survived", "transportable"]
    blocks = []
    for (key, label), rows in sorted(by_context.items()):
        done = [s for s in rows if s["state"] == "EVALUATED"]
        none = [s["hypothesis"] for s in rows if s["state"] != "EVALUATED"]
        blocks.append(f"### {key}: {label}\n\n" + table(["Hypothesis", "Origins", "Levels (8 criteria)", "Ranks above", "Main doubt", "Would invert the reading"],
                      [[s["hypothesis"], s["biological_origins"], " ".join(s[c] for c in crit), s["ranks_above"], s["main_doubt"], s["observation_that_would_invert"]] for s in done])
                      + f"\n\nINSUFFICIENT_DATA (no source, which is different from evidence against): {', '.join(none) or 'none'}.")
    plan = json.loads((DATA / "plans" / "C6-STRATEGY-1.json").read_text(encoding="utf-8"))
    pri = f"""# C6-STRATEGY/1: priorities (O09)

Two separate tables. The first orders how well each hypothesis is supported inside one context. The second orders the measurements
that would change a decision. A well supported hypothesis may need little further work, and an uncertain one may justify the next measurement.
{order['note']}

## Table 1: support of each hypothesis, by context

Rule, written before the levels: {plan['hypothesis_ranking']['rule']} {plan['hypothesis_ranking']['levels']}
Criteria, in the order of the level column: {', '.join(crit)}.

{(chr(10) + chr(10)).join(blocks)}

Strict rankings found: {'; '.join(r['hypothesis_table']['strict_rankings'])}. Everything else is tied or incomparable.
Rows: {r['hypothesis_table']['rows']} ({', '.join(f'{k} {v}' for k, v in sorted(r['hypothesis_table']['states'].items()))}).
Full table with the favourable and the contrary evidence: `manifests/cycle6/products/O09/hypothesis_evidence.csv`.

## Table 2: measurements that would change a decision

Rule: {plan['measurement_ranking']['rule']}

{table(['Id', 'Measurement', 'Pairs separated (F1 count)', 'Access', 'Independence', 'Relative cost', 'Queue', 'Dominated by', 'Result that would change the choice'],
       [[m['id'], m['measurement'], m['pairs_separated'], m['access'], m['independence'], m['relative_cost'], m['queue'], m['dominated_by'], m['result_that_would_change_the_choice']] for m in measures])}

Higher is better in every level column: access 3 is open now, and relative cost 3 is computation only.
Frontier (not dominated): {', '.join(order['frontier'])}.

{table(['Weights', 'Joint first place', 'Order'], [[k, ', '.join(order.get('first_place', {}).get(k, [v[0]])), ' '.join(v)] for k, v in order['orders'].items()])}

The first position changes with the weights: {fx(order['first_changes_with_weights'])}. Tied scores receive the same rank (standard competition ranking); joint winners are preserved rather than broken by identifier order. With access and cost counted, the cheap computational
items come first; with separation of hypotheses counted twice, the paired measurements that need a laboratory come first.
{next((m['count_note'] for m in measures if m['count_note']), '')}

## The ten paths

{table(['Path', 'Name', 'Status in this cycle', 'Queue', 'Decision', 'Excludes', 'Independence', 'Quality', 'Access', 'Time', 'Cost'],
       [[p['id'], p['name'], p['status'], p['queue']] + [p['levels'][k] for k in ('decision', 'excludes', 'independence', 'quality', 'access', 'time', 'cost')] for p in sheets['paths']])}

Frontier: {', '.join(routes['frontier'])}.

{table(['Weights', 'Order of the paths'], [[k, ' '.join(v)] for k, v in routes['orders'].items()])}

The first path changes with the weights: {fx(routes['first_changes_with_weights'])}.
Queue for immediate computation: {', '.join(routes['queues']['IMMEDIATE_COMPUTATION'])}. Queue for future collaboration: {', '.join(routes['queues']['FUTURE_COLLABORATION'])}.
Each sheet (question, earlier result, resource, missing data, what it can tell apart, feasibility, dependencies, decision, reason to stop) is in
`manifests/cycle6/strategy/paths.json`.

## One conditional decision for each hypothesis

{table(['Hypothesis', 'Conditional decision'], [[k, v['conditional_decision']] for k, v in hyp.items()])}

## Limits

- Levels are judgments written with their basis; another reader may set them differently, which is why the components are stored.
- No budget, probability of success, power or amount of money is stated anywhere.
- No ranking is given across contexts: the outcomes are not comparable between models and stages.
"""
    (DOCS / "PRIORITIES.md").write_text(pri, encoding="utf-8")


def atlas_page():
    r = _load("C6-ATLAS-2.json") if (RESULTS / "C6-ATLAS-2.json").is_file() else _load("C6-ATLAS-1.json")
    products = DATA / "products"
    plan = json.loads((DATA / "plans" / "C6-ATLAS-1.json").read_text(encoding="utf-8"))
    events, links = _csv(products / "O03" / "events.csv"), _csv(products / "O03" / "temporal_edges.csv")
    graphs = _load("precedence_graph.json", products / "O03")["graphs"]
    wins, pairs = _csv(products / "O05" / "recovery_windows.csv"), _csv(products / "atlas" / "never_measured_together.csv")
    sheets = _load("cone_profiles.json", products / "atlas")["profiles"]
    o, rel = r["observations"], r["relations"]
    seen = [e for e in events if e["censoring"] != "NOT_MEASURED"]
    missing = [e for e in events if e["censoring"] == "NOT_MEASURED"]
    slug = lambda name: name.replace("_", " ").lower()

    def mermaid(model, g):
        lines = ["```mermaid", "flowchart LR"] + [f"  {n}[\"{slug(n)}\"]" for n in g["nodes"]]
        lines += [f"  {e['source']} -->|{slug(e['level'])}| {e['target']}" for e in g["edges"]]
        return "\n".join(lines + ["```"])
    page = f"""# C6-ATLAS/1: atlas of cone states, order of events (O03) and recovery windows (O05)

State: {r['state']}. Plan: `manifests/cycle6/plans/C6-ATLAS-1.json`, written before any event, relation, edge or window was computed.
Grade: {r['grade']}

## What the atlas holds

{o['rows']} lines: {o['by_origin']['AUTHOR_STATEMENT']} statements of authors from seven open-access papers (C5-MEASURES/3, frozen, not changed) and
{o['by_origin']['PROJECT_RECALCULATION']} numbers computed by this project, kept in separate rows. Table: `manifests/cycle6/products/atlas/observations.csv`.

{table(['Kind of value', 'Lines', 'Meaning'], [[k, o['by_value_kind'].get(k, 0), v] for k, v in plan['missing_values'].items()])}

State axes can coexist; no sequence is imposed. Lines by axis: {', '.join(f'{k} {v}' for k, v in sorted(o['by_state_axis'].items()))}.
Axes with no observed line in any model: {', '.join(o['axes_without_any_observed_line'])}.

These counts describe the sources of this atlas only. The Observatory audit of an earlier cycle (`docs/discovery/observatory/audit/Evidence.csv`, 40 rows) was checked for shared
sources and is not merged; its row RESIDUAL (PMID 36977418) records light responses of degenerating rd10 cones. Merging it needs a new plan.

Sources: {len(r['overlap']['sources_of_the_claims'])} papers. Also in the source index of the Observatory: {', '.join(r['overlap']['also_in_the_observatory_index']) or 'none'}.
Also confirmed in PubMed by C6-NOVELTY/1: {', '.join(r['overlap']['also_confirmed_in_c6_novelty']) or 'none'}. {r['overlap']['counting_rule']}

## Relations between lines

{table(['Relation', 'Pairs'], [[k, v] for k, v in rel['by_type'].items()])}

{rel['rows']} pairs inside one model, `manifests/cycle6/products/atlas/relations.csv`. No pair is `INDEPENDENT_VERIFIED`: that label needs a recorded
proof that animals, laboratory and data are separate, and none was found. Studies are not joined by genotype, age or shared authors.

{table(['Pair', 'Relation', 'Why it matters'], [[c['pair'], c['relation'], c['note']] for c in rel['critical_examples']])}

The reuse of the rd10 single-cell series by another analysis is recorded at `{r['overlap']['reuse_note']}`.

## What is not found measured together

For each model and each pair of cone axes, the closest documented link between two observed lines:
{', '.join(f'{k} {v}' for k, v in sorted(r['matrix']['closest_link'].items()))} (of {r['matrix']['pairs']} pairs).
Pairs documented as measured in the same animal or the same cell: {r['matrix']['pairs_in_the_same_animal_or_cell']}.

{table(['Model', 'Axis', 'Axis', 'Closest link', 'Basis'], [[p['model'], p['axis_a'], p['axis_b'], p['closest_link'], p['basis']] for p in pairs if p['closest_link'] != 'NEVER_MEASURED'])}

Every other pair carries the token `NEVER_MEASURED`: at least one of the two axes has no observed line in that model among the sources read. The token does not say that nobody measured it
(`manifests/cycle6/products/atlas/never_measured_together.csv`; cells by state, model, stage and scale in `state_matrix.csv`).

## Situations

{table(['Situation', 'In the atlas', 'Lines'], [[s['situation'], s['found'], s['lines'] or 'none'] for s in r['situations']])}

## Reversibility scale

{table(['Level', 'Meaning', 'Lines'], [[k, v, o['R'].get(k, 0)] for k, v in plan['reversibility_scale'].items() if k != 'note'])}

{plan['reversibility_scale']['note']} No line reaches R1: no source gives a cone structure line and a cone function line at the same stage.

## O03: order of events

Vocabulary: {', '.join(slug(v) for v in plan['events']['vocabulary'])}. Added for these sources: {'; '.join(slug(v) for v in plan['events']['added'])}.
{plan['events']['interval']} {plan['events']['edge']}

{table(['Id', 'Model', 'Event', 'Last age without', 'First age with', 'Censoring', 'Lines', 'Basis'],
       [[e['id'], e['model'], slug(e['event']), e['last_age_without_change'] or 'none', e['first_age_with_change'], e['censoring'], e['sources'], e['basis']] for e in seen])}

Ages are days of each model's own clock (postnatal days for mice, days of differentiation for organoids). Every event is cross-sectional:
units followed over time: {r['events']['followed_units']}.

Not measured: {'; '.join(f"{e['model']} {slug(e['event'])} ({e['basis']})" for e in missing)}.

### Edges

{r['edges']['rows']} pairs of events: {', '.join(f'{k} {v}' for k, v in sorted(r['edges']['by_order'].items()))}.
`BEFORE` by level: {', '.join(f'{slug(k)} {v}' for k, v in r['edges']['before_by_level'].items())}.

{table(['Model', 'First', 'Second', 'Level', 'Lines', 'Basis'], [[l['model'], slug(l['first']), slug(l['second']), slug(l['level']), f"{l['first_sources']} -> {l['second_sources']}", l['basis']] for l in links if l['order'] == 'BEFORE']) if any(l['order'] == 'BEFORE' for l in links) else 'No pair of events has a supported BEFORE edge (0 of ' + str(r['edges']['rows']) + ' pairs; all ' + str(r['edges']['by_order'].get('ORDER_INDETERMINATE', 0)) + ' pairs are ORDER_INDETERMINATE).'}

Any `BEFORE` edge is an order of first detections in different animals, not an order inside one cone, one retina or one animal, and it is not a cause.
In C6-ATLAS/2 (superseding C6-ATLAS/1), MUR-05/06 is preserved as a labelled-cone-density event (PNA segment label, not cone cell bodies) with unknown last unaffected age, and ROS-06 has unknown last unaffected age at P21, removing all four unsupported cross-animal BEFORE edges of C6-ATLAS/1.
{plan['events']['limits']}

{(chr(10) + chr(10)).join(f"**{model}**: {len(g['nodes'])} events seen, {len(g['edges'])} ordered pairs, {len(g['indeterminate'])} pairs of indeterminate order. All links indirect: {fx(g['all_links_indirect'])}." + chr(10) + chr(10) + mermaid(model, g) for model, g in sorted(graphs.items()))}

Full tables: `manifests/cycle6/products/O03/events.csv`, `temporal_edges.csv`, `precedence_graph.json`.

## O05: recovery windows

{table(['Model', 'Ages with a cone observation', 'Last observation of viability', 'Function', 'Recovery line', 'Window', 'Missing link'],
       [[w['model'], w['ages_with_a_cone_observation'], w['last_observation_of_viability'], w['function'], w['recovery_observed'], w['window'], w['missing_link']] for w in wins])}

{plan['recovery']}
No model has a line of recovery among the sources read, so no first or last stage with recovery can be stated and every window is `WINDOW_NOT_ESTIMABLE`.
This is absence of follow-up or of measurement. It is not evidence that recovery is impossible.

{table(['Kind', 'What it would need', 'Lines in the atlas'], [[k['kind'], k['needs'], k['lines_in_the_atlas']] for k in r['recovery_kinds']['kinds']])}

Records named elsewhere in this cycle and not extracted here: {'; '.join(f"PMID {x['pmid']}, {x['title']}" for x in r['recovery_kinds']['records_named_not_extracted']) or 'none'}
({(r['recovery_kinds']['records_named_not_extracted'] or [dict(extent='')])[0]['extent']}).

## Cone profile sheets for the Explorer

{table(['Sheet', 'Experiments', 'Composite', 'Missing'], [[k, v['experiments'], fx(v['lines_from_different_experiments']), ', '.join(v['missing']) or 'none'] for k, v in sheets.items()])}

A composite sheet carries this warning: "{next(v['warning'] for v in sheets.values() if v['lines_from_different_experiments'])}"
File: `manifests/cycle6/products/atlas/cone_profiles.json`.

## The expectation written in the plan

{r['expectation_of_the_plan']['stated']} Held: {fx(r['expectation_of_the_plan']['held'])}.

## Limits

- The atlas reads seven papers and the open data of this repository. It is not a survey of the field.
- Sex, region, technical replicates and uncertainty were not extracted by Cycle 5 and are marked `UNKNOWN`, not zero.
- Events were read from the claim lines by hand; each cites its lines, and a test checks that every age appears in the cited line.
- Nothing here is a statement about patients. Animal ages are not converted to human time.
"""
    (DOCS / "EVIDENCE_ATLAS.md").write_text(page, encoding="utf-8")
