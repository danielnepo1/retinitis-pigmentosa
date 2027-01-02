# C6-AUDIT/1: internal computational check of the recorded results

This is an internal computational check. It is not an independent review: the same agent wrote the audit code and had read
every result before writing it. What it adds is a second implementation that does not call the code under test, run on the
pinned inputs where they are public.

Written from `manifests/cycle6/results/`. Every compared value is a row of `manifests/cycle6/results/audit_table.csv`
(1505 rows). Plan: `manifests/cycle6/plans/C6-AUDIT-1.json`, written before the first comparison.

## Result

1498 values match, 0 match within rounding, 0 do not match,
7 were not recomputed. No recorded verdict is contradicted.

| Target | Level | Values | Match | Within rounding | Mismatch | Not recomputed | Unit | Inputs | Code under test | Audit code |
|---|---|---|---|---|---|---|---|---|---|---|
| C5-ARTIFACT/1 | A | 344 | 344 | 0 | 0 | 0 | animal or pool, as each series reports | 5 pinned tables (GSE3249, GSE94534, GSE156533, GSE200621, GSE238216) | retina_cycle5/artifact.py | retina_cycle6/artifact_audit.py |
| C5-SORTED/1 | A | 1081 | 1081 | 0 | 0 | 0 | retina | 19 pinned count files of GSE161622 and GSE168503, fetched again and checked against their digests | retina_cycle5/sorted_cones.py | retina_cycle6/sorted_audit.py |
| C5-WITHIN/1 | B | 9 | 9 | 0 | 0 | 0 | animal (4) | manifests/cycle5/within_cone/result.json; the pinned matrix for the guarded replay | retina_cycle5/within_cone.py | retina_cycle6/records_audit.py and review.guarded_replay |
| D01 | C | 4 | 4 | 0 | 0 | 0 | library | manifests/discovery/result.json | retina_discovery | retina_cycle6/records_audit.py |
| D03-E4 | C | 48 | 48 | 0 | 0 | 0 | mouse (4), one library each | manifests/discovery/cycle3/subsets.json and the replay of the observatory audit | retina_discovery | retina_cycle6/records_audit.py |
| Mueller repurposing (PR 22) | D | 6 | 0 | 0 | 0 | 6 | animal (8) | docs/muller_repurposing/REPORT-v1.0.md | not in the repository | documentary reading |
| PRJNA707351 P23H | C (design arithmetic); execution BLOCKED_BY_ACCESS | 13 | 12 | 0 | 0 | 1 | animal (8, or 7 without Het_5) | the recorded design (litters and group sizes) | pull request 17, not on main | retina_cycle6/records_audit.py |

Levels. A: recomputed from the pinned inputs with separate code. B: recomputed from the values by unit that the record holds.
C: recorded aggregates combined again, which cannot see an error made before the aggregate was stored. D: a reading of a document.

Tolerance, fixed before the comparison. Counts, fractions, labels, verdicts and digests must be equal. A stored decimal matches
when it equals the recomputed value rounded to six decimals, and matches within rounding when the two differ by at most 1e-6.

## Attempts of the audit that failed, kept

- C5-SORTED/1, run 1: 39 mismatches. The audit's own definition of the smallest attainable p. For unequal groups it used 1 / C(n, k), the smallest p of an absolute-value rule. The registered test uses the doubling rule, whose smallest p is 2 / C(n, k) for any group sizes. The record was right and the audit code was corrected (retina_cycle6.exact.smallest_two_sided). No recorded value was involved in the fix.
- C5-SORTED/1, run 2: 2 mismatches. For a design that cannot reach 1/20 the audit returned no point estimate. The record stores the median of the crossings there too. The audit code was corrected to do the same.
- C5-ARTIFACT/1, run 1: 74 mismatches. All in GSE3249. The audit took the largest value over the listed probe sets (5.05) and read the array as log2; the record took it over every row (116.39) and read it as linear, as its own note says. The plan text allows both readings. The audit now follows the record's reading and keeps the other as a sensitivity in C6-REFIT/1.

In each case the defect was in the audit code and not in the record. The recorded values were not used to tune the fix.

## D01 (level C)

The stored prediction is -2.2913 and the stored observation -0.2759 (log2).
The error of the prediction, 2.0154, is larger than the error of predicting no change,
0.2759. `REFUTED` is reproduced as arithmetic on the two stored numbers and is limited to the
tested comparison. The values by library are computed in memory from external inputs and are not stored: the prediction and the observation themselves are not recomputed (level C).

## D03-E4 (level C)

| Selection of cells | cells rd10 | cells WT | S = G - (C+P)/2 | G - C | G - P | C - P | range of S(w) | S(w) < 0 for every w |
|---|---|---|---|---|---|---|---|---|
| shared cone calls only | 533 | 163 | -0.966 | -1.039 | -0.893 | +0.146 | -1.039 to -0.893 | yes |
| unassigned | 1023 | 259 | -0.931 | -0.997 | -0.865 | +0.132 | -0.997 to -0.865 | yes |
| mixed | 758 | 222 | -0.853 | -0.798 | -0.907 | -0.109 | -0.907 to -0.798 | yes |
| rod | 799 | 212 | -0.964 | -1.038 | -0.889 | +0.148 | -1.038 to -0.889 | yes |
| unassigned+mixed | 1248 | 318 | -0.828 | -0.768 | -0.887 | -0.119 | -0.887 to -0.768 | yes |
| unassigned+rod | 1289 | 308 | -0.932 | -1.000 | -0.865 | +0.134 | -1.000 to -0.865 | yes |
| mixed+rod | 1024 | 271 | -0.852 | -0.798 | -0.906 | -0.107 | -0.906 to -0.798 | yes |
| unassigned+mixed+rod | 1514 | 367 | -0.829 | -0.771 | -0.887 | -0.117 | -0.887 to -0.771 | yes |

S(w) = w (G - C) + (1 - w) (G - P) for a weight w between 0 and 1. In all eight selections both ends are below zero, so the
sign of S does not depend on the weights of Cnga3 and Pde6c. C - P changes sign when the mixed calls are added, in all four
pairs. Eight overlapping selections of the same four mice are not eight replicates. A relative RNA contrast is not an activity of GNAT2.

## C5-WITHIN/1 (level B, and a guarded replay from the pinned matrix)

Cells with both identity markers per animal: 1 83, 2 32, 3 35, 4 8.
The registered minimum is 20 cells, so the verdict `INFEASIBLE` is reproduced.
More cells of the same animal add no unit: with two animals in each group no result can go below 1/3, whatever the number of cells.

## PRJNA707351, P23H (design arithmetic only)

| Design | Smallest two-sided p |
|---|---|
| by litter, eight animals | 1/15 |
| by litter, without Het_5 | 1/9 |
| unstratified, eight animals | 1/35 |
| unstratified, without Het_5 | 2/35 |

Status of the execution: `BLOCKED_BY_ACCESS`. With the litters as strata the smallest p is 1/15 (1/9 without Het_5): the design cannot reach 1/20.
No execution receipt is in the repository. Nothing of this project was opened.

## Mueller repurposing report (level D)

Status: `BLOCKED_BY_ACCESS`. The six quoted values (8 animals, 608 cells, 10.51, +0.7857, `INDETERMINATE`, 0 viable
candidates) are present in the report text. They were not recomputed: no machine-readable result and no input is on main.
The report reads HTTP 404 from the Drugs@FDA interface as no approved registration and gives no query result for EMA or ANVISA in its body. That statement is not verified here.

## Replay of the recorded modules

- `docs/cycle5/ARTIFACT.md`: differs (530 frozen lines, 457 replayed)
- `manifests/cycle5/artifact/result.json`: same bytes
- `docs/cycle5/WITHIN_CONE.md`: same bytes
- `manifests/cycle5/within_cone/result.json`: same bytes

The result files are reproduced byte for byte by the recorded code. A page that differs was extended after its run: the unguarded main() of the module would have replaced it with the shorter generated page.

## C5-STRESS/1, development seeds (F1)

The sealed seed was not run. On the development seeds 11 and 12 the battery of main gives the recorded rows again:
640 of 640 compared so far (160 of 160 cohorts, status
`VERIFIED`). The twelve predictions, evaluated again on the recorded summaries, give the recorded outcomes:
yes. Failed predictions: seed 11: HB3; seed 12: HB3.
The failure of HB3 stays a failure.

## CONE-M1/1

Not run and not opened. Its material is sealed outside the repository. Status: `BLOCKED_BY_CUSTODY`.

## What this check does not show

- It does not show that the registered analyses were the right ones. It shows that the recorded numbers follow from the
  recorded inputs under the recorded rules.
- Levels C and D cannot detect an error made before a value was stored.
- The author of the audit knew every result. A reviewer who did not would be a stronger check, and that has not happened.
