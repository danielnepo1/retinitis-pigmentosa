# C6-PANEL/1: two sources of the change between the main and the identity-only reading

Grade F2, exploratory and post hoc: an extension on tables that were already read, not an independent pre-registration.
None: the verdicts of c5-artifact/1 stay as recorded. Plan: `manifests/cycle6/plans/C6-PANEL-1.json`, written before reading B was computed.
Result: `manifests/cycle6/results/C6-PANEL-1.json`; one row per contrast in `manifests/cycle6/results/panel_sensitivity.csv`.

## The three readings

| Reading | Reference genes | Outcome genes |
|---|---|---|
| A (main reading of C5-ARTIFACT/1) | Arr3, Rxrg, Gnat2, Pde6h | Opn1sw, Opn1mw, Pde6c, Cnga3, Cngb3, Gngt2, Slc24a2 |
| B (new) | Arr3, Rxrg | unchanged |
| C (identity-only reading of C5-ARTIFACT/1) | Arr3, Rxrg | the same plus Gnat2 and Pde6h |

Path: reference first (A to B), outcome panel second (B to C); the other path is not a valid reading and is not computed. The decomposition depends on that path. It is arithmetic and does not measure causal mediation.

B could be computed exactly: the tables hold a value for every sample, and each file was checked against its pinned digest.
Contrasts computed: 7 of 7. Blocked: 0. Held series not read: GSE281959.

## Result

Adjusted contrast = change of the outcome index minus change of the reference index (log2, cases minus controls).

| Series | Contrast | n | A | B | C | Reference step (B - A) | Panel step (C - B) | Whole change (C - A) | Token |
|---|---|---|---|---|---|---|---|---|---|
| GSE3249 | Rpe65-/- vs wild type at 2 months | 3 v 3 | +0.021 | -0.232 | -0.315 | -0.254 | -0.082 | -0.336 | REFERENCE_DOMINANT |
| GSE3249 | Rpe65-/- vs wild type at 4 months | 3 v 3 | +0.072 | -0.317 | -0.448 | -0.389 | -0.130 | -0.519 | REFERENCE_DOMINANT |
| GSE3249 | Rpe65-/- vs wild type at 6 months | 3 v 3 | +0.173 | -0.277 | -0.443 | -0.450 | -0.166 | -0.616 | REFERENCE_DOMINANT |
| GSE94534 | rd10 vs wild type at P30 | 3 v 3 | -0.248 | -0.566 | -0.600 | -0.317 | -0.034 | -0.351 | REFERENCE_DOMINANT |
| GSE156533 | Rho P23H/WT vs wild-type littermates at P90 | 4 v 3 | -0.021 | -0.160 | -0.186 | -0.139 | -0.027 | -0.166 | REFERENCE_DOMINANT |
| GSE200621 | rd10 with saline vs wild type at P28 | 3 v 3 | +0.249 | +0.242 | +0.188 | -0.007 | -0.054 | -0.061 | PANEL_DOMINANT |
| GSE238216 | Rpe65-/- vs wild type at P64, base diet | 4 v 4 | -0.160 | -0.819 | -1.001 | -0.659 | -0.182 | -0.841 | REFERENCE_DOMINANT |

In every contrast the two steps add up to the whole change (largest deviation 0.0e+00). Both steps are
negative in all seven contrasts. The reference step is the larger one in 6 of 7: most of the
difference between the two recorded readings comes from dropping Gnat2 and Pde6h from the reference, not from adding them to
the outcome.

## Readings by the registered rule

Counts are ARTIFACT / SURVIVES / INDETERMINATE over the seven contrasts.

| Reading | Recorded procedure | Statistic computed again for every assignment |
|---|---|---|
| A | 4 / 0 / 3 | 4 / 0 / 3 |
| B | 2 / 0 / 5 | 3 / 0 / 4 |
| C | 1 / 0 / 6 | 1 / 0 / 6 |

| Series | Contrast | A | B | C |
|---|---|---|---|---|
| GSE3249 | Rpe65-/- vs wild type at 2 months | ARTIFACT (explained) | ARTIFACT (explained) | ARTIFACT (explained) |
| GSE3249 | Rpe65-/- vs wild type at 4 months | ARTIFACT (explained) | ARTIFACT (explained) | INDETERMINATE (partial) |
| GSE3249 | Rpe65-/- vs wild type at 6 months | ARTIFACT (explained) | ARTIFACT (explained) | INDETERMINATE (partial) |
| GSE94534 | rd10 vs wild type at P30 | INDETERMINATE (not_down) | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE156533 | Rho P23H/WT vs wild-type littermates at P90 | INDETERMINATE (not_down) | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE200621 | rd10 with saline vs wild type at P28 | INDETERMINATE (not_down) | INDETERMINATE (not_down) | INDETERMINATE (not_down) |
| GSE238216 | Rpe65-/- vs wild type at P64, base diet | ARTIFACT (explained) | INDETERMINATE (partial) | INDETERMINATE (partial) |

For reading B the two procedures disagree in: GSE3249, Rpe65-/- vs wild type at 4 months (B: INDETERMINATE to ARTIFACT). This concerns a reading of this exploratory plan, not a recorded verdict: for A and C the two procedures agree in all seven contrasts.

## Per sample, and what the design can show

| Series | Contrast | Signs of the reference step (controls / cases) | Signs of the panel step | p reference (raw, Holm) | p panel (raw, Holm) | Interval of the reference step at 1/20 | Interval of the panel step at 1/20 |
|---|---|---|---|---|---|---|---|
| GSE3249 | Rpe65-/- vs wild type at 2 months | --+ / --- | -++ / --- | 1/10, 3/5 | 1/20, 11/20 | not attainable | not attainable |
| GSE3249 | Rpe65-/- vs wild type at 4 months | --+ / --- | +-+ / --- | 1/10, 3/5 | 1/20, 11/20 | not attainable | not attainable |
| GSE3249 | Rpe65-/- vs wild type at 6 months | -+- / --- | ++- / --- | 1/10, 3/5 | 1/20, 11/20 | not attainable | not attainable |
| GSE94534 | rd10 vs wild type at P30 | +-+ / --- | +-- / -+- | 1/20, 11/20 | 9/20, 1 | not attainable | not attainable |
| GSE156533 | Rho P23H/WT vs wild-type littermates at P90 | --+ / ---- | +-+ / +--- | 1/35, 13/35 | 12/35, 1 | not attainable | not attainable |
| GSE200621 | rd10 with saline vs wild type at P28 | -++ / -+- | --+ / --- | 1, 1 | 1/20, 11/20 | not attainable | not attainable |
| GSE238216 | Rpe65-/- vs wild type at P64, base diet | +++- / ---- | ++-- / ---- | 1/35, 13/35 | 1/70, 1/5 | -62366492119564201/72057594037927936 to -3935157902503137/9007199254740992 | -35327263044304139/144115188075855872 to -2450357516334171/18014398509481984 |

Family: 14 tests (two steps in seven contrasts), Holm within the family. Smallest adjusted p: 1/5.
Any step below 1/20 after adjustment: no. Sizes and signs are the result. With three against three no adjusted p of this family can be below 1/20: no step is called significant and none is called absent. An arithmetic decomposition along one path is not a causal one.

Values for each sample, the control means used as denominators and the genes used in each set are in the result file.

## Genes that were not available

- GSE3249, Rpe65-/- vs wild type at 2 months: Cnga3 is missing
- GSE3249, Rpe65-/- vs wild type at 4 months: Cnga3 is missing
- GSE3249, Rpe65-/- vs wild type at 6 months: Cnga3 is missing

A gene that is absent is left out of its set in all three readings alike, so it does not enter either step. It does change
the effective outcome panel of that series against the others.

## Scale of the array (sensitivity)

GSE3249 read as log2 instead of linear:

| Contrast | Reference step | Panel step | Token |
|---|---|---|---|
| Rpe65-/- vs wild type at 2 months | -0.194 | -0.051 | REFERENCE_DOMINANT |
| Rpe65-/- vs wild type at 4 months | -0.250 | -0.058 | REFERENCE_DOMINANT |
| Rpe65-/- vs wild type at 6 months | -0.239 | -0.065 | REFERENCE_DOMINANT |

## What this does and does not show

It shows where the arithmetic difference between two recorded readings comes from. It does not show that either set of
reference genes is the right one. Arr3 and Rxrg themselves change by different amounts in most of these contrasts
(`SIGNALS.md`), so the two-gene reference is not a neutral yardstick either. In whole retina a fall of an index can be a loss
of cones. Nothing here concerns function.
