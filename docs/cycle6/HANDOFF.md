# Handoff checkpoint of Cycle 6

Written so that the work can continue if a session ends. Updated at every block.

## Revisions

- Base: main `e32ead1dfcc3a9ce2dbb59551c2a397111240dea` (merge of pull request 24; head of that pull request `d594c053`).
- Branch of Cycle 6: `claude/cycle6-audit-1798785207`, one draft pull request.
- Not touched: pull requests 16, 17, 21 and 25.

## Decisions that are fixed

- Frozen plans, results and modules of earlier cycles are not edited. `manifests/cycle5/cycle5.sha256` and the four other
  inventories of Cycle 5 pin them. Corrections live in `retina_cycle6` under their own identifiers.
- `docs/cycle5/README.md` was edited in place, at the owner's request, on the two gate lines RC5-7 and RC5-8 only.
- Inputs are fetched only through `retina_cycle6.custody`, into a folder outside the repository, and only when pinned.
- Every analysis of this cycle on exposed data is F2 exploratory. No novelty is claimed without a recorded search.
- The audit is an internal computational check. An independent review is pending.

## Done (block 1, front 6A)

| Item | Evidence |
|---|---|
| Baseline on main | `BASELINE.md` |
| Exposure register and reserve guard | `manifests/cycle6/exposure_register.json`, `tests/cycle6/test_custody.py` |
| Audit of C5-SORTED/1, C5-ARTIFACT/1, D01, D03-E4, C5-WITHIN/1, P23H design, Mueller report | `AUDIT.md`, `manifests/cycle6/results/audit_table.csv` |
| Influence analysis of the sorted-cone result | `SORTED_CONES_REVIEW.md` |
| Eleven review comments of pull request 24 | `REVIEW_PR24.md`, `manifests/cycle6/review_pr24.json` |

## Done (block 2, front 6B)

| Item | Evidence |
|---|---|
| C6-PANEL/1 | `PANEL_SENSITIVITY.md`, `manifests/cycle6/results/C6-PANEL-1.json`, `panel_sensitivity.csv` |
| O01 signature candidates and validity sheet | `SIGNALS.md`, `manifests/cycle6/products/O01/` |
| O02 compensation evidence and rival explanations | `SIGNALS.md`, `manifests/cycle6/products/O02/` |
| C6-REFIT/1 part B, all 160 development cohorts | `manifests/cycle6/results/C6-REFIT-1B.json` |

## Done (block 3, O10 search)

| Item | Where |
|---|---|
| Plan and post hoc addendum | `manifests/cycle6/plans/C6-NOVELTY-1.json`, `C6-NOVELTY-1a.json` |
| Search log, confirmed records, reading notes, matrix | `manifests/cycle6/products/O10/` |
| Five article sheets, grouping and choice (B selected) | `manifests/cycle6/products/O10/article_sheets.json`, `NOVELTY.md` |
| Validator and tests (T26) | `retina_cycle6/novelty.py`, `tests/cycle6/test_novelty.py` |

Not done in block 3: the internal draft manuscript (it belongs to block 6 and must cite `NOVELTY.md`).
To repeat the search offline from the cache: `RETINA_C6_WORK=<folder with C6-NOVELTY> python -c "from retina_cycle6 import novelty; novelty.search('<date>', offline=True)"`.

## Done (block 4A, front 6D)

| Item | Where |
|---|---|
| Plan | `manifests/cycle6/plans/C6-MODELS-1.json` |
| Generator and evaluator, apart | `retina_cycle6/sim_generator.py`, `retina_cycle6/sim_evaluator.py` |
| O04 benchmark and didactic mixture | `manifests/cycle6/products/O04/`, `SIMULATION_REPORT.md` |
| D02 rank table | `manifests/cycle6/results/C6-D02-1.json` |
| O06 evidence matrix and stability report | `manifests/cycle6/products/O06/` |
| O07 pairs, frame of survival and function | `manifests/cycle6/products/O07/`, `CAUSAL_MODELS.md` |
| Map of hypotheses | `manifests/cycle6/models/hypotheses.json` |

To repeat: `python -c "from retina_cycle6 import models; models.run()"` (about three minutes), then `python -c "from retina_cycle6 import report; report.write()"`.
One defect of Cycle 6 code was repaired in this block: `artifact_audit.read_contrast` took the logarithm of a zero case mean
in its per-gene table; it now stores no ratio there. No stored result changes (the audits still match).

## Done (block 4B, front 6E)

| Item | Where |
|---|---|
| Plan, written first | `manifests/cycle6/plans/C6-STRATEGY-1.json` |
| Audit of the frozen screen (141 rows, recall 7 of 16) | `manifests/cycle6/results/C6-SCREEN-AUDIT-1.json`, `COHORT_ELIGIBILITY.md` |
| Contracts of D02, G4 (availability check) and G6; two searches of GEO; four questions of the mandate | `manifests/cycle6/results/C6-STRATEGY-1.json` |
| O08: coverage, correlations across retinas (network unavailable), datasets used more than once | `manifests/cycle6/products/O08/` |
| O09: support of hypotheses by context; measurements that would change a decision | `manifests/cycle6/products/O09/`, `PRIORITIES.md` |
| Ten path sheets, access inventory, a draft request that was not sent | `manifests/cycle6/strategy/paths.json`, `ACCESS_GAPS.md` |

To repeat: `python -c "from retina_cycle6 import strategy; strategy.run('<inputs>', '<date>')"` (network for GEO and the article text;
`offline=True` reads the cache under `RETINA_C6_WORK`), then `report.write()`.
Not done in this block: the expression tables of the human atlas were not read (hosts outside the network policy); ENA, BioStudies,
institutional repositories and Dryad were not searched; the scan of Cycle 5 was not repeated with more keys (item M10, needs its own plan).

## Done (block 5, front 6C)

| Item | Where |
|---|---|
| Plan, written first | `manifests/cycle6/plans/C6-ATLAS-1.json` |
| Atlas: observations, relations, state matrix, pairs never measured together, profile sheets | `manifests/cycle6/products/atlas/` |
| O03: events with censoring, edges by level, graph by model | `manifests/cycle6/products/O03/` |
| O05: recovery windows | `manifests/cycle6/products/O05/recovery_windows.csv` |
| Result and page | `manifests/cycle6/results/C6-ATLAS-1.json`, `EVIDENCE_ATLAS.md` |

To repeat: `python -c "from retina_cycle6 import atlas, report; atlas.run(); report.write()"` (offline, a few seconds).

## Done (block 6, product layer)

| Item | Where |
|---|---|
| Command line with profiles and product selection | `retina_cycle6/__main__.py` |
| Products inventory and coverage table | `manifests/cycle6/cycle6_products.json`, `manifests/cycle6/coverage.csv` |
| Cone State Explorer (local, one file) | `docs/cycle6/explorer/index.html`, built by `retina_cycle6/explorer.py` |
| Internal draft, proposal B, with its validator | `INTERNAL_DRAFT.md`, `retina_cycle6/manuscript.py` |
| Final report, plain-language page, negative results, verification | `FINAL_REPORT.md`, `PLAIN_LANGUAGE.md`, `NEGATIVE_RESULTS.md`, `VERIFICATION.md` |
| Gates | `retina_cycle6/gates.py` |

To repeat offline: `python -m retina_cycle6 run --profile offline-minimal`.

## Open

0. Merge the 40 evidence rows of `docs/discovery/observatory/audit/Evidence.csv` into the atlas under a new plan (`C6-ATLAS-2`), written first.
   Row RESIDUAL (PMID 36977418) records light responses of degenerating rd10 cones; the atlas of this cycle does not hold it.
1. An independent audit by a party that did not write the code (gate C6-9 is BLOCKED on this).
2. Critical reading of `INTERNAL_DRAFT.md` by a person. Nothing was submitted or sent.
3. The next analysis in the queue: the Cycle 5 scan repeated with the design keys it did not read (M10), under a new plan written first.
4. The access request for the per-library matrices of the rd10 single-cell series: drafted in `manifests/cycle6/strategy/paths.json`, not sent; sending is the owner's decision.
5. Visual review of the Explorer by a person, on a phone and with a screen reader.
6. The draft pull request stays a draft. Merging is the owner's decision.

## Errors and deviations on record

- CPython 3.12.3 was used; the reference is 3.12.14.
- `retina_origins verify` fails on main in this environment (`ValueError: Diverging Replay`); not investigated, not masked.
- Three failed runs of the audit code, each kept in the `attempts` field of its result.
- C6-REFIT/1 part B is long (about 45 seconds per cohort, 160 cohorts). It is complete; a rerun reuses finished cohorts.

## How to resume

```sh
export PYTHONDONTWRITEBYTECODE=1 RETINA_HOME="$(mktemp -d)" RETINA_C6_WORK="$(mktemp -d)"
python -m retina_cycle6 fetch "$RETINA_HOME/inputs"
python -m retina_cycle6 audit --inputs "$RETINA_HOME/inputs" \
  --matrix "$RETINA_HOME/inputs/GSE183206/GSE183206_aggr_filtered_counts_matrix.h5"
python -m retina_cycle6.states_refit 4        # part B of the refit; finished cohorts are reused
python -m retina_cycle6 inventory && python -m retina_cycle6 verify
```

## Data that must not be opened

GSE281959 (alias PRJNA1186154); PRJNA1565336 (aliases GSE355465, SRP758127); the private files of PRJNA707351; the cohorts
left unopened for the selection of M1 (PRJNA1192307, PRJNA294311, PRJNA605144, PRJNA605145, PRJNA639510); the leads
E-MTAB-16122 and E-MTAB-12183; the sealed material of CONE-M1/1; the sealed seed of C5-STRESS/1; the reserve cohort of
C4-G6-v1. `retina_cycle6.custody.check` refuses each of these identifiers on every route. No individual human record is used.
