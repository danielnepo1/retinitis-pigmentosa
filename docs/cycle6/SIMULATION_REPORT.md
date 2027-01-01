# C6-MODELS/1: synthetic experiments (F1)

State: VERIFIED. Grade: F1, arbitrary units. Plan: `manifests/cycle6/plans/C6-MODELS-1.json`, written before the first run.
Full table: `manifests/cycle6/products/O04/bias_benchmark.csv` (128 rows). Readings used: 83200 for the benchmark and
5200 for a diagnostic added afterwards, of a budget of 90000.
Seeds: 20270101, 20270102 (new; both reported, none selected).

A simulation tests a design or a rule. It says nothing new about biology. No causal share is given to any hypothesis. The generator (`retina_cycle6/sim_generator.py`) keeps the truth. The evaluator
(`retina_cycle6/sim_evaluator.py`) receives a table and nothing else. The verdict rule is the registered rule of C5-ARTIFACT/1, unchanged.

## What the rules are

| Rule | Meaning |
|---|---|
| A_recorded | historical main reading: markers i1, i2, x1, x2; permutation as recorded in Cycle 5 (R0) |
| B_recorded | historical identity-only reading: markers i1, i2; permutation as recorded (R0) |
| B_refit | extension: identity-only, statistic computed again for every assignment (R1) |
| B_abstain | extension: B_refit, and INDETERMINATE when the two identity genes disagree (opposite signs of log2 ratio, or a gap above log2 1.5), the criterion of C6-SIGNALS/1 |

A wrong call is `SURVIVES` when the outcome level per cone did not fall, or `ARTIFACT` when it did. `INDETERMINATE` is an abstention.

## Design 3 against 3: SURVIVES / ARTIFACT / INDETERMINATE out of 2000

| Scenario | Outcome per cone lower? | A_recorded | B_recorded | B_refit | B_abstain |
|---|---|---|---|---|---|
| null | False | 17 / 46 / 1937 | 10 / 45 / 1945 | 8 / 34 / 1958 | 5 / 31 / 1964 |
| deficit_outcome_only | True | 1996 / 0 / 4 | 1964 / 0 / 36 | 1953 / 0 / 47 | 1091 / 0 / 909 |
| deficit_whole_cascade | True | 1406 / 167 / 427 | 1969 / 0 / 31 | 1956 / 1 / 43 | 1060 / 1 / 939 |
| global_proportional | True | 0 / 1897 / 103 | 6 / 1901 / 93 | 7 / 1911 / 82 | 4 / 1778 / 218 |
| pure_composition | False | 0 / 1887 / 113 | 3 / 1900 / 97 | 3 / 1907 / 90 | 2 / 1764 / 234 |
| marker_loss_state | False | 0 / 74 / 1926 | 0 / 85 / 1915 | 0 / 58 / 1942 | 0 / 3 / 1997 |
| marker_loss_with_composition | False | 0 / 1990 / 10 | 0 / 1995 / 5 | 0 / 1993 / 7 | 0 / 224 / 1776 |
| regional_mix | False | 93 / 93 / 1814 | 59 / 106 / 1835 | 6 / 14 / 1980 | 1 / 10 / 1989 |
| rod_contamination | False | 1127 / 85 / 788 | 949 / 168 / 883 | 860 / 163 / 977 | 461 / 153 / 1386 |
| doublet_dilution | False | 3 / 0 / 1997 | 1 / 1 / 1998 | 1 / 1 / 1998 | 0 / 1 / 1999 |
| depth_difference | False | 0 / 1895 / 105 | 10 / 1890 / 100 | 10 / 1901 / 89 | 8 / 1754 / 238 |
| low_coverage_deficit | True | 264 / 55 / 1681 | 141 / 59 / 1800 | 50 / 9 / 1941 | 9 / 6 / 1985 |
| low_coverage_null | False | 11 / 8 / 1981 | 8 / 8 / 1984 | 3 / 0 / 1997 | 1 / 0 / 1999 |
| litter_confounded_null | False | 125 / 56 / 1819 | 98 / 82 / 1820 | 78 / 49 / 1873 | 28 / 19 / 1953 |
| adverse_masked_deficit | True | 1376 / 182 / 442 | 6 / 1893 / 101 | 6 / 1904 / 90 | 6 / 1770 / 224 |
| adverse_false_signal | False | 1363 / 188 / 449 | 1965 / 3 / 32 | 1960 / 4 / 36 | 1085 / 4 / 911 |

## Wrong calls, with Wilson 95% intervals (3 against 3)

| Scenario | A_recorded | B_recorded | B_refit | B_abstain |
|---|---|---|---|---|
| null | 17/2000 (0.005 to 0.014) | 10/2000 (0.003 to 0.009) | 8/2000 (0.002 to 0.008) | 5/2000 (0.001 to 0.006) |
| deficit_outcome_only | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) |
| deficit_whole_cascade | 167/2000 (0.072 to 0.096) | 0/2000 (0.000 to 0.002) | 1/2000 (0.000 to 0.003) | 1/2000 (0.000 to 0.003) |
| global_proportional | 1897/2000 (0.938 to 0.957) | 1901/2000 (0.940 to 0.959) | 1911/2000 (0.946 to 0.964) | 1778/2000 (0.874 to 0.902) |
| pure_composition | 0/2000 (0.000 to 0.002) | 3/2000 (0.001 to 0.004) | 3/2000 (0.001 to 0.004) | 2/2000 (0.000 to 0.004) |
| marker_loss_state | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) |
| marker_loss_with_composition | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) | 0/2000 (0.000 to 0.002) |
| regional_mix | 93/2000 (0.038 to 0.057) | 59/2000 (0.023 to 0.038) | 6/2000 (0.001 to 0.007) | 1/2000 (0.000 to 0.003) |
| rod_contamination | 1127/2000 (0.542 to 0.585) | 949/2000 (0.453 to 0.496) | 860/2000 (0.408 to 0.452) | 461/2000 (0.213 to 0.249) |
| doublet_dilution | 3/2000 (0.001 to 0.004) | 1/2000 (0.000 to 0.003) | 1/2000 (0.000 to 0.003) | 0/2000 (0.000 to 0.002) |
| depth_difference | 0/2000 (0.000 to 0.002) | 10/2000 (0.003 to 0.009) | 10/2000 (0.003 to 0.009) | 8/2000 (0.002 to 0.008) |
| low_coverage_deficit | 55/2000 (0.021 to 0.036) | 59/2000 (0.023 to 0.038) | 9/2000 (0.002 to 0.009) | 6/2000 (0.001 to 0.007) |
| low_coverage_null | 11/2000 (0.003 to 0.010) | 8/2000 (0.002 to 0.008) | 3/2000 (0.001 to 0.004) | 1/2000 (0.000 to 0.003) |
| litter_confounded_null | 125/2000 (0.053 to 0.074) | 98/2000 (0.040 to 0.059) | 78/2000 (0.031 to 0.048) | 28/2000 (0.010 to 0.020) |
| adverse_masked_deficit | 182/2000 (0.079 to 0.104) | 1893/2000 (0.936 to 0.956) | 1904/2000 (0.942 to 0.961) | 1770/2000 (0.870 to 0.898) |
| adverse_false_signal | 1363/2000 (0.661 to 0.702) | 1965/2000 (0.976 to 0.987) | 1960/2000 (0.973 to 0.985) | 1085/2000 (0.521 to 0.564) |

## Worst scenario of each rule

| Design | Rule | Worst scenario | Wrong calls | Interval |
|---|---|---|---|---|
| 3v3 | A_recorded | global_proportional | 1897/2000 | 0.938 to 0.957 |
| 3v3 | B_abstain | global_proportional | 1778/2000 | 0.874 to 0.902 |
| 3v3 | B_recorded | adverse_false_signal | 1965/2000 | 0.976 to 0.987 |
| 3v3 | B_refit | adverse_false_signal | 1960/2000 | 0.973 to 0.985 |
| 5v5 | A_recorded | global_proportional | 592/600 | 0.974 to 0.993 |
| 5v5 | B_abstain | global_proportional | 574/600 | 0.937 to 0.970 |
| 5v5 | B_recorded | adverse_false_signal | 599/600 | 0.991 to 1.000 |
| 5v5 | B_refit | adverse_false_signal | 599/600 | 0.991 to 1.000 |

No average over scenarios is reported: a rule that is right in most scenarios can be wrong in nearly every replicate of one.

## The twin scenarios

global_proportional and pure_composition give the same tables by construction, with opposite truths. Share of `ARTIFACT`:

| Design and rule | global_proportional (truth: lower) | pure_composition (truth: not lower) |
|---|---|---|
| 3v3 A_recorded | 1897/2000 | 1887/2000 |
| 3v3 B_abstain | 1778/2000 | 1764/2000 |
| 3v3 B_recorded | 1901/2000 | 1900/2000 |
| 3v3 B_refit | 1911/2000 | 1907/2000 |
| 5v5 A_recorded | 592/600 | 587/600 |
| 5v5 B_abstain | 574/600 | 580/600 |
| 5v5 B_recorded | 590/600 | 587/600 |
| 5v5 B_refit | 590/600 | 587/600 |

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

Post hoc: added after the benchmark was read.

| Design | Scenario | Identity genes changed | Tables flagged | Wilson 95% |
|---|---|---|---|---|
| 3v3 | null | False | 832/2000 | 0.395 to 0.438 |
| 3v3 | deficit_outcome_only | False | 872/2000 | 0.414 to 0.458 |
| 5v5 | null | False | 256/600 | 0.388 to 0.467 |
| 5v5 | deficit_outcome_only | False | 268/600 | 0.407 to 0.487 |

In these two scenarios the identity genes do not change, yet the flag is raised in a large share of the tables: two ratios that are both near one often fall on opposite sides of it. The criterion therefore counts noise as disagreement. The count of discordant contexts in C6-SIGNALS/1 uses the same criterion and cannot be read as that many real disagreements between the two genes.

## The decomposition of D02

`manifests/cycle6/results/C6-D02-1.json`. Y = C + U + M + B + e. Wild type. The interaction between weights and stratum means is assigned to U, as in the protocol of Cycle 3. C is the contrast of log2 rod to cone number ratios. It is not the marker index of Cycle 5.

| Channels read | Rank of 4 | Identified | Not identified | Templates that give the same readings |
|---|---|---|---|---|
| Y | 1 | none | C, U, M, B, R | A_rod_loss = B_regulation = C_capture = D_mixture = E_combination; F_cancellation = G_nothing |
| Y + K | 2 | C | U, M, B, R | B_regulation = C_capture = D_mixture |
| Y + K + X | 2 | C | U, M, B, R | B_regulation = C_capture = D_mixture |
| Y + K + X + Z | 3 | C, B, R | U, M | B_regulation = D_mixture |
| Y + K + X + Z + W | 4 | C, U, M, B, R | none | none |
| Y + K_shared | 2 | R | C, U, M, B | A_rod_loss = C_capture; B_regulation = D_mixture |
| Y + K_shared + X | 3 | C, B, R | U, M | B_regulation = D_mixture |
| Y + K_shared + Z | 3 | C, B, R | U, M | B_regulation = D_mixture |
| Y + K + Z | 3 | C, B, R | U, M | B_regulation = D_mixture |

Templates with the same Y: Y = -1: A_rod_loss, B_regulation, C_capture, D_mixture, E_combination; Y = 0: F_cancellation, G_nothing. `F_cancellation` is a loss of rods
and a rise within strata of the same size: the bulk contrast is zero, as when nothing changed.
`K_shared` is a count that carries the same bias as the RNA: with Y it no longer identifies C.
Imperfect counts (R = U + M = Y - K - Z, each channel within its error radius, so R within three radii), template E_combination, true R = -3/8:

| Error radius of each channel | Interval of R | Reading |
|---|---|---|
| 0 | -3/8 to -3/8 | R is below zero |
| 1/8 | -3/4 to 0 | abstain |
| 1/4 | -9/8 to 3/8 | abstain |
| 1/2 | -15/8 to 9/8 | abstain |

When a stratum is missing in one group, the reweighting that defines M has no value for it. Channel W is then unavailable and only R = U + M is read: see the designs without W.

## The didactic mixture (O04)

`manifests/cycle6/products/O04/mixture_demo.json`. arbitrary units; two synthetic samples, not one cell that becomes another and not a natural history.

- sample 1: (80 x 100 + 20 x 20) / 100 = 84
- sample 2: (20 x 100 + 80 x 20) / 100 = 36
- difference: 36 - 84 = -48
- relative fall: 48 / 84 = 4/7 = 57.14 per cent, with the level of each subtype unchanged
- fixed composition: (80 x 40 + 20 x 20) / 100 = 36, the same mean with the level of A changed

| What is observed | What it separates | Why |
|---|---|---|
| the mean only | nothing | all four explanations give 36; any shares and levels with the same weighted sum fit |
| the mean and the shares of the captured cells | levels only (shares 80/20) from the other three (shares 20/80) | with the shares known, one equation still holds two unknown levels: 0.2 a + 0.8 b = 36 is met by (100, 20) and by (20, 40); and captured shares do not tell a change of the tissue from a change of capture |
| the mean and the profile of each subtype | composition only, levels only, and composition and levels | the levels are read directly; capture only still gives the same table as composition only, and is told apart only by counts that do not depend on capture |

With subtype profiles, a change of the tissue and a change of capture remain the same table.
