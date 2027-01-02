# C6-STRATEGY/1: priorities (O09)

Two separate tables. The first orders how well each hypothesis is supported inside one context. The second orders the measurements
that would change a decision. A well supported hypothesis may need little further work, and an uncertain one may justify the next measurement.
Tied scores receive the same rank (standard competition ranking). A position is a support for a decision. It is not a probability of success, a power or a cost in money.

## Table 1: support of each hypothesis, by context

Rule, written before the levels: Within one context (model and stage) hypothesis a ranks above b only if every level of a is at least that of b and one is higher. Otherwise the two are tied or incomparable. No rank is given across contexts. A cell without any source is INSUFFICIENT_DATA, which is different from evidence against. Each biological origin counts once. 0 none, 1 weak, 2 moderate, 3 strong. Each level is a judgment written with its basis. F1 results enter no level.
Criteria, in the order of the level column: measure_matches_mechanism, units_linked, confounders_separated, independence, direction_consistent, precision, contrary_tests_survived, transportable.

### K1: rd10 mouse, about P21

| Hypothesis | Origins | Levels (8 criteria) | Ranks above | Main doubt | Would invert the reading |
|---|---|---|---|---|---|
| C6-PHOTO | 1 | 1 0 0 1 2 0 1 0 | C6-CIRCUIT | whether the fall is per cone or of selection | a normal cone light response in the same animals |
| C6-MEASURE | 3 | 2 1 0 2 0 0 1 0 | C6-CIRCUIT | how much of the difference is recovery and reference | the same difference with cones identified without cascade genes |
| C6-STRUCT | 1 | 2 0 1 1 1 1 0 0 | C6-CIRCUIT | whether structure changes before any loss of response | structure and response of the same cones |
| C6-CIRCUIT | 1 | 0 0 0 1 0 0 0 0 | none | everything | cone current and ganglion output of the same retina |

INSUFFICIENT_DATA (no source, which is different from evidence against): C6-MET, C6-REDOX.

### K2: P23H mouse, 4 to 7 weeks

| Hypothesis | Origins | Levels (8 criteria) | Ranks above | Main doubt | Would invert the reading |
|---|---|---|---|---|---|
| C6-PHOTO | 1 | 1 0 0 1 1 1 0 0 | none | cone cluster defined by the same kind of genes | a cone response in the same mice |
| C6-MET | 1 | 1 0 0 1 1 1 0 0 | none | whether flux changes | a flux measure |
| C6-STRUCT | 1 | 2 0 1 1 2 0 0 0 | none | whether shorter segments respond less | structure and response of the same cones |
| C6-MEASURE | 2 | 2 1 0 1 1 0 0 1 | none | recovery of cones in the single-cell sample | counts independent of capture |

INSUFFICIENT_DATA (no source, which is different from evidence against): C6-CIRCUIT, C6-REDOX.

### K3: rd1 mouse, sorted cones, P21

| Hypothesis | Origins | Levels (8 criteria) | Ranks above | Main doubt | Would invert the reading |
|---|---|---|---|---|---|
| C6-PHOTO | 1 | 1 0 0 1 0 2 0 0 | none | strain | the same contrast against wild-type cones of the matching strain |
| C6-MEASURE | 1 | 2 1 0 1 2 2 1 1 | C6-PHOTO | strain against genotype | strain-matched wild-type cones |

INSUFFICIENT_DATA (no source, which is different from evidence against): C6-MET, C6-STRUCT, C6-CIRCUIT, C6-REDOX.

### K4: rd10 mouse, P42 to 9 weeks

| Hypothesis | Origins | Levels (8 criteria) | Ranks above | Main doubt | Would invert the reading |
|---|---|---|---|---|---|
| C6-STRUCT | 2 | 3 0 1 2 2 1 0 0 | C6-REDOX C6-CIRCUIT | whether loss of structure means loss of response | structure and response of the same cones |
| C6-REDOX | 1 | 1 0 0 1 1 0 0 0 | none | order of damage and loss | a damage marker before cone loss, with an energy measure |
| C6-CIRCUIT | 1 | 1 0 0 1 1 0 0 0 | none | the recorded response is not cone-isolated | cone current and ganglion output of the same retina |

INSUFFICIENT_DATA (no source, which is different from evidence against): C6-PHOTO, C6-MET, C6-MEASURE.

Strict rankings found: K1: C6-PHOTO above C6-CIRCUIT; K1: C6-MEASURE above C6-CIRCUIT; K1: C6-STRUCT above C6-CIRCUIT; K3: C6-MEASURE above C6-PHOTO; K4: C6-STRUCT above C6-REDOX C6-CIRCUIT. Everything else is tied or incomparable.
Rows: 24 (EVALUATED 13, INSUFFICIENT_DATA 11).
Full table with the favourable and the contrary evidence: `manifests/cycle6/products/O09/hypothesis_evidence.csv`.

## Table 2: measurements that would change a decision

Rule: Dominance first: a ranks above b only if it is at least as good on every criterion and better on one. The non-dominated set is the frontier. Three sets of weights are then shown (equal; access and cost doubled; separation doubled) to see whether the order changes. No budget, probability of success, power or money is stated.

| Id | Measurement | Pairs separated (F1 count) | Access | Independence | Relative cost | Queue | Dominated by | Result that would change the choice |
|---|---|---|---|---|---|---|---|---|
| M1 | libraries of GSE183206 before aggregation, and the selections repeated per library | 0 | 2 | 1 | 3 | IMMEDIATE_COMPUTATION | M10 | a contrast that vanishes when recovery per library is controlled |
| M2 | an rd10 P21 cohort with cone identity from a reporter, against wild type | 5 | 1 | 3 | 1 | FUTURE_COLLABORATION | none | no difference once identity does not use cascade genes |
| M3 | cone light response and Gnat2 RNA from the same unit | 9 | 0 | 3 | 0 | FUTURE_COLLABORATION | M6 M8 | a normal response where the RNA is lower |
| M4 | regional counts, tissue RNA and cell-resolved RNA from the same animals (contract of D02) | 5 | 0 | 3 | 0 | FUTURE_COLLABORATION | M2 M3 M5 M6 M7 M8 | the bulk difference fully accounted for by counts |
| M5 | a flux measure with cone counts in the same animals | 9 | 0 | 3 | 0 | FUTURE_COLLABORATION | M6 M8 | normal flux per cone while the response has fallen |
| M6 | outer segment structure and light response of the same cones | 11 | 0 | 3 | 0 | FUTURE_COLLABORATION | none | a preserved response at a matched loss of structure |
| M7 | a damage marker and an energy measure in the same animals over time | 9 | 0 | 3 | 0 | FUTURE_COLLABORATION | M6 M8 | damage before any fall of energy, or the reverse |
| M8 | cone current and ganglion cell output of the same retina | 11 | 0 | 3 | 0 | FUTURE_COLLABORATION | none | output that does not follow the current |
| M9 | wild-type sorted cones of the strain that carries rd1 | 0 | 1 | 2 | 1 | FUTURE_COLLABORATION | M2 | the rd1 difference disappears against matched wild type |
| M10 | the scan of Cycle 5 repeated with the design keys it did not read | 0 | 3 | 1 | 3 | IMMEDIATE_COMPUTATION | none | an eligible cohort appears |

Higher is better in every level column: access 3 is open now, and relative cost 3 is computation only.
Frontier (not dominated): M2, M6, M8, M10.

| Weights | Joint first place | Order |
|---|---|---|
| access and cost doubled | M10 | M10 M1 M2 M6 M8 M9 M3 M5 M7 M4 |
| equal | M10 | M10 M2 M1 M6 M8 M3 M5 M7 M4 M9 |
| separation doubled | M6, M8 | M6 M8 M3 M5 M7 M2 M10 M1 M4 M9 |

The first position changes with the weights: yes. Tied scores receive the same rank (standard competition ranking); joint winners are preserved rather than broken by identifier order. With access and cost counted, the cheap computational
items come first; with separation of hypotheses counted twice, the paired measurements that need a laboratory come first.
The count is 0 because the toy model has no axis for what this measurement resolves (recovery per library, strain, or whether a cohort exists). Its value is not captured by the count.

## The ten paths

| Path | Name | Status in this cycle | Queue | Decision | Excludes | Independence | Quality | Access | Time | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Paired animal measurements | PROPOSAL | FUTURE_COLLABORATION | 3 | 3 | 3 | 3 | 0 | 0 | 0 |
| 02 | Human organoids | PROPOSAL | FUTURE_COLLABORATION | 1 | 1 | 2 | 1 | 1 | 1 | 1 |
| 03 | Spatial information | PROPOSAL | FUTURE_COLLABORATION | 2 | 2 | 3 | 2 | 0 | 0 | 0 |
| 04 | RUSH2A | NOT_RUN in this cycle; the earlier contract is unchanged | FUTURE_COLLABORATION | 1 | 0 | 3 | 3 | 1 | 1 | 2 |
| 05 | Mueller glia and repositioning | BLOCKED_BY_ACCESS | FUTURE_COLLABORATION | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| 06 | Longitudinal follow-up | PARTLY_EXECUTED (mapping in front 6C) | IMMEDIATE_COMPUTATION | 2 | 1 | 2 | 1 | 3 | 3 | 3 |
| 07 | Public databases | EXECUTED | IMMEDIATE_COMPUTATION | 2 | 1 | 1 | 1 | 3 | 3 | 3 |
| 08 | Future clinical cohort | PROPOSAL | FUTURE_COLLABORATION | 1 | 1 | 3 | 2 | 0 | 0 | 0 |
| 09 | Circuit and integration | PROPOSAL | FUTURE_COLLABORATION | 1 | 1 | 3 | 2 | 1 | 2 | 2 |
| 10 | Genetic modifiers | PROPOSAL | IMMEDIATE_COMPUTATION | 1 | 1 | 2 | 1 | 3 | 2 | 3 |

Frontier: 01, 04, 06, 09.

| Weights | Order of the paths |
|---|---|
| access, time and cost doubled | 06 07 10 09 04 01 05 02 03 08 |
| equal | 06 07 10 01 09 04 03 02 05 08 |
| scientific value doubled | 01 06 07 10 09 03 04 02 05 08 |

The first path changes with the weights: yes.
Queue for immediate computation: 06, 07, 10. Queue for future collaboration: 01, 02, 03, 04, 05, 08, 09.
Each sheet (question, earlier result, resource, missing data, what it can tell apart, feasibility, dependencies, decision, reason to stop) is in
`manifests/cycle6/strategy/paths.json`.

## One conditional decision for each hypothesis

| Hypothesis | Conditional decision |
|---|---|
| C6-MET | If counts and a flux measure from the same animals become available, test the prediction on them; until then the hypothesis is kept and not ranked. |
| C6-PHOTO | If a cohort gives cone identity by a measure that is not an outcome gene, repeat the contrast there; if it also gives a light response, test the link. Without either, no functional claim is made. |
| C6-STRUCT | If structure and response are reported for the same region, place the model in the frame of O07; otherwise the cell stays NOT_EVALUABLE. |
| C6-CIRCUIT | If recordings of cones and of ganglion cells from the same retinas are found, compare them; a whole-retina response alone decides nothing here. |
| C6-MEASURE | If libraries before aggregation and the mapping of barcodes become available (contract of G4), rerun the selections per library; if not, every RNA reading stays exploratory. |
| C6-REDOX | If a time course with a damage marker and an energy measure in the same animals is found, read the order; a single age decides nothing. |

## Limits

- Levels are judgments written with their basis; another reader may set them differently, which is why the components are stored.
- No budget, probability of success, power or amount of money is stated anywhere.
- No ranking is given across contexts: the outcomes are not comparable between models and stages.
