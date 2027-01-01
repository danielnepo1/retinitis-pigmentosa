# Within-cone reading of GSE183206 (`C5-WITHIN/1`)

Grade: F2, exploratory. A later question on data that this repository and the paper already exposed.

Animals 1 and 2 are rd10, 3 and 4 are wild type, all at postnatal day 21. With four animals
the smallest possible two-sided p is 1/3. Nothing on this page is statistically significant.

**Verdict by the rule fixed in the plan: INFEASIBLE.** Ambient flag: not estimated.
Not estimated, for fewer than 20 cells: retained in animal 4 (8 cells).

## Hypothesis

At P21 in rd10, the six phototransduction transcripts are lower within cones that keep their identity markers, and not only because the mix of cone states changed.

## Rules, fixed before the matrix was opened

- Candidate: passes QC, Arr3 detected, and fewer than 2 of the 3 rod labels detected.
- Retained: candidate with Rxrg detected: two identity markers.
- Single: candidate without Rxrg detected: one identity marker.
- Score: Per cell, log1p(10000 x summed counts of the set / background). The background is the library size without the outcome and control genes.
- Animal level: The mean score of the cells of one animal in one stratum. The animal is the unit. A stratum with fewer than min_cells cells in any animal is not estimated.
- Split: Kitagawa, over the strata retained and single, with wild type as reference: total = within + composition, where within = sum over strata of the mean share times the difference of means, and composition = sum over strata of the mean of means times the difference of shares. Shares and means of a genotype are the averages of its two animals. The same split is also given for each of the 4 pairs of one rd10 and one wild-type animal.
- CONSISTENT: In the retained stratum both rd10 animals are below both wild-type animals for outcome_primary and for outcome_cone_specific, and the within part of outcome_primary is negative and larger in size than its composition part.
- NOT_CONSISTENT: In the retained stratum both rd10 animals are above both wild-type animals for outcome_primary or for outcome_cone_specific, or the within part of outcome_primary is zero or positive.
- INDETERMINATE: Anything else.
- INFEASIBLE: A stratum needed above is not estimated.
- ambient_flag: Raised when both rd10 animals are below both wild-type animals for ambient_control in the retained stratum. When raised, a fall of outcome_rod_shared cannot be assigned to the cone.
- Set `identity`: Arr3, Rxrg.
- Set `rod_labels`: Nrl, Nr2e3, Gngt1.
- Set `outcome_primary`: Gnat2, Opn1sw, Opn1mw, Guca1b, Pde6g, Pdc.
- Set `outcome_cone_specific`: Gnat2, Opn1sw, Opn1mw.
- Set `outcome_rod_shared`: Guca1b, Pde6g, Pdc.
- Set `ambient_control`: Gnat1, Cnga1, Pde6a.

## Cells per animal

| Animal | Total | QC | Candidate | Retained | Single | Candidate of QC | Retained of candidate |
|---|---|---|---|---|---|---|---|
| 1 | 10158 | 9605 | 539 | 83 | 456 | 0.0561 | 0.1540 |
| 2 | 7633 | 6990 | 276 | 32 | 244 | 0.0395 | 0.1159 |
| 3 | 10214 | 9672 | 125 | 35 | 90 | 0.0129 | 0.2800 |
| 4 | 7259 | 6873 | 47 | 8 | 39 | 0.0068 | 0.1702 |

## Animal means by set and stratum

| Set | Stratum | rd10 1 | rd10 2 | WT 3 | WT 4 | rd10 minus WT | rd10 both below | rd10 both above | Exact p |
|---|---|---|---|---|---|---|---|---|---|
| outcome_primary | retained | 5.2700 | 5.1764 | 5.7753 | not estimated | not estimated | not estimated | not estimated | not estimated |
| outcome_primary | single | 4.0716 | 4.1401 | 5.5912 | 5.1566 | -1.2680 | True | False | 1/3 |
| outcome_cone_specific | retained | 4.9294 | 4.7021 | 5.3768 | not estimated | not estimated | not estimated | not estimated | not estimated |
| outcome_cone_specific | single | 3.0878 | 3.3037 | 5.0590 | 4.5053 | -1.5864 | True | False | 1/3 |
| outcome_rod_shared | retained | 3.8948 | 3.9180 | 4.5710 | not estimated | not estimated | not estimated | not estimated | not estimated |
| outcome_rod_shared | single | 3.1239 | 3.1644 | 4.1123 | 4.0031 | -0.9135 | True | False | 1/3 |
| ambient_control | retained | 0.8769 | 0.4144 | 0.7188 | not estimated | not estimated | not estimated | not estimated | not estimated |
| ambient_control | single | 1.1873 | 0.7574 | 0.9413 | 0.9942 | 0.0046 | False | False | 1 |

## Split of the contrast

| Set | Compared | Total | Within | Composition |
|---|---|---|---|---|
| outcome_primary | genotypes | not estimated | not estimated | not estimated |
| outcome_cone_specific | genotypes | not estimated | not estimated | not estimated |
| outcome_rod_shared | genotypes | not estimated | not estimated | not estimated |
| ambient_control | genotypes | not estimated | not estimated | not estimated |

## Each gene

| Gene | Stratum | rd10 1 | rd10 2 | WT 3 | WT 4 |
|---|---|---|---|---|---|
| Cnga1 | retained | 0.1390 | 0.1393 | 0.2205 | not estimated |
| Cnga1 | single | 0.3798 | 0.2869 | 0.4566 | 0.4098 |
| Gnat1 | retained | 0.4954 | 0.2050 | 0.3807 | not estimated |
| Gnat1 | single | 0.8296 | 0.4214 | 0.5014 | 0.5176 |
| Gnat2 | retained | 3.0720 | 3.2800 | 3.8586 | not estimated |
| Gnat2 | single | 1.8559 | 2.0192 | 3.4447 | 3.0796 |
| Guca1b | retained | 0.5004 | 0.4635 | 0.7325 | not estimated |
| Guca1b | single | 0.5291 | 0.4430 | 0.9740 | 0.7153 |
| Opn1mw | retained | 3.3916 | 2.9985 | 4.4369 | not estimated |
| Opn1mw | single | 2.1338 | 2.2383 | 3.0846 | 2.8543 |
| Opn1sw | retained | 3.0111 | 2.8539 | 2.1632 | not estimated |
| Opn1sw | single | 1.6415 | 1.9663 | 3.4685 | 3.0211 |
| Pdc | retained | 3.1973 | 3.3485 | 3.9384 | not estimated |
| Pdc | single | 2.4817 | 2.5989 | 3.3475 | 3.2596 |
| Pde6a | retained | 0.4202 | 0.1599 | 0.1810 | not estimated |
| Pde6a | single | 0.4491 | 0.2249 | 0.3315 | 0.3348 |
| Pde6g | retained | 3.1153 | 2.9353 | 3.7628 | not estimated |
| Pde6g | single | 2.1708 | 2.2771 | 3.2808 | 3.2410 |

## What was already known

- The authors of the data report six phototransduction genes lower in rd10 cones (PMID 35413909; row KAR-06 of docs/cycle5/CONE_MEASURES.md). They chose those genes after testing these same cells, so the direction of the pooled contrast is not a new observation.
- D03 of this repository already reported animal-level contrasts for Gnat2, Cnga3 and Pde6c in cones selected with the opsins among the labels.
- What is new here is only the split of the contrast into a part within identity strata and a part due to the mix of strata.

## Limits

- Two mice per genotype. No test on four animals can give a two-sided p below 1/3, so no result here is statistically significant.
- The same cells produced the published claim. This reading cannot confirm it.
- A cone that lost Arr3 is not a candidate and is not seen. The simulated battery of this cycle showed that such a loss hides a deficit.
- Arr3 takes part in shutting off the cascade. If it falls together with the outcome genes, cells move to the lower stratum or out of the sample, and the part called composition then holds a change of the cells themselves.
- Detecting Rxrg depends on depth. The strata do not separate S from M cones, because the opsins are outcomes.
- No removal of doublets or of ambient RNA beyond the rules above. One fixed set of thresholds and no sensitivity grid.

## How to check

`python3 -m retina_cycle5.within_cone <path to GSE183206_aggr_filtered_counts_matrix.h5>` rewrites
the result and this page. The path must be outside the repository, with the GEO series matrix
beside it. Matrix sha256 `daa8700921db912300a378596ad7e452913243ea55e62c693debdeae3d927e51`. Plan sha256 `674ee2769f9e0d6edd17cb0f4ce676b550649ce4d97393b631521298d58fd227`.
