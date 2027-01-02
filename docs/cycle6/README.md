# Cycle 6 (RC6/1): audit, robustness and identifiability

Status of this page: checkpoint after block 2 (fronts 6A and 6B). The cycle is not complete. Fronts 6C to 6E, the products
O03 to O10, the command line, the local explorer and the draft manuscript are not delivered yet; `HANDOFF.md` lists them.

Evidence produced here is F1 (synthetic) or F2 (retrospective reanalysis of data collected by others). There is no F3 and
no F4. `clinical_n = 0`. Nothing here is clinical guidance.

## Short route

1. `BASELINE.md`: what passed and what failed on main before any change.
2. `EXPOSURE_REGISTER.md`: what was already seen, and what stays closed.
3. `PROTOCOLS.md`: the plans, each written before its computation.
4. `AUDIT.md`: the recorded results computed again by separate code.
5. `SORTED_CONES_REVIEW.md`: what the sorted-cone result depends on.
6. `REVIEW_PR24.md`: the eleven review comments of pull request 24, one by one.
7. `PANEL_SENSITIVITY.md`: the change between the two bulk readings, one step at a time (C6-PANEL/1).
8. `SIGNALS.md`: candidate molecular patterns (O01) and discordant genes (O02).
9. `HANDOFF.md`: where the work stands and what comes next.

## What block 1 found

- The recorded numbers of C5-SORTED/1 and C5-ARTIFACT/1 are reproduced from the pinned public files by separate code:
  1425 of 1425 values. The older records (D01, D03-E4, C5-WITHIN/1) are reproduced at the level their stored values allow.
  No recorded verdict is contradicted. This is an internal computational check, not an independent review.
- The sorted-cone result (`LOWER`, strain-confounded F2) is stable to which retinas are in and is not stable to which genes
  are in. Without Opn1sw the six-gene mean is higher in rd1, not lower. Pde6c is much higher in rd1, but it is also higher
  by a similar amount between two wild-type groups of different strain and age, so the rise cannot be read as compensation.
- If each mouse gave both retinas in both groups, no pairing reaches 1/20. The recorded sentence that the pairing reading
  bounds this case holds for one group at a time only.
- Recomputing the whole statistic for every assignment, as the reviewer asked, changes exact p values in C5-ARTIFACT/1 and
  changes no verdict.
- A plain replay of `retina_cycle5.artifact` would have replaced `docs/cycle5/ARTIFACT.md` with a shorter generated page.
  The guarded replay of Cycle 6 refuses instead.

## What block 2 found

- C6-PANEL/1: the two recorded bulk readings differ mostly because Gnat2 and Pde6h leave the reference, and less because
  they join the outcome. The reference step is the larger one in 6 of 7 contrasts, and both steps are negative in all 7.
  With three samples against three nothing in this family can be called significant, and nothing is.
- The two identity genes are not a stable reference: Arr3 and Rxrg change by different amounts, or in opposite
  directions, in 7 of the 9 contexts where both can be computed.
- O01: Gnat2 and Opn1sw are lower in most of the ten open contexts. That is a molecular pattern associated with the group.
  No context has a light response in the same unit as the RNA, so the functional level is `BLOCKED_NO_PAIRED_FUNCTION`.
- O02: the large rise of Pde6c appears only in the contrast whose two groups are different strains. In the second sorted
  model and in the single-cell rd10 data Pde6c is lower. It is not described as compensation.

None of these is a statement about patients, about function or about treatment.

## What block 3 found

`NOVELTY.md` records a search for prior work on each candidate contribution: 21 queries in PubMed and Europe PMC on
2027-01-01, the twelve starting records confirmed, and the nearest studies read to a stated extent.

- The fall of Gnat2 in rd10 cones is reported in the publication of the single-cell data (Karademir 2022, PMID 35413909).
  Cycle 6 cannot present it as its own observation. What the recorded searches did not find is the contrast of Gnat2
  against Cnga3 and Pde6c.
- A rise of cone genes in rd1 retina is published and was discussed as compensation (Brunet 2023, PMID 37440055, abstract
  only). The reading of Cycle 6 for Pde6c in sorted cones goes the other way and rests on a strain comparison.
- That surviving cones can lose and keep light responses is established (Ellis 2023, PMID 36977418). Proposal C can only be
  a synthesis.
- For the split of the bulk readings into a reference step and a panel step, for the dependence of the sorted-cone sign on
  Opn1sw, and for an atlas of temporal links, the recorded searches found no publication. Originality stays uncertain: this
  is a statement about 21 queries in two services.
- Of the five working questions, A is kept as a worked example of B, C as a section of D, and B is the one selected for the
  internal draft.

## What block 4A found (front 6D, F1)

`SIMULATION_REPORT.md` and `CAUSAL_MODELS.md`. Everything simulated is F1 in arbitrary units and says nothing new about biology.

- Two synthetic scenarios with opposite truths give the same tissue tables: every cone transcript halved in each cone, and
  half of the cones lost. The registered reading calls both `ARTIFACT` in about 95 of 100 tables. It is right in one and wrong
  in the other, and no rule that reads only such a table can be right in both.
- Each rule has a scenario that defeats it in nearly every table: a fall of the identity markers per cone hides a true
  deficit (1893 wrong of 2000 for the identity-only reading), a rise of them invents one (1965 of 2000).
- Rod-derived signal in the outcome genes, with rods lost, gives `SURVIVES` in 949 of 2000 tables for the identity-only
  reading and in 1127 of 2000 for the main reading, although the level per cone did not change.
- The criterion used in block 2 to call two identity genes discordant is raised in 832 of 2000 null tables, where neither gene
  changed. The count of 7 discordant contexts of 9 in `SIGNALS.md` therefore cannot be read as 7 real disagreements. The
  stored result of block 2 is unchanged; this limit is added to it here.
- D02: the bulk contrast alone has rank 1 of 4. Counts identify only the count term, and not even that when they share the
  bias of the RNA. Regulation and mixture are separated only by an independent estimate of the mixture.
- Of 15 pairs of hypotheses, 10 are distinguishable under the assumptions of the toy model and 5 only if secondary effects
  do not occur; the pair of the mixture example is the sixteenth row. None of the 16 is distinguishable on the two axes the
  open data hold. The metabolic and the phototransduction hypotheses are separated only by the order of two quantities in
  the same unit over time.
- Survival and function: in the toy model the output alone does not tell loss of cones from loss of response per cone;
  selection can raise the response per remaining cone while cells are lost; rescued cones that do not respond raise
  survival and lower the response per remaining cone. None of the seven published sources of C5-MEASURES/3 gives a cone
  count and a cone response from the same unit.
- Profiles (O06, C6-MODELS/2): 15 rows, no row with three directly measured axes, clustering not run. Only structure is measured
  directly in any row; metabolism, oxidative stress, phototransduction and circuit never are.

## What block 4B found (front 6E: strategy, O08, O09)

`COHORT_ELIGIBILITY.md`, `ACCESS_GAPS.md` and `PRIORITIES.md`. This block is metadata and planning: no cohort was opened.

- The screen of Cycle 5 has 141 rows and 0 eligible; its counts follow from its table. The scan behind it recalled
  7/16 cohorts this repository already knew (Wilson 95% interval 0.231 to 0.668).
  Of the 9 lost, 8 were lost because no model label was read, and
  4 of those carry a key the scan did not read.
  216 single-cell retina projects carry no label at all. Zero eligible rows is an observation about
  this screen and does not show that no eligible data exist.
- Contract of G4, availability only: the open rd10 P21 series deposits one aggregated filtered matrix and no file per library.
  Missing: raw and filtered feature-barcode matrix of each library; the aggregation table and its normalisation mode. G4, D02 and G6 stay blocked; the reserve of G6 was not opened.
- Two recorded searches of GEO returned 7 series, read by title only. None answers
  whether sorted cones on a matched strain exist or whether counts, RNA and function were taken in the same unit: both stay unknown.
- O08: the human atlas was read as metadata from its article only; Cycle 6 examined 0 cells and 0 donors of it. In the sorted-cone
  libraries 84 correlations across retinas were computed and none can be an edge: with six retinas the
  smallest corrected p is 7/90. The network is reported as unavailable. Eight datasets were used more than once; no reuse counts as replication.
- O09, first table: hypotheses are ranked inside one context only, by dominance. 11 of
  24 cells have no source at all, which is kept apart from evidence against. Strict rankings:
  K1: C6-PHOTO above C6-CIRCUIT; K1: C6-MEASURE above C6-CIRCUIT; K1: C6-STRUCT above C6-CIRCUIT; K3: C6-MEASURE above C6-PHOTO; K4: C6-STRUCT above C6-REDOX C6-CIRCUIT.
- O09, second table (C6-STRATEGY/2): 4 of 10 measurements are on the frontier (M2, M6, M8, M10). The first position changes
  with the weights: the repeat of the scan with more keys comes first when access and cost count, and the paired measurements that need a
  laboratory come first when the separation of hypotheses counts twice.
- Ten paths have a sheet; 2 were executed or partly executed in
  this cycle and the rest are proposals. Nothing was requested from or sent to anyone.

## What block 5 found (front 6C: atlas, O03, O05)

`EVIDENCE_ATLAS.md`. Descriptive: author statements stay as Cycle 5 read them, and project numbers sit in separate rows.

- The atlas has 93 lines: the 87 statements of seven papers and 6 numbers computed here.
  29 lines carry an observed result; the rest are design lines, statements that something was not
  measured, or fields not extracted. A measured zero, "not measured", "unknown" and "not applicable" are four different values.
- Of 90 pairs of cone axes by model, 80 have an axis with no observed line among the sources read, and 0 are documented
  in the same animal or cell (for 8 the link is not stated). No pair of lines is verified as independent; the author statement on the rd10 single-cell data and the
  project's own reading of it are one origin (the same four libraries).
- Order of events (O03): 37 pairs of events, 4 with a readable order and 33 indeterminate. The 4 ordered
  pairs are all in rd10 and all between different animals (3 between studies, 1 between age groups of one study):
  a change of cone RNA and of the inner segment is reported at day 21, when the density of labelled cones is called comparable and the
  whole-retina response has not fallen. None is an order inside one cone, one retina or one animal, and none is a cause.
- Recovery windows (O05): 5 models, 0 lines of recovery, every window `WINDOW_NOT_ESTIMABLE`. This is absence of follow-up or of
  measurement, not evidence that recovery is impossible. No line reaches R1 on the reversibility scale.
- The plan said in advance that these levels were expected to be empty; they are.

## What block 6 delivered (product layer)

- Command line: `python -m retina_cycle6` with `panels`, `atlas`, `simulate`, `prioritize`, `search`, `report`, `products`, `explorer` and `run`
  (profiles `offline-minimal`, `audit`, `public`; or `--products O03,O05`). Without network and without inputs the default profile passes and
  leaves every stored file byte for byte as it was. A command that lacks its inputs answers `BLOCKED` and names the argument.
- `manifests/cycle6/cycle6_products.json`: one entry per product, observed and simulated rows counted apart; `coverage.csv` is the table of gate C6-10.
- `explorer/index.html`: the local Cone State Explorer, one file, no network. Ten views, keyboard navigation, 390 px, an F1 mixture bench kept apart.
- `INTERNAL_DRAFT.md`: an internal draft for article proposal B. Every number of its Results is read from a stored file. Not submitted anywhere.
- `FINAL_REPORT.md` (questions 01 to 12), `PLAIN_LANGUAGE.md`, `NEGATIVE_RESULTS.md`, `VERIFICATION.md`.
- The cycle is not complete in full: an independent audit is pending, and four products are PARTIAL with the blocked part named in `FINAL_REPORT.md`.
- Known gap of the atlas: the 40 evidence rows of the Observatory audit of an earlier cycle are not merged. One records light responses of degenerating rd10 cones (PMID 36977418).

## States of the analyses

Three separate fields: the operational state, the evidence class, and the scientific verdict in the token of its protocol.

| Analysis | Operational state | Evidence | Verdict or reading |
|---|---|---|---|
| C6-AUDIT/1 on C5-SORTED/1 | VERIFIED (level A) | F2 | 1081 of 1081 match; `LOWER` stays, strain-confounded |
| C6-AUDIT/1 on C5-ARTIFACT/1 | VERIFIED (level A) | F2 | 344 of 344 match; main 4/0/3, identity-only 1/0/6 stay |
| C6-AUDIT/1 on D01 | VERIFIED (level C) | F2 | `REFUTED` stays, limited to the tested comparison |
| C6-AUDIT/1 on D03-E4 | VERIFIED (level C) | F2 | S below zero in 8 of 8 selections of the same 4 mice; D03 stays F2 |
| C6-AUDIT/1 on C5-WITHIN/1 | VERIFIED (level B, and replay from the pinned matrix) | F2 | `INFEASIBLE` stays |
| C6-AUDIT/1 on PRJNA707351 P23H | BLOCKED (`BLOCKED_BY_ACCESS`); design arithmetic VERIFIED | none | not run; smallest p 1/15, or 1/9 without Het_5 |
| C6-AUDIT/1 on the Mueller report | BLOCKED (`BLOCKED_BY_ACCESS`), level D | none | `INDETERMINATE` as the report states; not recomputed |
| CONE-M1/1, sealed seed of C5-STRESS/1 | BLOCKED (`BLOCKED_BY_CUSTODY`) | none | not run, not opened |
| C6-INFLUENCE/1 | VERIFIED | F2 exploratory, post hoc | no verdict by plan |
| C6-REFIT/1 part A | VERIFIED | F2 exploratory, post hoc | no verdict changes |
| C6-REFIT/1 part B | VERIFIED (160 of 160 cohorts) | F1 | 640 of 640 recorded rows reproduced; p changes in 137 of 275 tests; no reading changes; HB3 stays FAILED |
| C6-PANEL/1 | VERIFIED | F2 exploratory, post hoc | no verdict by plan |
| C6-SIGNALS/1 (O01, O02), descriptive level | VERIFIED | F2 exploratory, descriptive | no verdict by plan |
| C6-SIGNALS/1, functional level | BLOCKED (`BLOCKED_NO_PAIRED_FUNCTION`) | none | not run |
| C6-DEPTH/1 | VERIFIED | F1 | 0 of 480 flags change |
| C6-NOVELTY/1 (O10, search and sheets) | VERIFIED for the search; the internal draft is PLANNED | literature search; adds no evidence grade | labels: 4 `CLOSE_PRIOR_WORK`, 2 `UNKNOWN`, 1 `PRIOR_WORK_FOUND`, 1 `METHOD_KNOWN` |
| C6-MODELS/1 (O04, O06, O07) | VERIFIED | F1 for simulations and identifiability; F2 descriptive for the evidence matrix | no verdict by plan; 83200 readings for the benchmark and 5200 for a post hoc diagnostic |
| C6-STRATEGY/1 (O08, O09, paths, contracts) | VERIFIED | metadata and planning; the correlation table is F2 exploratory, post hoc | no verdict; rankings are judgments on stated criteria |
| C6-ATLAS/2 (atlas, O03, O05) | VERIFIED | descriptive; author statements not reanalysed, project rows F2 | no verdict; 0 ordered pairs (BEFORE), 37 ORDER_INDETERMINATE, 0 recovery windows estimable |
| D02, G4, G6, Chen S02, OCT-980 | unchanged | as recorded | historical states preserved; not touched |

## Gates

A gate records whether a technical requirement was met. A PASS leaves the scientific question where it was. The table is kept in
`retina_cycle6/gates.py`; the Explorer and `FINAL_REPORT.md` read the same table.

| Gate | Status | Reason and evidence |
|---|---|---|
| C6-0 Base and scope | PASS | Two recorded deviations: CPython 3.12.3 in place of 3.12.14, and `retina_origins verify` already fails on main in this environment. `BASELINE.md` |
| C6-1 Custody | PASS | Exposure register written before the first fetch; 13 reserved identifiers and aliases refused by code. `EXPOSURE_REGISTER.md` |
| C6-2 Contracts | PASS | Eleven plans, each written before its analysis; post hoc items are marked as such. `PROTOCOLS.md` |
| C6-3 Audit | PASS | 1498 of 1505 recorded values recomputed and matching, 0 mismatches. Three targets BLOCKED: P23H execution and the Mueller report (access), CONE-M1/1 and the sealed seed (custody). `AUDIT.md` |
| C6-4 Robustness | PASS | F1 code checks pass. On the open data (F2) the functional level of O01 is BLOCKED: no light response in the same unit as the RNA. `PANEL_SENSITIVITY.md` |
| C6-5 Atlas | PASS | 93 lines, eight relation types, events with censoring, recovery windows. Sex, region and uncertainty were not extracted by Cycle 5 and are UNKNOWN. `EVIDENCE_ATLAS.md` |
| C6-6 Models | PASS | Generator and evaluator are separate modules; new seeds; the worst scenario of each rule is reported. `SIMULATION_REPORT.md` |
| C6-7 Strategy | PASS | Ten path sheets, two queues, three contracts, access inventory. The expression tables of the human atlas were not read. `PRIORITIES.md` |
| C6-8 Product | PASS | Command line with profiles; Explorer opened in a headless browser at 390 px and at desktop width with no console error. Visual review by a person is pending. `VERIFICATION.md` |
| C6-9 Final review | BLOCKED | Protected inventory unchanged, tests and deterministic replay done by the same author. An independent audit has not happened and is pending. `VERIFICATION.md` |
| C6-10 Coverage of the deliverables | PASS | The ten products are accounted for: 6 VERIFIED and 4 PARTIAL, each partial one with its blocked component named. No blocked computation changes state by this gate. `FINAL_REPORT.md` |
| C6-11 Scientific communication | PASS | Recorded search, matrix, five sheets and one internal draft that passes the validator. Not released as ready: critical reading by a person is pending. `NOVELTY.md` |

## How to run

```sh
export PYTHONDONTWRITEBYTECODE=1 RETINA_HOME="$(mktemp -d)"
python -m unittest discover -s tests/cycle6
python -m retina_cycle6 verify                      # offline
python -m retina_cycle6 fetch  "$RETINA_HOME/inputs" # pinned public tables only, outside the repository
python -m retina_cycle6 audit --inputs "$RETINA_HOME/inputs"
```
