# C6-REVIEW/1: the review comments of pull request 24

Source: copilot-pull-request-reviewer on pull request 24, read on 2027-01-01 after the merge. Frozen plans, results and modules are not edited. Each correction lives in retina_cycle6 under its own identifier.

Comments: 11. Handled: 11. A merged verdict changes: no.
Machine record: `manifests/cycle6/review_pr24.json`. Plan: `manifests/cycle6/plans/C6-REVIEW-1.json`.

| Comment | Where | Disposition | Identifier | A merged verdict changes |
|---|---|---|---|---|
| 5114912073 | `retina_cycle5/artifact.py:308` | FIXED_UNDER_NEW_IDENTIFIER | C6-REFIT/1 part A | no |
| 5114912099 | `retina_cycle5/states.py:131` | FIXED_UNDER_NEW_IDENTIFIER | C6-REFIT/1 part B | no |
| 5114912089 | `retina_cycle5/battery.py:248` | FIXED_UNDER_NEW_IDENTIFIER | C6-SEAL/1 | no |
| 5114912112 | `retina_cycle5/artifact.py:583` | FIXED_UNDER_NEW_IDENTIFIER | C6-REPLAY/1 | no |
| 5114912178 | `retina_cycle5/within_cone.py:244` | FIXED_UNDER_NEW_IDENTIFIER | C6-REPLAY/1 | no |
| 5114912167 | `retina_cycle5/sorted_cones.py:87` | FIXED_UNDER_NEW_IDENTIFIER | C6-AUDIT/1 | no |
| 5114912198 | `manifests/cycle5/sorted/plan.json:815; docs/cycle5/SORTED_CONES.md:308` | CLARIFIED | C6-INFLUENCE/1 (both_groups_paired) | no |
| 5114912121 | `retina_cycle5/controls.py:116` | FIXED_UNDER_NEW_IDENTIFIER | C6-REVIEW/1 | no |
| 5114912143 | `retina_cycle5/eligibility.py:74` | FIXED_UNDER_NEW_IDENTIFIER | C6-REVIEW/1 | no |
| 5114912153 | `retina_cycle5/methods.py:124` | FIXED_UNDER_NEW_IDENTIFIER | C6-DEPTH/1 | no |
| 5114912210 | `retina_cycle5/states.py:14` | CLARIFIED | C6-REVIEW/1 | no |
| owner | `docs/cycle5/README.md:53-54` | FIXED_IN_PLACE | owner's adjustment E | no |

"n/a" in the last column means that the check is not finished; the entry below says how far it got.

## 5114912073 — `retina_cycle5/artifact.py:308`

The control means, the gene states and the indices are computed again for every assignment (R1), and a label-free reference is reported beside it (R2).

Found: An exact p changes in 9 of 14 readings. Verdicts under the refit: main {'ARTIFACT': 4, 'INDETERMINATE': 3, 'SURVIVES': 0}, identity-only {'ARTIFACT': 1, 'INDETERMINATE': 6, 'SURVIVES': 0}. With the refit a design of 3 against 3 can give 1/20, because the refitted statistic is not symmetric.

Evidence: `manifests/cycle6/results/C6-REFIT-1A.json`

## 5114912099 — `retina_cycle5/states.py:131`

The wild-type references and the bounds are fitted again for every assignment, on the development seeds 11 and 12 (F1).

Found: Status VERIFIED: 160 of 160 cohorts. Recorded rows reproduced exactly: 640 of 640. Of 275 tests, p changes in 137 and the verdict of the test in 0. Readings of the battery that change: 0.

Evidence: `manifests/cycle6/results/C6-REFIT-1B.json`

## 5114912089 — `retina_cycle5/battery.py:248`

An addendum pins battery.py and the digest of its rule tables beside the five files of the seal. A sealed run is valid only if retina_cycle6.review.check_battery_seal passes when it starts.

Found: The two development runs were sealed without battery.py and that cannot be repaired afterwards. The battery of main gives their recorded rows again (part B above). The sealed seed was not run.

Evidence: `manifests/cycle6/battery_seal_addendum.json`

## 5114912112 — `retina_cycle5/artifact.py:583`

retina_cycle6.review.guarded_replay runs the module with its outputs in a temporary folder, compares the bytes and raises on a difference. It never writes into a frozen folder.

Found: result.json is reproduced byte for byte. The frozen page docs/cycle5/ARTIFACT.md has 530 lines and the generated one 457: a plain replay would have replaced the page and dropped what was added after the run.

Evidence: `manifests/cycle6/results/C6-REPLAY-1.json`

## 5114912178 — `retina_cycle5/within_cone.py:244`

The same guard, for the within-cone module.

Found: docs/cycle5/WITHIN_CONE.md: same bytes; manifests/cycle5/within_cone/result.json: same bytes

Evidence: `manifests/cycle6/results/C6-REPLAY-1.json`

## 5114912167 — `retina_cycle5/sorted_cones.py:87`

retina_cycle6.sorted_audit.describe gives LIBRARY_BELOW_MINIMUM and no level for a library with a total of zero. A test shows the old function raising ZeroDivisionError on the same input.

Found: No library of the recorded run is near zero, so no recorded value depends on it.

Evidence: `tests/cycle6/test_audit.py`

## 5114912198 — `manifests/cycle5/sorted/plan.json:815; docs/cycle5/SORTED_CONES.md:308`

The recorded pairing merges the retinas of one group at a time. Both groups merged at once were not checked.

Found: Both groups merged into three supposed mice each: 225 pairings, 20 assignments, smallest p 1/10. All 225 pairings give p = 1/10 and none is below 1/20. The sentence 'the pairing reading bounds this' holds for one group at a time only. If each mouse gave both retinas in both groups, the registered rule would read INDETERMINATE (P_NOT_BELOW_ALPHA). The animal of each retina is not reported, so this is not decided.

LOWER stays as recorded. Its dependence on the unit is now stated.

Evidence: `manifests/cycle6/results/C6-INFLUENCE-1.json`

## 5114912121 — `retina_cycle5/controls.py:116`

retina_cycle6.review.selection_loss leaves out states without cells and merges equal levels.

Found: For levels [4, 1], shares [1, 0] and target 2 the old function raises ZeroDivisionError; the new one answers that selection alone cannot reach the target. For shares above zero both agree.

Evidence: `tests/cycle6/test_review.py`

## 5114912143 — `retina_cycle5/eligibility.py:74`

The models column is written again in a fixed order in manifests/cycle6/cohort_eligibility_models.csv. The frozen table is not edited.

Found: 55 of 141 frozen cells hold the text of a Python set, 47 of them with two or more members, whose order is not fixed between runs. The class of a row tests membership and does not depend on the order.

Evidence: `manifests/cycle6/cohort_eligibility_models.csv`

## 5114912153 — `retina_cycle5/methods.py:124`

The depth flag is computed again from the depth without the outcome genes, on the development cohorts (F1).

Found: 480 readings: the flag changes in 0.

Evidence: `manifests/cycle6/results/C6-DEPTH-1.json`

## 5114912210 — `retina_cycle5/states.py:14`

The claim is restricted. A count of cone cell bodies made without RNA can refute selection by survival: the account in which the low-Gnat2 cones are the ones left alive. It cannot refute selection at recovery or at identification, where cells that are alive are lost in dissociation or are not called cones.

Found: Those two routes need a measurement of capture by state, which no count of cell bodies gives.

Evidence: `docs/cycle6/REVIEW_PR24.md`

## Stale index lines — `docs/cycle5/README.md:53-54`

The two status lines of gates RC5-7 and RC5-8 now say that they are the interim close-out and what came after.

Found: The approval of pull request 24 at d594c053 is the owner's statement. The audit record is not in the repository.

Evidence: `docs/cycle5/README.md`

## Detail for comment 5114912073: the refit of C5-ARTIFACT/1

R0 is the recorded procedure (indices fixed, labels permuted). R1 computes the control means, the gene states and the indices
again for every assignment. R2 uses a reference that does not look at the labels (the mean of all samples).

| Reading | Recorded | R0 | R1 refit | R2 pooled |
|---|---|---|---|---|
| identity_only | 1 / 0 / 6 | 1 / 0 / 6 | 1 / 0 / 6 | 1 / 0 / 6 |
| main | 4 / 0 / 3 | 4 / 0 / 3 | 4 / 0 / 3 | 4 / 0 / 3 |

Counts are ARTIFACT / SURVIVES / INDETERMINATE over the seven contrasts. Readings whose exact p changes under the refit:

| Series | Contrast | Reading | p of P: R0 to R1 | p of C: R0 to R1 | p of A: R0 to R1 | Verdict R0 | Verdict R1 |
|---|---|---|---|---|---|---|---|
| GSE3249 | Rpe65-/- vs wild type at 2 months | main | 1/10 to 1/10 | 1/10 to 1/10 | 4/5 to 17/20 | ARTIFACT (explained) | ARTIFACT (explained) |
| GSE3249 | Rpe65-/- vs wild type at 2 months | identity_only | 1/10 to 1/10 | 1/10 to 1/10 | 2/5 to 3/10 | ARTIFACT (explained) | ARTIFACT (explained) |
| GSE3249 | Rpe65-/- vs wild type at 4 months | main | 1/10 to 1/10 | 1/10 to 1/10 | 9/10 to 4/5 | ARTIFACT (explained) | ARTIFACT (explained) |
| GSE94534 | rd10 vs wild type at P30 | main | 1/10 to 1/20 | 1/10 to 1/20 | 3/10 to 1/4 | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE94534 | rd10 vs wild type at P30 | identity_only | 1/10 to 1/20 | 1/10 to 1/20 | 1/10 to 1/20 | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE156533 | Rho P23H/WT vs wild-type littermates at P90 | main | 3/35 to 3/35 | 6/35 to 1/7 | 6/7 to 32/35 | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE200621 | rd10 with saline vs wild type at P28 | main | 1/10 to 1/20 | 1 to 19/20 | 1/10 to 1/20 | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE200621 | rd10 with saline vs wild type at P28 | identity_only | 1/10 to 1/20 | 4/5 to 17/20 | 1/5 to 3/10 | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE238216 | Rpe65-/- vs wild type at P64, base diet | main | 1/35 to 1/35 | 1/35 to 1/35 | 6/35 to 1/7 | ARTIFACT (explained) | ARTIFACT (explained) |

The reviewer is right that the recorded p values are not those of the full procedure. The verdicts do not move because the
rule asks only whether a p is at or below the threshold of the design, and no p crosses it.

With a fixed threshold of 1/20 in place of the registered one (post hoc): main 1 / 0 / 6,
identity-only 0 / 0 / 7 under the refit. The registered threshold for three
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
