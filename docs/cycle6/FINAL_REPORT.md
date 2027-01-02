# Cycle 6: final report

Grades: F1 (synthetic) and F2 (retrospective reanalysis) only. clinical_n = 0. Research use; no clinical guidance.

## Short synthesis for the owner

Three things are kept apart.

- Implementation: the ten products exist and are accounted for (6 VERIFIED, 4 PARTIAL, each partial one with its blocked part named). The command line, the products file and the local Explorer work offline.
- Audit: an internal check by separate code reproduced 1498 of 1505 recorded values with 0 mismatches. It is not an independent review; that is pending.
- The biological question: not solved. The open data do not tell a cone that is alive and silent from a cone that is gone, or a change of expression from a change of composition. The cycle shows why, and which measurements would separate them under stated assumptions (shown on synthetic tables, F1).

The cycle is not complete in full. Still owed or blocked:

- An independent audit has not happened. Every check in this cycle was run by the party that wrote the code and knew the results.
- O01: the functional level is blocked. No dataset read in this cycle holds a cone light response in the unit of its RNA.
- O06: clustering was not run. No row has three directly measured axes, the criterion of the plan.
- O08: the expression tables of the human atlas were not read (hosts outside the network policy); 0 cells and 0 donors were examined.
- O10: the draft has not been read critically by a person. The search did not cover Embase, Scopus, Web of Science, patents or conference abstracts.
- Audit: three targets stay blocked (the P23H execution and the Mueller report by access; CONE-M1/1 with its sealed seed by custody).
- Atlas: the 40 evidence rows of the Observatory audit of an earlier cycle (`docs/discovery/observatory/audit/Evidence.csv`) were not merged. One of them (row RESIDUAL, PMID 36977418) records light responses of degenerating rd10 cones, so 'no observed line' for an axis refers to the sources of this atlas only.
- Explorer: flows ran in a headless browser; a visual review by a person is pending.

## The four plain answers (the same text the Explorer shows)

- **Which signals persist?** Gnat2 RNA is lower in 8 of 10 contexts, and lower relative to the identity genes in 9 of 9 where that can be computed. It is a difference of RNA between groups.
- **Which depend on the markers?** In whole retina the reference genes explain more of the change than the outcome genes in 6 of 7 contrasts. In sorted rd1 cones the sign of the panel depends on the genes kept: 41 of 63 gene subsets are below zero and the rest are not.
- **Which observations are missing?** 11 of 24 hypothesis-by-context cells have no source. Pairs of cone measures documented in the same animal or cell: 0 (for 8 pairs the link is not stated). No context has a cone light response in the unit of its RNA.
- **Is there direct evidence of reversibility?** No. 5 models, 0 lines of recovery; every window is WINDOW_NOT_ESTIMABLE. This is absence of measurement, not evidence that recovery is impossible.

## Gates

| Gate | Name | Status | Reason | Evidence |
|---|---|---|---|---|
| C6-0 | Base and scope | PASS | Two recorded deviations: CPython 3.12.3 in place of 3.12.14, and `retina_origins verify` already fails on main in this environment. | `BASELINE.md` |
| C6-1 | Custody | PASS | Exposure register written before the first fetch; 13 reserved identifiers and aliases refused by code. | `EXPOSURE_REGISTER.md` |
| C6-2 | Contracts | PASS | Eleven plans, each written before its analysis; post hoc items are marked as such. | `PROTOCOLS.md` |
| C6-3 | Audit | PASS | 1498 of 1505 recorded values recomputed and matching, 0 mismatches. Three targets BLOCKED: the P23H execution and the Mueller report by access (7 values not recomputed), and CONE-M1/1 with its sealed seed by custody (not opened). | `AUDIT.md` |
| C6-4 | Robustness | PASS | F1 code checks pass. On the open data (F2) the functional level of O01 is BLOCKED: no light response in the same unit as the RNA. | `PANEL_SENSITIVITY.md` |
| C6-5 | Atlas | PASS | 93 lines, eight relation types, events with censoring, recovery windows. Sex, region and uncertainty were not extracted by Cycle 5 and are UNKNOWN. Reservation: the atlas reads the seven papers of C5-MEASURES/3 and six project rows; the 40 evidence rows of the Observatory audit of an earlier cycle were checked for shared sources only and are not merged. | `EVIDENCE_ATLAS.md` |
| C6-6 | Models | PASS | Generator and evaluator are separate modules; new seeds; the worst scenario of each rule is reported. | `SIMULATION_REPORT.md` |
| C6-7 | Strategy | PASS | Ten path sheets, two queues, three contracts, access inventory. The expression tables of the human atlas were not read. | `PRIORITIES.md` |
| C6-8 | Product | PASS | Command line with profiles; Explorer opened in a headless browser at 390 px and at desktop width with no console error. Visual review by a person is pending. | `VERIFICATION.md` |
| C6-9 | Final review | BLOCKED | Protected inventory unchanged, tests and deterministic replay done by the same author. An independent audit has not happened and is pending. | `VERIFICATION.md` |
| C6-10 | Coverage of the deliverables | PASS | The ten products are accounted for: 6 VERIFIED and 4 PARTIAL, each partial one with its blocked component named. No blocked computation changes state by this gate. | `FINAL_REPORT.md` |
| C6-11 | Scientific communication | PASS | Recorded search, matrix, five sheets and one internal draft that passes the validator. Not released as ready: critical reading by a person is pending. | `NOVELTY.md` |

## Delivery paths

| Id | State | Verdict | Main files | Test |
|---|---|---|---|---|
| O01 | PARTIAL | no validated signature; Gnat2 lower in 8 of 10 contexts, a difference of RNA between groups | `manifests/cycle6/products/O01/signature_candidates.csv`; `manifests/cycle6/products/O01/synthetic_example_F1.json`; `docs/cycle6/SIGNALS.md` | `tests/cycle6/test_panels.py` |
| O02 | VERIFIED | not described as compensation: the large rise appears only where the two groups are different strains | `manifests/cycle6/products/O02/compensation_evidence.csv`; `manifests/cycle6/products/O02/rival_explanations.csv`; `docs/cycle6/SIGNALS.md` | `tests/cycle6/test_panels.py` |
| O03 | VERIFIED | four ordered pairs in rd10, all between different animals; none inside one cone, retina or animal | `manifests/cycle6/products/O03/events.csv`; `manifests/cycle6/products/O03/temporal_edges.csv`; `manifests/cycle6/products/O03/precedence_graph.json` | `tests/cycle6/test_atlas.py` |
| O04 | VERIFIED | no verdict by plan; each rule has a scenario that defeats it in nearly every table | `manifests/cycle6/products/O04/bias_benchmark.csv`; `manifests/cycle6/products/O04/mixture_demo.json`; `docs/cycle6/SIMULATION_REPORT.md` | `tests/cycle6/test_models.py` |
| O05 | VERIFIED | WINDOW_NOT_ESTIMABLE for every model; no line of recovery | `manifests/cycle6/products/O05/recovery_windows.csv`; `docs/cycle6/EVIDENCE_ATLAS.md` | `tests/cycle6/test_atlas.py` |
| O06 | PARTIAL | descriptive only; no grouping was computed | `manifests/cycle6/products/O06/mechanism_profiles.csv`; `manifests/cycle6/products/O06/stability_report.json`; `docs/cycle6/CAUSAL_MODELS.md` | `tests/cycle6/test_models.py` |
| O07 | VERIFIED | in the observed data every pair is indistinguishable; in the toy model (F1) 10 of 15 hypothesis pairs separate under stated assumptions | `manifests/cycle6/products/O07/published_sources_in_the_frame.csv`; `manifests/cycle6/products/O07/identifiability.csv`; `manifests/cycle6/products/O07/survival_function.json` | `tests/cycle6/test_models.py` |
| O08 | PARTIAL | no network; a correlation across retinas is not coexpression within a cell | `manifests/cycle6/products/O08/public_reference_coverage.csv`; `manifests/cycle6/products/O08/coexpression_edges.csv`; `manifests/cycle6/products/O08/studies_used_more_than_once.csv` | `tests/cycle6/test_strategy.py` |
| O09 | VERIFIED | no global ranking; dominance inside each context; the first measurement changes with the weights | `manifests/cycle6/products/O09/hypothesis_evidence.csv`; `manifests/cycle6/products/O09/measurement_priority.csv`; `docs/cycle6/PRIORITIES.md` | `tests/cycle6/test_strategy.py` |
| O10 | PARTIAL | no label of originality; 4 CLOSE_PRIOR_WORK, 2 UNKNOWN, 1 PRIOR_WORK_FOUND, 1 METHOD_KNOWN | `manifests/cycle6/products/O10/novelty_matrix.csv`; `manifests/cycle6/products/O10/article_sheets.json`; `docs/cycle6/NOVELTY.md` | `tests/cycle6/test_novelty.py` |

Inventory of the ten products: `manifests/cycle6/cycle6_products.json`. Explorer: `docs/cycle6/explorer/index.html`. Plain-language page: `PLAIN_LANGUAGE.md`.

## Coverage of the deliverables (gate C6-10)

| Product | Implementation | F1 test | Execution on real data | Scientific support | Gap |
|---|---|---|---|---|---|
| O01 | PARTIAL | yes: synthetic example kept apart | yes: 80 rows from open data or published lines | a difference of RNA between groups; no link to function | functional level: BLOCKED: no light response in the same unit as the RNA |
| O02 | VERIFIED | yes: association that disappears when groups are separated | yes: 108 rows from open data or published lines | rival explanations not excluded | Genotype, strain and series are one column of the design. |
| O03 | VERIFIED | yes: invented events for the edge rule | yes: 65 rows from open data or published lines | order between different animals only | Every event is cross-sectional; first detection is not biological onset. Evidence rows of earlier cycles are not merged. |
| O04 | VERIFIED | yes: the product itself | not applicable: synthetic by design | none claimed: F1 | Synthetic. It tests the reading, not biology. |
| O05 | VERIFIED | yes: invented lines for the scale | yes: 5 rows from open data or published lines | none: no recovery line | Absence of follow-up or of measurement, not evidence that recovery is impossible. |
| O06 | PARTIAL | yes: incomplete matrix stays descriptive | yes: 15 rows from open data or published lines | descriptive | clustering: NOT_RUN: no row has three directly measured axes, the criterion of the plan |
| O07 | VERIFIED | yes: exact arithmetic of the frame | yes: 7 rows from open data or published lines | F1 statements of what cannot be told apart | A toy model; the seven published sources cannot be placed in the survival and function frame. |
| O08 | PARTIAL | yes: invented archive answers and series records | yes: 103 rows from open data or published lines | no network supported | expression tables of the human atlas: BLOCKED: hosts outside the network policy; 0 cells and 0 donors examined |
| O09 | VERIFIED | yes: dominance and duplication checks | yes: 34 rows from open data or published lines | judgments, components stored | Levels are judgments; a position is not a probability. |
| O10 | PARTIAL | yes: validators on invented sheets | yes: 21 rows from open data or published lines | a recorded search; no label of originality | external critical review: PENDING |

A documentary front needs no invented biological test. The gate counts deliverables; it changes the state of no blocked computation.

## Questions 01 to 12

### 01. Does the relative Gnat2 signal persist in the recorded selections, and what does it say about protein activity?

It persists as RNA. Gnat2 is lower in 8 of 10 contexts and lower relative to the identity genes in 9 of 9 where that can be computed. In sorted rd1 cones the log2 difference is -0.960166 (exact p 1/462, 2/77 after correction), and -1.357951 in the second sorted model (4 against 3 retinas, exact p 2/35). In the rd10 single-cell data the adjusted difference is below zero in 8 of 8 selections, which are 8 readings of the same 4 mice and count once. About protein activity it says nothing: no context measured the protein, its activity or a light response in the unit of the RNA.

### 02. How much of the change in C5-ARTIFACT comes from the reference, how much from the panel, and how much cannot be computed?

Between the registered reading and the identity-only reading, the reference step is the larger one in 6 of 7 contrasts and both steps are negative in 7 of 7. No step is below 1/20 after correction (smallest corrected p 1/5). What cannot be computed: the true share due to cell composition, because no series holds an independent count of cones; and any gene a platform does not measure (listed by contrast in the column `genes_not_usable` of `panel_sensitivity.csv`). The verdicts of C5-ARTIFACT/1 stay as recorded.

### 03. Does the sorted-cone result depend on opsins, genetic background, selection or composition?

Demonstrated by arithmetic: the sign of the six-gene panel depends on the genes kept (41 of 63 subsets below zero; opsin-dependent: true; mixed directions: true) and does not depend on which retinas are kept (0 of 12 single removals at or above zero). Pde6c differs by 3.171557 and Opn1sw by -2.41818. Not separable: genotype, strain and series change together, and two wild-type groups of different strain and age differ in Pde6c by 2.57486 (the rd1 difference is WITHIN_WILD_TYPE_RANGE; for Gnat2 it is BEYOND_WILD_TYPE_RANGE). Only compatible with the data, not shown: an effect of the rd1 genotype on Gnat2, a shift of the share of S and M cones, and compensation by Pde6c.

### 04. Which opposite explanations give the same data, and which measurement separates them?

In the synthetic frame a proportional change in every cell and a pure change of composition give the same tables; the rule calls both ARTIFACT (1897/2000 and 1887/2000 tables, F1). Losing half of the cones and halving the response of each cone give the same summed signal (F1). In the toy model (F1), of 15 pairs of hypotheses 10 separate under stated assumptions and 5 stay inconclusive. In the open data (F2) every pair is INDISTINGUISHABLE_IN_OBSERVED_DATA. Measurements on the frontier: M2 (an rd10 P21 cohort with cone identity from a reporter, against wild type); M6 (outer segment structure and light response of the same cones); M8 (cone current and ganglion cell output of the same retina); M10 (the scan of Cycle 5 repeated with the design keys it did not read). Each separates pairs only under the assumptions written in `CAUSAL_MODELS.md`.

### 05. Is there evidence of functional recovery in the same cell, only residual function, or only association between studies?

None of recovery. The atlas holds 0 lines of recovery in 5 models and no unit followed over time. What exists is residual function without a cone-isolated measure (a whole-retina flash response in the rd10 mouse that rises up to 3 weeks and is abolished in older mice, the next age examined being 5 weeks; ROS-06), and a record of an earlier cycle of this repository: some degenerating rd10 cones retained light responses at an advanced stage (PMID 36977418; `docs/discovery/observatory/audit/Evidence.csv`, row RESIDUAL: cells pooled, number of mice unresolved, selected recordable cones, no longitudinal recovery rate). That row was not re-read in this cycle and is not merged into the atlas. It is residual function, not recovery. Model, region and interval of a recovery: none can be stated.

### 06. Which hypotheses lost strength, which gained limited support, and which stay blocked?

Lost strength as a description: compensation by Pde6c (higher in 4 and lower in 6 of 10 contexts; the large rise sits inside the range between two wild-type groups of different strain and age). D01 stays REFUTED. Limited support, by dominance inside one context: K1: C6-PHOTO above C6-CIRCUIT; K1: C6-MEASURE above C6-CIRCUIT; K1: C6-STRUCT above C6-CIRCUIT; K3: C6-MEASURE above C6-PHOTO; K4: C6-STRUCT above C6-REDOX C6-CIRCUIT. 11 of 24 cells have no source at all. Blocked: D02, G4 and G6, whose contracts are unchanged. What would change each state is in the column `observation_that_would_invert` of `hypothesis_evidence.csv`; for G4 it is the per-library matrices of the rd10 single-cell series.

### 07. What is the next analysis with permitted data, the most useful access request, and the most informative collaboration?

Next analysis: M10 (the scan of Cycle 5 repeated with the design keys it did not read); it reads public metadata only. Most useful access request: the per-library matrices of GSE183206 before aggregation, which the deposit does not hold (M1 (libraries of GSE183206 before aggregation, and the selections repeated per library)); a draft of the request is in `manifests/cycle6/strategy/paths.json` and was not sent. Most informative collaboration (joint first when separation is weighted double): M6 (outer segment structure and light response of the same cones) and M8 (cone current and ganglion cell output of the same retina).

### 08. What did Cycle 6 add beyond the publications and Cycle 5?

An audit by separate code (1498 of 1505 values matching, 0 mismatches, 7 not recomputable); the split of the Cycle 5 reading into a reference step and a panel step; the sorted-cone sign traced to single genes with a wild-type yardstick; a benchmark where each reading rule meets the scenario that defeats it; an atlas that shows which cone measures are not found together in the sources read; and a recorded literature search. Negative results: no contrast survives, no step passes correction, no coexpression edge, no recovery window, 0 eligible cohorts in the Cycle 5 screen (whose recall on known cohorts is 7/16). Infeasible or blocked: C5-WITHIN/1, clustering of profiles, the functional level, G4, D02, G6. Limits of the search: PubMed and Europe PMC only; no result is a statement of originality.

### 09. Is there a signature linked to measured function, or only a difference of RNA between groups? Does PDE6C have independent support for a compensatory association?

Only a difference of RNA between groups; the functional level is BLOCKED_NO_PAIRED_FUNCTION. PDE6C has no independent support for compensation: its direction is mixed (4 higher, 6 lower of 10), and its large rise appears only where the two groups are different strains.

### 10. Was the sequence of events observed in the same unit or rebuilt between studies? Which recovery intervals can be reported?

Neither: 0 pairs have a readable order and all 37 pairs are indeterminate (in C6-ATLAS/2, removing the unsupported P21 baselines on MUR-05/06 and ROS-06 reduced the 4 cross-animal BEFORE edges of C6-ATLAS/1 to 0). None is inside one cone, one retina or one animal. No recovery interval can be reported: every window is WINDOW_NOT_ESTIMABLE.

### 11. Do molecular profiles cross genotypes, or follow platform, stage and background? How much public data was actually processed?

Not separable here. The lower Gnat2 RNA appears across genotypes, but each context is also its own platform, stage and strain. The profile matrix has 15 rows and was not clustered (NOT_RUN: the criterion of the plan is not met). Processed: 5 whole-retina series (7 contrasts), two sorted-cone series (19 retinas in four groups), one rd10 single-cell series (4 mice, one aggregated matrix), and 87 statements of seven open-access papers. From the human atlas: 0 cells, metadata only.

### 12. Which hypothesis is best supported in each context, which measurement would most reduce uncertainty, and which article proposal deserves critical review now?

By context: K1: C6-PHOTO above C6-CIRCUIT; K1: C6-MEASURE above C6-CIRCUIT; K1: C6-STRUCT above C6-CIRCUIT; K3: C6-MEASURE above C6-PHOTO; K4: C6-STRUCT above C6-REDOX C6-CIRCUIT; the P23H context has no strict ranking. No hypothesis is best across contexts, and none is compared between contexts. Measurement: it depends on the weights. With equal weights M10 (the scan of Cycle 5 repeated with the design keys it did not read) comes first; with separation weighted double, joint first: M6 (outer segment structure and light response of the same cones) and M8 (cone current and ganglion cell output of the same retina). Article proposal for critical review now: B (composition and normalisation), as an internal draft in `INTERNAL_DRAFT.md`.

## Candidate contributions

No row is presented as a discovery. The last column gives the label of the recorded search (`NOVELTY.md`); `UNKNOWN` means no prior work was found in a limited search, not that none exists.

| Result | Path | Computation that supports it | Main counterexample | Prediction that could contradict it | Standing |
|---|---|---|---|---|---|
| Reference step and panel step of a marker-adjusted reading | `manifests/cycle6/results/C6-PANEL-1.json` | reference step larger in 6 of 7 contrasts | one contrast where the panel step is the larger | with an independent count of cones, readings A and B would agree | added to this repository in this cycle; search label CLOSE_PRIOR_WORK |
| Sorted-cone sign traced to single genes, with a wild-type yardstick | `manifests/cycle6/results/C6-INFLUENCE-1.json` | 41 of 63 gene subsets below zero | the sign is stable when retinas are removed, so one animal does not explain it | wild-type cones of the mutant's strain would show whether the Pde6c difference is strain | added to this repository in this cycle; search label UNKNOWN |
| Lower Gnat2 RNA across contexts | `manifests/cycle6/results/C6-SIGNALS-1.json` | lower in 8 of 10 contexts | two contexts where it is higher | a cone response that is normal in the same unit would cut the link to function | agrees with published single-cell work (PMID 35413909); the rd10 single-cell context is that paper's own data and is not a replication; search label CLOSE_PRIOR_WORK |
| A reading rule cannot tell a global change from a change of composition | `manifests/cycle6/results/C6-MODELS-1.json` | ARTIFACT in 1897/2000 and 1887/2000 tables of the twin scenarios (F1) | with subtype profiles the pair separates, except for a change of capture | not applicable: a property of the rule on synthetic tables | F1 only; search label METHOD_KNOWN |
| No two cone measures in one animal among the sources read; no supported precedence order between events | `manifests/cycle6/results/C6-ATLAS-2.json` | 0 pairs documented in the same animal or cell; 0 ordered pairs (37 indeterminate) | the Observatory audit of an earlier cycle holds a row for PMID 36977418 (light responses of degenerating rd10 cones) that this atlas did not merge | merging that row adds a cone response line for rd10; whether it pairs with structure in one unit is not known | added to this repository in this cycle; search label UNKNOWN |

## Verifications

| Kind | Name | Exit | Reading |
|---|---|---|---|
| verify | retina_english | 0 | PASS |
| verify | retina_lab | 0 | PASS |
| verify | retina_matrix | 0 | PASS |
| verify | retina_origins | 1 | PRE-EXISTING: fails on main in this environment as well (baseline of block 1) |
| verify | retina_discovery | 0 | PASS |
| verify | retina_cycle6 | 0 | PASS |
| suite | campaigns | 0 | PASS |
| suite | consultation | 0 | PASS |
| suite | cycle4 | 0 | PASS |
| suite | cycle5 | 0 | PASS |
| suite | cycle6 | 0 | PASS |
| suite | discovery | 0 | PASS |
| suite | english | 0 | PASS |
| suite | lab | 0 | PASS |
| suite | matrix | 0 | PASS |
| suite | observatory | 0 | PASS |
| suite | origins | 1 | PRE-EXISTING: one error, the same replay check as the verifier |
| suite | phase4 | 0 | PASS |
| suite | phase5 | 0 | PASS |
| suite | phase5_ext | 0 | PASS |
| tool | retina_claims | 0 | PASS |
| tool | verify_phase2 | 0 | PASS |

Details, environment and what each failure means: `VERIFICATION.md`.

## What was not checked

- No person other than the author of the code reviewed any analysis, page or figure.
- The Explorer was not tested with a screen reader or on a physical phone.
- Cited papers were read at the extent recorded in the search log; their data were not reanalysed unless a project row says so.
- The reserved and held datasets were not opened, so nothing is known about them.
- The English text was not compared with a Portuguese original.
- The evidence rows of the Observatory audit of an earlier cycle were not merged into the atlas, and the negative registers and Origins were not crossed line by line.

## Next concrete action

First, merge the evidence rows of the Observatory audit into the atlas under a new plan written first (one of them bears on residual cone function). Then repeat the Cycle 5 scan reading the design keys it skipped (M10). Depends on: public archive metadata only, under a new plan written first. Stop condition: if the scan again returns no cohort with paired measures,
record it and move to the access request for the per-library matrices of the rd10 single-cell series, which needs the owner's decision to send.
