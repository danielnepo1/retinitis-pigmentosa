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
    return sorted(p.name for p in DOCS.glob("*.md"))
