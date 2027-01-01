# C6-ATLAS/1: atlas of cone states, order of events (O03) and recovery windows (O05)

State: VERIFIED. Plan: `manifests/cycle6/plans/C6-ATLAS-1.json`, written before any event, relation, edge or window was computed.
Grade: Descriptive. Author statements keep the status they have in C5-MEASURES/3 (read, not reanalysed). Project rows are F2 and keep their recorded verdicts. The atlas adds no evidence grade.

## What the atlas holds

93 lines: 87 statements of authors from seven open-access papers (C5-MEASURES/3, frozen, not changed) and
6 numbers computed by this project, kept in separate rows. Table: `manifests/cycle6/products/atlas/observations.csv`.

| Kind of value | Lines | Meaning |
|---|---|---|
| ZERO | 0 | a measured zero |
| MEASURED | 27 | the line gives a result |
| QUALITATIVE | 2 | observed and reported without a number |
| NOT_MEASURED | 12 | the source says it has none, or the text has none |
| UNKNOWN | 6 | not stated on the line or not extracted |
| NOT_APPLICABLE | 46 | a design or method line |

State axes can coexist; no sequence is imposed. Lines by axis: cell body integrity 8, design (no state) 38, identity 2, native cone current 1, outer segment 5, post-synaptic response 3, relative expression 8, stress 1, tissue, not cone-specific 27.
Axes with no observed line in any model: absolute abundance, behaviour, device support, final fate, metabolism, native cone current, post-synaptic response, protein activity.

These counts describe the sources of this atlas only. The Observatory audit of an earlier cycle (`docs/discovery/observatory/audit/Evidence.csv`, 40 rows) was checked for shared
sources and is not merged; its row RESIDUAL (PMID 36977418) records light responses of degenerating rd10 cones. Merging it needs a new plan.

Sources: 7 papers. Also in the source index of the Observatory: 35413909.
Also confirmed in PubMed by C6-NOVELTY/1: 27551484, 35413909, 41595581. Each paper and each deposited series counts once. A press report, a preprint and the final article are one origin, and a second analysis of a series is not a replication.

## Relations between lines

| Relation | Pairs |
|---|---|
| CROSS_STUDY | 112 |
| INDEPENDENT_VERIFIED | 0 |
| OVERLAP_POSSIBLE | 0 |
| PAIRED_EYES | 0 |
| SAME_ANIMAL_OTHER_REGION | 0 |
| SAME_COHORT | 8 |
| SAME_UNIT | 3 |
| UNKNOWN | 32 |

155 pairs inside one model, `manifests/cycle6/products/atlas/relations.csv`. No pair is `INDEPENDENT_VERIFIED`: that label needs a recorded
proof that animals, laboratory and data are separate, and none was found. Studies are not joined by genotype, age or shared authors.

| Pair | Relation | Why it matters |
|---|---|---|
| KAR-04 / KAR-06 | SAME_COHORT | The tomography was taken in other animals and does not pair with the four libraries. |
| KAR-06 / MUR-05 | CROSS_STUDY | A bridge between studies. The PNA label marks segments and does not necessarily count cell bodies. |
| KAR-06 / C6-P02 | SAME_UNIT | The author statement and the project recalculation read the same four libraries: one origin. |
| MUR-05 / C6-P02 | CROSS_STUDY | A bridge between studies: the count and the RNA come from different animals in different laboratories. |
| C6-P02 / C6-P03 | SAME_UNIT | A second analysis of the same series does not multiply the sample of D03. |

The reuse of the rd10 single-cell series by another analysis is recorded at `docs/discovery/observatory/REVIEW.md:165`.

## What is not found measured together

For each model and each pair of cone axes, the closest documented link between two observed lines:
CROSS_STUDY 1, NEVER_MEASURED 80, SAME_COHORT 1, UNKNOWN 8 (of 90 pairs).
Pairs documented as measured in the same animal or the same cell: 0.

| Model | Axis | Axis | Closest link | Basis |
|---|---|---|---|---|
| P23H | outer segment | relative expression | UNKNOWN | closest link between any two observed lines of the two axes |
| organoid_no_disease | cell body integrity | outer segment | UNKNOWN | closest link between any two observed lines of the two axes |
| organoid_no_disease | cell body integrity | relative expression | UNKNOWN | closest link between any two observed lines of the two axes |
| organoid_no_disease | outer segment | relative expression | UNKNOWN | closest link between any two observed lines of the two axes |
| rd10 | cell body integrity | outer segment | SAME_COHORT | closest link between any two observed lines of the two axes |
| rd10 | cell body integrity | stress | UNKNOWN | closest link between any two observed lines of the two axes |
| rd10 | cell body integrity | relative expression | UNKNOWN | closest link between any two observed lines of the two axes |
| rd10 | outer segment | stress | UNKNOWN | closest link between any two observed lines of the two axes |
| rd10 | outer segment | relative expression | UNKNOWN | closest link between any two observed lines of the two axes |
| rd10 | stress | relative expression | CROSS_STUDY | closest link between any two observed lines of the two axes |

Every other pair carries the token `NEVER_MEASURED`: at least one of the two axes has no observed line in that model among the sources read. The token does not say that nobody measured it
(`manifests/cycle6/products/atlas/never_measured_together.csv`; cells by state, model, stage and scale in `state_matrix.csv`).

## Situations

| Situation | In the atlas | Lines |
|---|---|---|
| function preserved | NOT_OBSERVED_IN_THE_ATLAS | none |
| stress with residual function | NOT_OBSERVED_IN_THE_ATLAS | none |
| molecular change without a measured function | OBSERVED | P23H: TOM-06 TOM-07; rd1: C6-P01; rd10: KAR-06 C6-P02 |
| dysfunction with demonstrated viability | NOT_OBSERVED_IN_THE_ATLAS | none |
| cell present without a detectable response | NOT_OBSERVED_IN_THE_ATLAS | none |
| recovery observed | NOT_OBSERVED_IN_THE_ATLAS | none |
| fewer labelled cells (the loss of a label is not classed as death) | OBSERVED | MUR-06 |
| loss confirmed by a count of cell bodies | NOT_OBSERVED_IN_THE_ATLAS | none |

## Reversibility scale

| Level | Meaning | Lines |
|---|---|---|
| R0 | no temporal or functional datum sufficient | 28 |
| R1 | structure and function dissociated in a cross-section: a cone structure line and a cone function line from the same source and stage | 0 |
| R2 | functional change followed in the same regional unit or animal, cellular attribution uncertain | 0 |
| R3 | native recovery documented in the same tracked viable cell, with identity, initial condition, comparator, error and time | 0 |
| R_UNKNOWN | information insufficient or incompatible, for instance no stage or a title only | 19 |

A description of the temporal link. It is not F1 to F4 and not a clinical probability. No line reaches R1: no source gives a cone structure line and a cone function line at the same stage.

## O03: order of events

Vocabulary: rod loss, substrate change, oxidative stress, inflammation, molecular expression change, cone current reduction, segment change, circuit response decrease, cell loss. Added for these sources: photoreceptor layer thinning (rods and cones together); cone ultrastructure damage; captured cone share change (organoids).
For each event and source: the last age reported without the change and the first age reported with it. No earlier age sampled: LEFT_CENSORED. Never seen up to the last age: RIGHT_CENSORED. No line at all: NOT_MEASURED. A BEFORE B only if the first age with A is at most the last age without B, both known and on the same clock in the same model. Otherwise ORDER_INDETERMINATE. No order is imposed in advance.

| Id | Model | Event | Last age without | First age with | Censoring | Lines | Basis |
|---|---|---|---|---|---|---|---|
| EV01 | rd10 | rod loss | none | 28 | LEFT_CENSORED | MUR-12 | a summary sentence of the authors, not a measure of that paper |
| EV02 | rd10 | photoreceptor layer thinning | none | 63 | LEFT_CENSORED | ROS-08 | thickness at 9 weeks against 3 weeks in rd10; the sentence gives no wild-type value |
| EV03 | rd10 | rod loss | none | 35 | LEFT_CENSORED | ROS-10 ROS-11 | one row of somata at 5 weeks in the results, two layers for the same age in another line of the same source (kept as stated) |
| EV04 | rd10 | molecular expression change | none | 21 | LEFT_CENSORED | KAR-06 | one age sampled |
| EV05 | rd10 | segment change | none | 21 | LEFT_CENSORED | MUR-07 | inner segment wider at the first age examined |
| EV06 | rd10 | segment change | none | 59 | LEFT_CENSORED | KAR-09 | cones without outer segments, reported without a count |
| EV07 | rd10 | cone ultrastructure damage | none | 42 | LEFT_CENSORED | MUR-10 | electron microscopy at one age only |
| EV08 | rd10 | cell loss | 21 | 42 | INTERVAL | MUR-05 MUR-06 | density of labelled cones called comparable at the first age, without an equivalence test, and decreased at the second |
| EV09 | rd10 | circuit response decrease | 21 | 35 | INTERVAL | ROS-06 | whole-retina flash response, not isolated from cones; 'older' is read as the next age examined |
| EV10 | P23H | photoreceptor layer thinning | none | 28 | LEFT_CENSORED | TOM-03 | one age; rods and cones together |
| EV11 | P23H | segment change | none | 28 | LEFT_CENSORED | TOM-05 | stated without n or a measurement |
| EV12 | P23H | molecular expression change | none | 49 | LEFT_CENSORED | TOM-06 | one age sampled |
| EV13 | PRPF31_organoid | captured cone share change | none | 85 | LEFT_CENSORED | BEL-04 BEL-05 | higher at day 85 and lower at day 285, one pooled library per condition: opposite signs, kept as stated |

Ages are days of each model's own clock (postnatal days for mice, days of differentiation for organoids). Every event is cross-sectional:
units followed over time: 0.

Not measured: rd10 cone current reduction (ROS-16, KAR-11, MUR-14: no response isolated from cones, no electroretinogram); rd10 inflammation (no line); rd10 oxidative stress (no line); rd10 substrate change (no line); P23H cell loss (TOM-09: no cone count); P23H circuit response decrease (no line); P23H cone current reduction (TOM-08: no electroretinogram); P23H inflammation (no line); P23H oxidative stress (no line); P23H rod loss (no count; layer thickness only); P23H substrate change (TOM-07 is a transcript, not a flux); PRPF31_organoid cell loss (no line); PRPF31_organoid cone current reduction (BEL-08: photoreceptor activity not evaluated); PRPF31_organoid segment change (no line).

### Edges

37 pairs of events: BEFORE 4, ORDER_INDETERMINATE 33.
`BEFORE` by level: between age groups 1, between studies 3, same animal 0, same cone 0, same retina 0.

| Model | First | Second | Level | Lines | Basis |
|---|---|---|---|---|---|
| rd10 | molecular expression change | cell loss | between studies | KAR-06 -> MUR-05 MUR-06 | MOLECULAR_EXPRESSION_CHANGE is reported at day 21, an age at which CELL_LOSS is reported unchanged (day 21) |
| rd10 | molecular expression change | circuit response decrease | between studies | KAR-06 -> ROS-06 | MOLECULAR_EXPRESSION_CHANGE is reported at day 21, an age at which CIRCUIT_RESPONSE_DECREASE is reported unchanged (day 21) |
| rd10 | segment change | cell loss | between age groups | MUR-07 -> MUR-05 MUR-06 | SEGMENT_CHANGE is reported at day 21, an age at which CELL_LOSS is reported unchanged (day 21) |
| rd10 | segment change | circuit response decrease | between studies | MUR-07 -> ROS-06 | SEGMENT_CHANGE is reported at day 21, an age at which CIRCUIT_RESPONSE_DECREASE is reported unchanged (day 21) |

Each `BEFORE` is an order of first detections in different animals. It is not an order inside one cone, one retina or one animal, and it is not a cause.
Two of the four rest on a density of labelled cones called comparable without an equivalence test, and two on a whole-retina response that is not isolated from cones.
First detection is not biological onset. Different ages in different animals are cross-sections. Postnatal days of rd1 and rd10 are not aligned, organoid days are another clock, and no animal age is converted to human time. A coincident peak shows no colocalisation, precedence or cause.

**P23H**: 3 events seen, 0 ordered pairs, 3 pairs of indeterminate order. All links indirect: yes.

```mermaid
flowchart LR
  MOLECULAR_EXPRESSION_CHANGE["molecular expression change"]
  PHOTORECEPTOR_LAYER_THINNING["photoreceptor layer thinning"]
  SEGMENT_CHANGE["segment change"]
```

**PRPF31_organoid**: 1 events seen, 0 ordered pairs, 0 pairs of indeterminate order. All links indirect: yes.

```mermaid
flowchart LR
  CAPTURED_CONE_SHARE_CHANGE["captured cone share change"]
```

**rd10**: 7 events seen, 4 ordered pairs, 19 pairs of indeterminate order. All links indirect: yes.

```mermaid
flowchart LR
  CELL_LOSS["cell loss"]
  CIRCUIT_RESPONSE_DECREASE["circuit response decrease"]
  CONE_ULTRASTRUCTURE_DAMAGE["cone ultrastructure damage"]
  MOLECULAR_EXPRESSION_CHANGE["molecular expression change"]
  PHOTORECEPTOR_LAYER_THINNING["photoreceptor layer thinning"]
  ROD_LOSS["rod loss"]
  SEGMENT_CHANGE["segment change"]
  MOLECULAR_EXPRESSION_CHANGE -->|between studies| CELL_LOSS
  MOLECULAR_EXPRESSION_CHANGE -->|between studies| CIRCUIT_RESPONSE_DECREASE
  SEGMENT_CHANGE -->|between age groups| CELL_LOSS
  SEGMENT_CHANGE -->|between studies| CIRCUIT_RESPONSE_DECREASE
```

Full tables: `manifests/cycle6/products/O03/events.csv`, `temporal_edges.csv`, `precedence_graph.json`.

## O05: recovery windows

| Model | Ages with a cone observation | Last observation of viability | Function | Recovery line | Window | Missing link |
|---|---|---|---|---|---|---|
| rd10 | 21 42 59 | cones present at day 59, without outer segments and without a count; labelled cones fewer at day 42 | whole-retina flash response abolished at later ages; no response isolated from cones | NO_LINE_OF_RECOVERY | WINDOW_NOT_ESTIMABLE | a cone response measured in the same unit before and after a change |
| P23H | 28 49 | cone cells captured at day 49; no cone count in the text | no electroretinogram in the text | NO_LINE_OF_RECOVERY | WINDOW_NOT_ESTIMABLE | any functional measure of cones |
| rd1 | 21 | 1,000 cones sorted per retina at day 21 | no light response in the same retinas | NO_LINE_OF_RECOVERY | WINDOW_NOT_ESTIMABLE | any functional measure, and a wild type of the matching strain |
| PRPF31_organoid | 85 285 | cells classed as cones captured at days 85 and 285, one pooled library per condition | photoreceptor activity not evaluated, as the authors state | NO_LINE_OF_RECOVERY | WINDOW_NOT_ESTIMABLE | a measure of photoreceptor activity, replicated lines and an isogenic control |
| PRPF31_organoid_AAV | none | no cone-specific result; the authors state that lost cells are not recovered | spiking of ganglion cells under pulsed light, not extracted | NO_LINE_OF_RECOVERY | WINDOW_NOT_ESTIMABLE | the state of photoreceptors before delivery: reversal and prevention cannot be told apart |

A recovery needs an earlier worsening and a later improvement in the stated unit. Without the earlier measure the line is described as residual function, observed gain or preservation. Without suitable data the window is WINDOW_NOT_ESTIMABLE and the missing link is named. A limit of observation, a candidate window and a biological threshold of irreversibility are kept apart.
No model has a line of recovery among the sources read, so no first or last stage with recovery can be stated and every window is `WINDOW_NOT_ESTIMABLE`.
This is absence of follow-up or of measurement. It is not evidence that recovery is impossible.

| Kind | What it would need | Lines in the atlas |
|---|---|---|
| preservation by a change in the rate of loss | a slope that differs over time in the same unit | 0 |
| partial recovery by an initial gain | a gain at the start with the same later rate of loss | 0 |
| sustained recovery | an earlier worsening, a later improvement and its persistence in the same unit | 0 |
| replacement of cells | new cells in place of lost ones; not a recovery of the survivors | 0 |
| compensation by the circuit | a change downstream with the cone current unchanged | 0 |
| assisted vision | a response with a device or a vector; it does not establish restoration of the native cone current | 0 |

Records named elsewhere in this cycle and not extracted here: PMID 36977418, Cones and cone pathways remain functional in advanced retinal degeneration.; PMID 42842903, Optogenetic Therapy for Restoring Aspects of Visual Function.; PMID 28712537, Efficacy and safety of voretigene neparvovec (AAV2-hRPE65v2) in patients with RPE65-mediated inherited retinal dystrophy: a randomised, controlled, open-label, phase 3 trial.
(title confirmed in PubMed by C6-NOVELTY/1; content not extracted; no line of the atlas).

## Cone profile sheets for the Explorer

| Sheet | Experiments | Composite | Missing |
|---|---|---|---|
| P23H, week 7 | 1 | no | recovery |
| rd1 sorted cones, day 21 | 1 | no | cell body integrity, outer segment, metabolism, function, recovery |
| rd10, day 21 | 3 | yes | metabolism, recovery |
| rd10, day 42 | 2 | yes | GNAT2, metabolism, recovery |

A composite sheet carries this warning: "A composite sheet. Its lines come from different experiments and animals. It is not the observed trajectory of one cell."
File: `manifests/cycle6/products/atlas/cone_profiles.json`.

## The expectation written in the plan

The claim table was read for structure. Its stage and linkage columns suggest that every age group is a different set of animals and that no line follows one animal or one cone. If so, SAME_CONE, SAME_RETINA and SAME_ANIMAL precedence, R2, R3 and every recovery window are expected to be empty, and that emptiness is the result to report. Held: yes.

## Limits

- The atlas reads seven papers and the open data of this repository. It is not a survey of the field.
- Sex, region, technical replicates and uncertainty were not extracted by Cycle 5 and are marked `UNKNOWN`, not zero.
- Events were read from the claim lines by hand; each cites its lines, and a test checks that every age appears in the cited line.
- Nothing here is a statement about patients. Animal ages are not converted to human time.
