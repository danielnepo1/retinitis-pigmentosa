# C6-MODELS/1: rival hypotheses and what would tell them apart

Hypotheses may hold together. No share of the cause is given to any of them: nothing in the open data identifies one. A map of hypotheses. It adds no evidence grade. Each source keeps the grade and the reading extent stated beside it.
Files: `manifests/cycle6/models/hypotheses.json`, `manifests/cycle6/products/O07/identifiability.csv`,
`manifests/cycle6/products/O07/survival_function.json`, `manifests/cycle6/products/O06/mechanism_profiles.csv`.

Reading extent of a source: `CLAIM`: a statement of the authors extracted in C5-MEASURES/3, cited by its identifier; `TITLE`: only the title of the confirmed PubMed record was read; `FULL_TEXT_TERMS`: the open-access text was searched for terms and the sentences around them were read; `RECORD`: a result on record in this repository.

## Assumed links

| From | To | Hypothesis | Status |
|---|---|---|---|
| loss of rods | less support of cone glucose use | C6-MET | assumed |
| less support of cone glucose use | lower energy state of cones | C6-MET | assumed |
| lower energy state of cones | lower native current | C6-MET | assumed |
| lower cascade amount or activity | lower native current | C6-PHOTO | assumed |
| loss of the outer segment | lower native current | C6-STRUCT | assumed |
| change of transmission after the cone | lower neural output | C6-CIRCUIT | assumed |
| loss of rods | oxidative and inflammatory injury | C6-REDOX | assumed |
| oxidative and inflammatory injury | loss of cones | C6-REDOX | assumed |
| selection, capture and normalisation | apparent change of cone RNA | C6-MEASURE | shown possible on synthetic tables (F1); reference dependence observed in the open bulk data (F2 exploratory) |

## C6-MET

After rods are lost, cones receive or use less glucose and lactate, and their function and survival fall for lack of energy.

| Field | Content |
|---|---|
| Support | PMID 25957687 (TITLE): rod-derived cone viability factor promotes cone survival by stimulating aerobic glycolysis<br>PMID 33847261 (TITLE): a gene delivered to cones prolongs cone survival and vision in mouse models<br>PMID 39932789 (TITLE): a change in rods modulates glycolysis of the pigment epithelium and improves a preclinical model<br>PMID 41769936 (TITLE): combined expression of the two products of the viability factor gene is studied as a treatment<br>TOM-07 (CLAIM): Pkm transcript lower in the cone cluster of P23H mice at 7 weeks |
| Contrary evidence and limits | RNA of an enzyme is not flux.<br>Total NXNL1 RNA does not separate the two isoforms.<br>No result of this repository bears on uptake, carbon incorporation or energy state. |
| Not observed | glucose uptake, carbon incorporation, lactate, energy state, the two isoforms of the viability factor, association of BSG1 and GLUT1, transport by the pigment epithelium |
| Measurement that cannot be done without | A flux measure in the outer retina or in cones, with cone counts in the same animals. |
| Result that would weaken it | Normal uptake and incorporation per cone at a stage where the cone light response has already fallen. |
| Result that would decide nothing | A lower concentration without flux, or a lower transcript of a glycolytic enzyme. |
| Where it has been looked at | The four papers concern mouse or preclinical models, by their titles. Nothing is stated here about people. |
| May hold together with | C6-REDOX, C6-STRUCT, C6-PHOTO |
| Conditional decision | If counts and a flux measure from the same animals become available, test the prediction on them; until then the hypothesis is kept and not ranked. |

## C6-PHOTO

In cones that are still alive, the amount or the activity of the phototransduction cascade falls, and the light response with it.

| Field | Content |
|---|---|
| Support | KAR-06 (CLAIM): phototransduction transcripts, Gnat2 among them, lower in rd10 cone cells at P21<br>TOM-06 (CLAIM): phototransduction and segment genes lower in the cone cluster of P23H mice at 7 weeks<br>D03-E4 (RECORD): the contrast of Gnat2 against Cnga3 and Pde6c is below zero in 8 of 8 selections of the same 4 mice (F2)<br>C6-SIGNALS/1 (RECORD): Gnat2 lower in 8 of 10 open contexts (F2 exploratory) |
| Contrary evidence and limits | D01 is REFUTED for the comparison it tested.<br>Pde6c moves in opposite directions across contexts (C6-SIGNALS/1).<br>In sorted cones genotype and strain change together (C6-INFLUENCE/1).<br>PMID 36977418 (FULL_TEXT_TERMS): degenerating cones keep working cyclic-nucleotide-gated channels and still respond to light. A lower RNA does not establish a lost response.<br>Most of the change between bulk readings comes from the reference (C6-PANEL/1). |
| Not observed | absolute GNAT2 protein, transducin activity, the native light response of the same cones |
| Measurement that cannot be done without | A cone light response or transducin activity, and Gnat2 RNA, from the same unit. |
| Result that would weaken it | A normal activity or response where the RNA is lower. |
| Result that would decide nothing | A lower relative RNA in cells that were selected with genes of the same cascade. |
| Where it has been looked at | RNA in rd10 and P23H mice. No human data. The Observatory entry H2, that early function and late survival may have different limits, is kept as two outcomes (see the frame of O07). |
| May hold together with | C6-MET, C6-STRUCT, C6-MEASURE |
| Conditional decision | If a cohort gives cone identity by a measure that is not an outcome gene, repeat the contrast there; if it also gives a light response, test the link. Without either, no functional claim is made. |

## C6-STRUCT

The cell body stays alive while the outer segment and its renewal are lost; sensitivity falls with structure, not with cell number.

| Field | Content |
|---|---|
| Support | TOM-05 (CLAIM): cone inner and outer segments shorter in P23H mice at 4 and 7 weeks<br>KAR-09 (CLAIM): cones without outer segments in rd10 at P59, not given as a number<br>MUR-07 (CLAIM): cone inner segment wider in rd10 at P21 and more at P42<br>MUR-10 (CLAIM): swollen cytoplasm and disrupted structure of cones in rd10 at P42 |
| Contrary evidence and limits | PMID 36977418 (FULL_TEXT_TERMS): cones that lost outer segment discs and pedicles still gave light responses. Loss of structure is not loss of response.<br>The number of discs is not their rate of renewal; traffic of rhodopsin is not signalling (P1 and P2 of this repository are cited by name only and were not re-read). |
| Not observed | rate of disc renewal, cone density by region, tomography and sensitivity in the same eye |
| Measurement that cannot be done without | Structure and light response of the same cones or the same region. |
| Result that would weaken it | A preserved response at a matched loss of the outer segment, in more than one model. |
| Result that would decide nothing | A thinner layer that holds rods and cones together. |
| Where it has been looked at | rd10 and P23H mice. Layer thickness in ROS-08 mixes rods and cones. |
| May hold together with | C6-MET, C6-PHOTO, C6-REDOX |
| Conditional decision | If structure and response are reported for the same region, place the model in the frame of O07; otherwise the cell stays NOT_EVALUABLE. |

## C6-CIRCUIT

Cones respond, and what changes is transmission, noise or the reading of their signal by the inner retina and beyond.

| Field | Content |
|---|---|
| Support | ROS-06 (CLAIM): the full-field flash response of the whole rd10 retina is abolished at later ages; it is not a response isolated from cones (ROS-16) |
| Contrary evidence and limits | PMID 36977418 (TITLE and FULL_TEXT_TERMS): cones and cone pathways remain functional in advanced degeneration in the model studied.<br>PMID 42842903 (TITLE): vision restored through an assisted route is a different outcome from native cone function (H10 against H09 of this repository, cited by name only). |
| Not observed | synaptic transmission, ganglion cell responses to cone-driven light, perception, dependence on assistance |
| Measurement that cannot be done without | Cone current and the output of the circuit, in the same preparation. |
| Result that would weaken it | An output that follows the cone current in proportion at every stage. |
| Result that would decide nothing | A whole-retina response without a cone-isolating protocol. |
| Where it has been looked at | One mouse time course for the whole-retina response. Nothing extracted for people. |
| May hold together with | C6-PHOTO, C6-STRUCT |
| Conditional decision | If recordings of cones and of ganglion cells from the same retinas are found, compare them; a whole-retina response alone decides nothing here. |

## C6-MEASURE

Part or all of the apparent change of cone RNA comes from which cells are recovered and called cones, from ambient RNA and doublets, from the fall of identity markers, and from the reference used to normalise.

| Field | Content |
|---|---|
| Support | C6-PANEL/1 (RECORD): the reference step is the larger one in 6 of 7 bulk contrasts (F2 exploratory)<br>C6-SIGNALS/1 (RECORD): the two identity genes disagree in 7 of 9 contexts (F2 exploratory)<br>C5-WITHIN/1 (RECORD): the within-cone reading was INFEASIBLE<br>C6-INFLUENCE/1 (RECORD): the sign of the sorted-cone panel depends on the genes kept (F2 exploratory)<br>C6-MODELS/1 (RECORD): two synthetic scenarios with opposite truths give the same tables (F1) |
| Contrary evidence and limits | The contrast of D03-E4 keeps its sign across eight selections, but these are the same four mice.<br>It is a rival explanation of the measurements. It says nothing about the disease. |
| Not observed | recovery of each cell class, counts that do not depend on capture, libraries before aggregation |
| Measurement that cannot be done without | Cone identity by a measure that is not an outcome gene, and counts that do not depend on capture. |
| Result that would weaken it | The same difference in cones identified without any gene of the cascade, with equal recovery in the two groups. |
| Result that would decide nothing | Agreement between two analyses of the same cells. |
| Where it has been looked at | Every RNA result of this repository. |
| May hold together with | C6-MET, C6-PHOTO, C6-STRUCT, C6-CIRCUIT, C6-REDOX |
| Conditional decision | If libraries before aggregation and the mapping of barcodes become available (contract of G4), rerun the selections per library; if not, every RNA reading stays exploratory. |

## C6-REDOX

After rods are lost, relative excess or lack of oxygen, oxidative stress and the response of glia and microglia injure cones.

| Field | Content |
|---|---|
| Support | PMID 27551484 (TITLE): necrotic enlargement of cone cells and release of a damage signal in a model of retinitis pigmentosa<br>MUR-10 (CLAIM): swollen cytoplasm and disrupted structure of cones in rd10 at P42 |
| Contrary evidence and limits | A damage marker can follow any of the other mechanisms.<br>The Observatory entries H02, H03, H06, H07 and H08 are the ones this hypothesis gathers, by the mandate; they were not re-read in this block.<br>No result of this repository measures oxygen, oxidative damage or microglia. |
| Not observed | oxygen tension, oxidative damage in cones, state of microglia and glia, clearance |
| Measurement that cannot be done without | A direct damage marker and an energy measure in the same animals at more than one time: the order would separate lack of energy from injury. |
| Result that would weaken it | Cone loss at the usual rate with the damage marker absent. |
| Result that would decide nothing | A damage marker at one late age. |
| Where it has been looked at | One mouse model, by a title and two extracted claims. |
| May hold together with | C6-MET, C6-STRUCT |
| Conditional decision | If a time course with a damage marker and an energy measure in the same animals is found, read the order; a single age decides nothing. |

## Pairs of mechanisms (O07, F1)

Each hypothesis is a set of sign patterns: mandatory effects, and optional secondary effects that may or may not occur. Two hypotheses are separated by a set of axes when their pattern sets, restricted to those axes, share no pattern. DISTINGUISHABLE_UNDER_ASSUMPTIONS: separated with every optional effect allowed. INCONCLUSIVE_BY_UNCERTAINTY: separated only when optional effects are excluded. INDISTINGUISHABLE_IN_MODEL: not separated even then. The same test on the open-data axes gives the column for the observed data.

The sign patterns are assumptions of a toy model written from the descriptions of the hypotheses. They are not measurements. Axes: `Vr`: apparent cone number from RNA markers; `Pr`: cascade transcript level per cone-assigned signal; `V`: count of cone somata against the original cohort; `E`: energy state; `P`: protein amount or activity of the cascade; `I`: native light-evoked current per cone; `O`: neural output; `S`: outer segment structure; `D`: direct marker of oxidative damage or inflammation; `T`: order in time of the fall of E and of P in the same unit.
The open data of this repository hold only `Vr` and `Pr`.

| Pair | In the model | In the open data | Smallest separating set | One isolated measure is enough | What could still fail in real data |
|---|---|---|---|---|---|
| C6-MET / C6-PHOTO | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | T | False | T: needs both quantities in the same unit at more than one time; ages of different animals do not give an order within a cell |
| C6-MET / C6-STRUCT | INCONCLUSIVE_BY_UNCERTAINTY | INDISTINGUISHABLE_IN_OBSERVED_DATA | E | True | E: a concentration is not a flux |
| C6-MET / C6-CIRCUIT | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | E | True | E: a concentration is not a flux |
| C6-MET / C6-MEASURE | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | E | True | E: a concentration is not a flux |
| C6-MET / C6-REDOX | INCONCLUSIVE_BY_UNCERTAINTY | INDISTINGUISHABLE_IN_OBSERVED_DATA | V | True | V: a count needs a label that does not fade with the disease and a stated region |
| C6-PHOTO / C6-STRUCT | INCONCLUSIVE_BY_UNCERTAINTY | INDISTINGUISHABLE_IN_OBSERVED_DATA | P | True | P: protein amount is not activity, and activity in a lysate is not activity in the cell |
| C6-PHOTO / C6-CIRCUIT | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | P | True | P: protein amount is not activity, and activity in a lysate is not activity in the cell |
| C6-PHOTO / C6-MEASURE | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | P | True | P: protein amount is not activity, and activity in a lysate is not activity in the cell |
| C6-PHOTO / C6-REDOX | INCONCLUSIVE_BY_UNCERTAINTY | INDISTINGUISHABLE_IN_OBSERVED_DATA | V | True | V: a count needs a label that does not fade with the disease and a stated region |
| C6-STRUCT / C6-CIRCUIT | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | I | True | I: recordings are made from cones that survived and could be reached |
| C6-STRUCT / C6-MEASURE | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | I | True | I: recordings are made from cones that survived and could be reached |
| C6-STRUCT / C6-REDOX | INCONCLUSIVE_BY_UNCERTAINTY | INDISTINGUISHABLE_IN_OBSERVED_DATA | V | True | V: a count needs a label that does not fade with the disease and a stated region |
| C6-CIRCUIT / C6-MEASURE | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | O | True | O: output depends on adaptation, on remodelling and on the stimulus |
| C6-CIRCUIT / C6-REDOX | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | V | True | V: a count needs a label that does not fade with the disease and a stated region |
| C6-MEASURE / C6-REDOX | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | V | True | V: a count needs a label that does not fade with the disease and a stated region |
| composition only / composition and levels (O04) | DISTINGUISHABLE_UNDER_ASSUMPTIONS | INDISTINGUISHABLE_IN_OBSERVED_DATA | mean + profile of each subtype | False | With subtype profiles, a change of the tissue and a change of capture remain the same table. |

Counts: DISTINGUISHABLE_UNDER_ASSUMPTIONS: 11; INCONCLUSIVE_BY_UNCERTAINTY: 5. In the open data: INDISTINGUISHABLE_IN_OBSERVED_DATA: 16.
Pairs that no single isolated measure separates: C6-MET | C6-PHOTO; composition only | composition and levels (O04).
D is an optional secondary effect of c6-photo and c6-struct as well; made after the first table was seen, so post hoc (first table: 13 DISTINGUISHABLE_UNDER_ASSUMPTIONS and 3 INCONCLUSIVE_BY_UNCERTAINTY of 16 pairs).

## Survival and function are two outcomes (O07, F1)

Denominators. Survival: cones alive divided by the cones of the original cohort, not by the cones found at the time of the measure. Function: response per remaining cone divided by the response of a reference cone. Preserved means at least 4/5 of the reference; the line is arbitrary.
Assumptions of the toy model: every cone of a condition has the same response; the output depends only on the summed current; no link is assumed between survival and response.

| Condition | Cohort count | Response per remaining cone | Summed current | Output, linear | Output, saturating | Cell of the frame |
|---|---|---|---|---|---|---|
| reference | 1 | 1 | 1 | 1 | 1 | SURVIVAL_PRESERVED+FUNCTION_PRESERVED |
| survival only | 1/2 | 1 | 1/2 | 1/2 | 11/12 | SURVIVAL_REDUCED+FUNCTION_PRESERVED |
| response only | 1 | 1/2 | 1/2 | 1/2 | 11/12 | SURVIVAL_PRESERVED+FUNCTION_REDUCED |
| both | 1/2 | 1/2 | 1/4 | 1/4 | 11/14 | SURVIVAL_REDUCED+FUNCTION_REDUCED |

From the output alone: survival only and response only give the same output, 1/2: the output cannot tell them apart. Losses of output: 1/2 and 1/2 alone, 3/4 together; the sum of the two would be 1. With a saturating output:
losses of output: 1/12 each alone, 3/14 together; the sum of the two would be 1/6. The two changes do not add in either model. No synergy and no benefit is implied: this is arithmetic of a toy model.

When the assumptions are relaxed:

| Counterexample | Setup | Cohort count | Response per remaining cone | Summed current | What it shows |
|---|---|---|---|---|---|
| selective loss among unequal cones | half of the cones respond at 3/2 and half at 1/2; the weak half dies | 1/2 | 3/2 | 3/4 | the response per remaining cone rises by selection while the cohort lost half of its cells |
| rescued cones that do not respond | before: half of the cohort alive, each at 1/2. after: 4/5 alive, the rescued 3/10 at 0 | 4/5 | 5/16 | 1/4 | survival improves, the response per remaining cone falls from 1/2 to 5/16 and the summed current stays at 1/4 |
| saturating output | response only, output = x/(x+K) with K = 1/10, scaled to 1 at the reference | 1 | 1/2 | 1/2 | the current halves and the output stays at 11/12, above the line of 4/5 |

Published sources of C5-MEASURES/3 placed in the frame
(`manifests/cycle6/products/O07/published_sources_in_the_frame.csv`; counts by cell: NOT_EVALUABLE: 7). None reports a cone count and a cone response from the same unit.

## Evidence matrix of profiles (O06, F2 descriptive)

Local research conventions. They have no diagnostic or prognostic validity and classify no person. Labels: RP-A: metabolism; RP-B: oxidative stress and inflammation; RP-C: phototransduction; RP-D: structural integrity; RP-E: circuit; RP-F: more than one axis; INDETERMINATE: no axis with a signal.
An entry is `DIRECT`, `INDIRECT`, `DISCORDANT` or `NO_DATA`. A missing measurement is never read as normal.

| Model | Genotype | Stage | Region | Source | RP-A | RP-B | RP-C | RP-D | RP-E | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| mouse, P23H heterozygous | Rho P23H/+ | 4 and 7 weeks | whole retina; cone cluster for RNA | PMID 34799683 | INDIRECT | NO_DATA | INDIRECT | DIRECT | NO_DATA | RP-F |
| mouse, rd10 | Pde6b rd10 | P21 | whole retina, single cells | PMID 35413909 | NO_DATA | NO_DATA | INDIRECT | INDIRECT | NO_DATA | RP-F |
| mouse, rd10 | Pde6b rd10 | P59 | outer nuclear layer | PMID 35413909 | NO_DATA | NO_DATA | NO_DATA | DIRECT | NO_DATA | RP-D |
| mouse, rd10 | Pde6b rd10 | 3 to 9 weeks | whole retina | PMID 24683495 | NO_DATA | NO_DATA | NO_DATA | INDIRECT | INDIRECT | RP-F |
| mouse, rd10 | Pde6b rd10 | P21 and P42 | cone whole mounts | PMID 27551484 | NO_DATA | NO_DATA | NO_DATA | DIRECT | NO_DATA | RP-D |
| human retinal organoids | PRPF31 patient line against an unrelated control line | D85 to D285 | organoid | PMID 41595581 | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| human organoids and pigment epithelium | PRPF31 patient line, gene augmentation | not stated on the line | organoid | PMID 42816512 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA | INDETERMINATE |
| mouse, rd1, sorted cones | Pde6b rd1 on FVB against BALB/c wild type | P21 | sorted cones | C6-INFLUENCE/1 (F2 exploratory) | NO_DATA | NO_DATA | DISCORDANT | NO_DATA | NO_DATA | INDETERMINATE |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 2 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 4 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 6 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 2 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | DISCORDANT | NO_DATA | NO_DATA | INDETERMINATE |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 4 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | DISCORDANT | NO_DATA | NO_DATA | INDETERMINATE |
| mouse, bulk retina | GSE3249 Rpe65-/- vs wild type at 6 months | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | DISCORDANT | NO_DATA | NO_DATA | INDETERMINATE |
| mouse, bulk retina | GSE94534 rd10 vs wild type at P30 | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE156533 Rho P23H/WT vs wild-type littermates at P90 | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE200621 rd10 with saline vs wild type at P28 | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |
| mouse, bulk retina | GSE238216 Rpe65-/- vs wild type at P64, base diet | see the contrast | whole retina | C6-PANEL/1 (F2 exploratory) | NO_DATA | NO_DATA | INDIRECT | NO_DATA | NO_DATA | RP-C |

- Clustering: NOT_RUN: the criterion of the plan is not met. Rows with three directly measured axes: 0 of 18.
  Criterion of the plan: Clustering is explored only if at least 8 independent units (one laboratory and one model each) have a DIRECT entry on at least 3 of the 5 axes, measured in comparable units. Otherwise the delivery is the descriptive matrix. Stability would be tested by resampling units, leaving one study out, changing the panel, the normalisation and the treatment of missing data, against a null structure.
- Axes never measured directly in any row: RP-A, RP-B, RP-C, RP-E.
- Do different genotypes share a signal? Cone transcripts of phototransduction are reported lower in P23H mice at 7 weeks (TOM-06) and in rd10 mice at P21 (KAR-06). Both are RNA from cells called cones, from two laboratories, at different ages: the contexts are not comparable, and the signal is indirect in both.
- Does one genotype change between stages? rd10: the rows differ by what each source measured (P21: RP-F; P59: RP-D; 3 to 9 weeks: RP-F; P21 and P42: RP-D). The change of label between rows follows the source, not the stage: no source measured the same axes at two stages.
- Every row is one laboratory, one model and one technology. Mechanism cannot be separated from the origin of the data. C6-MEASURE stays outside the profiles as a methodological explanation of every INDIRECT entry based on RNA. No computed grouping is a clinical subtype. No person is classified.
