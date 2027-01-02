# Cycle 6: negative results, blocked items and errors

A negative or infeasible result is a result. Nothing here was regenerated to make a check pass, and the registers of earlier cycles were not edited.

## Negative and null results

| Analysis | Result | Where |
|---|---|---|
| D01 | REFUTED in an earlier cycle; unchanged | manifests of the earlier cycle (read-only) |
| C5-ARTIFACT/1 readings | no contrast SURVIVES in reading A, B or C (0, 0, 0) | `manifests/cycle6/results/panel_sensitivity.csv` |
| C6-PANEL/1 | no step below 1/20 after correction; smallest corrected p 1/5 | `manifests/cycle6/results/C6-PANEL-1.json` |
| C6-SIGNALS/1 (O01) | no validated signature; functional level BLOCKED_NO_PAIRED_FUNCTION | `manifests/cycle6/results/C6-SIGNALS-1.json` |
| C6-SIGNALS/1 (O02) | Pde6c direction mixed: higher 4, lower 6 of 10; compensation not supported | `manifests/cycle6/products/O02/compensation_evidence.csv` |
| C6-INFLUENCE/1 | the sorted-cone panel is fragile to the choice of genes (41 of 63 subsets below zero) | `manifests/cycle6/results/C6-INFLUENCE-1.json` |
| C5-WITHIN/1 | INFEASIBLE by low coverage; reproduced as infeasible, no decomposition forced | `AUDIT.md` |
| C6-MODELS/1 (O06) | NOT_RUN: the criterion of the plan is not met | `manifests/cycle6/products/O06/stability_report.json` |
| C6-MODELS/1 (O07) | every pair of explanations is INDISTINGUISHABLE_IN_OBSERVED_DATA in the open data | `manifests/cycle6/products/O07/identifiability.csv` |
| C6-STRATEGY/1 (O08) | 84 correlations, 0 edges; network UNAVAILABLE | `manifests/cycle6/products/O08/coexpression_edges.csv` |
| Cycle 5 screen | 0 eligible of 141 rows; recall on known cohorts 7/16, so zero eligible is not absence | `COHORT_ELIGIBILITY.md` |
| C6-ATLAS/2 (O03) | 37 of 37 pairs of events have an indeterminate order; none ordered inside one unit | `manifests/cycle6/products/O03/temporal_edges.csv` |
| C6-ATLAS/1 (O05) | 5 models, every window WINDOW_NOT_ESTIMABLE | `manifests/cycle6/products/O05/recovery_windows.csv` |
| C6-NOVELTY/1 (O10) | no label of originality; two items UNKNOWN after a limited search | `NOVELTY.md` |

## Blocked or not run

| Item | State | Why |
|---|---|---|
| P23H execution, Mueller report | BLOCKED_BY_ACCESS | the inputs are not public |
| CONE-M1/1, sealed seed | BLOCKED_BY_CUSTODY | reserved; not opened |
| G4 | BLOCKED | the deposit of the rd10 single-cell series holds one aggregated matrix; per-library files are absent |
| D02, G6 | BLOCKED | contracts unchanged; required paired measures absent from every open dataset of the repository |
| Human atlas expression tables | NOT_READ | hosts outside the network policy |
| Independent audit | PENDING | no reviewer other than the author |

## Errors and deviations on record

- `retina_origins verify` fails on main in this environment (`ValueError: Diverging Replay`); it predates this branch, was not investigated and was not masked.
- CPython 3.12.3 was used; the reference environment names 3.12.14.
- A plain replay of the Cycle 5 artifact code reproduces the result file byte for byte and regenerates its page with 457 lines against 530 frozen; the frozen page was left as it is.
- The pair table of O07 was changed after a first result; both attempts are kept in the result file and the change is marked post hoc.
- A relation of the atlas first came out UNKNOWN for two readings of the same four libraries; the rule was corrected before anything was committed.
