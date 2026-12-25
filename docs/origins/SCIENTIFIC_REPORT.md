# Which mechanisms can the data distinguish?

## Executive summary

**The most informative result emerges when we separate tissues and outcomes.** In Pde6b H620Q mice, the group with rod-specific Vhl ablation showed a higher mean photopic response at three ages. At 21 days, differences in 3PG labeling had opposite signs in separate preparations of retina and RPE with choroid. Lactate labeling did not follow the same pattern. The link between the electrical effect and carbon exchange remains **indeterminate**. No measurement tracked lactate passage between the tissues.

Cross-compartment effects in this model are consistent with the hypothesis that the retinal ecosystem loses stability. They establish neither universal dependence nor self-sustaining instability nor a common first event. Early cone changes in fish lacking EYS, preserved function in F45L mice and divergent trajectories after CNG perturbation challenge the idea of an obligatory sequence. The identifiability analysis shows how two causes can remain indistinguishable even under longer observation. This demonstration depends on the assumed equations.

This edition distinguishes reanalysis of published data (F2), synthetic tests of design (F1) and evidence from the literature. We added no independent experimental replication, cohort or clinical participants. Clinical observations in the evidence summaries belong to the cited studies. We make no clinical recommendations or claims of disease arrest. F3 and F4 remain blocked without a qualifying external holdout.

## Decision log

| ID | Level | Evidence for | Evidence against | Missing evidence | Result | PMID |
|---|---|---|---|---|---|---|
| P1 | Exploratory F2 and literature | Trafficking predicts part of the yeast signal. | Nine of 23 substitutions with high trafficking showed discordant results. F220C forms dimers in cells. | Chen’s final S02 and measurements of active pigment, transducin and recovery in the same preparation. | INDETERMINATE. The interval for the gain from adding the dark signal includes zero. The negative transfer result stands. | 30514708 42525778 34006992 36823167 42961938 |
| P2 | Exploratory F2 and literature | Rpgr mutants have lower relative PRCD levels and abnormal basal discs. | Open disc counts depend on both input and duration. EYS affects cones early in fish. | Time series of formation, closure, transport and shedding per animal. | INDETERMINATE. Counts alone cannot identify renewal rates. | 38773095 37991486 27737822 |
| P3 | Exploratory F2 and preclinical literature | The group with rod-specific Vhl ablation shows higher photopic ERG at three ages. | Oxygen also modifies function in another model. Density and response can diverge. | Function and mediators by region, cone subtype and stage. | INDETERMINATE. This contrast cannot apportion effects among three pathways. | 39932789 25957687 36736930 41384792 |
| P4 | Exploratory F2 and preclinical literature | In common medium, differences in labeled 3PG have opposite signs across tissues. | Labeled lactate does not follow the same pattern and the sensitivity range is wide. | Exchange across intact compartments, oxidation and redox controls. | INDETERMINATE. The means contradict a uniform prediction. | 39932789 28901286 38739438 |
| P5 | Exploratory F2 and preclinical literature | In rd1, channel perturbation alters degeneration despite elevated cGMP. | In rd10, the TUNEL+ fraction exceeds the fraction labeled for somatic cGMP at the peak. | Within-cell sequence, function before and after withdrawal, and cell fate. | INDETERMINATE. The means fail to support obligatory simultaneity. | 25392995 21149284 35327647 25501597 23392176 |

## P1 · What does the basal signal add?

In [Scott, Table S2 v1](https://doi.org/10.25386/genetics.7414109.v1), outcome G subtracts the vector control and normalizes to WT within the experiment. Input E measures raw fluorescence in the dark in arbitrary units. This assay does not measure spontaneous activation rates in rods. We checked columns D–H for 34 missense variants and composite trafficking score T in the [Manian table](https://pubmed.ncbi.nlm.nih.gov/42525778/). We predicted the light response without using F or F−E as predictors. The nine colonies per substitution reported in the paper represent only one variant.

| Held-out blocks | Mean | T | Dark | T + dark | Gain over T |
|---|---|---|---|---|---|
| One position at a time, 33 | 0.4880 | 0.3075 | 0.3864 | 0.3003 | +0.0072 |
| One segment at a time, 11 | 0.5032 | 0.3038 | 0.3966 | 0.3006 | +0.0032 |
| No L125R, 32 positions | 0.4985 | 0.3027 | 0.3502 | 0.2807 | +0.0220 |

MAE is expressed relative to WT. The nominal 95% CI for gain by position was **−0.0544 to +0.0574** and **−0.0435 to +0.0844** without L125R. It excludes refitting uncertainty. These data do not justify preferring the larger model. The sufficiency of active pigment quantity remains untested directly. Any improvement within the same reporter could reflect shared background. We retained the [negative transfer result](../phase5/continuation/RHO.md), MAE 0.449 versus 0.269 across 20 positions. In the [McKee → Roushar surface expression transfer](../matrix/RHO.md) recalculated in Matrix, adding YC-001 worsened MAE from 0.3998 to 0.4213 across 102 substitutions. These measurements quantify surface expression on a log₂ scale, distinct from light-evoked signaling.

**Counterexamples to obligatory changes in molecular organization.** [Ploier](https://pubmed.ncbi.nlm.nih.gov/27694816/) described monomeric reconstitution of F45L, V209M and F220C with preserved transducin activation. [Membrane assays](https://pubmed.ncbi.nlm.nih.gov/30085663/) found self-association and subtle trafficking effects. For [F220C, Figure 3](https://pubmed.ncbi.nlm.nih.gov/34006992/), FRET in HEK293T cells favors association, although conformation may differ. Scott’s **F220L** row represents a different variant. In S2, F45L and V209M have normalized signals of 0.93 and 0.80, with T values of 1.103 and 0.954. Column I reports 1 for both bovine constructs with N2C/D282C. Other rows mix graph extraction, species and even ERG. This column cannot serve as a second uniform series of human transducin measurements.

In [F45L, Figures 2–4 and adaptation](https://pubmed.ncbi.nlm.nih.gov/36823167/), rod responses and dark recovery were comparable to WT. No marked degeneration occurred through nine months despite early local thickness differences. The study did not measure native dimerization. Even the attribution of pathogenicity requires caution. [K296E](https://pubmed.ncbi.nlm.nih.gov/40667763/) illustrates species dependence of aggregation. [P347L and L125R](https://pubmed.ncbi.nlm.nih.gov/42411866/) differ in endocytosis and metabolism despite similar inflammation. Shared inflammation alone is thus a problematic explanation of their different severity.

## P2 · A short segment does not identify its loss rate

The [Megaw supplement](STRUCTURE.md) shows PRCD/α-tubulin of 0.851 ± 0.097 in WT and 0.451 ± 0.086 in Rpgr mutants, mean ± SD for three animals per group. The mutant/WT ratio is **0.530**, ranging from 0.472 to 0.564 when omitting one animal at a time. This is a lysate measurement. The number of mutant length columns in the same sheet conflicts with the legend, preventing reproduction of the published comparison without an arbitrary decision.

At local equilibrium, doubling the mean number of open discs from approximately 7 to 14 in Rom1−/− may reflect doubled input, doubled duration or a combination. The log-scale Jacobian has one row [1, 1] and rank one for two parameters. Away from equilibrium, the count is even less restrictive. In **Tmem138**, a methodological comparator, the basal label advanced about 0.52 µm/day less in mutants. We did not transfer this rate to PRPH2, RPGR or EYS. [Data, methods, species and discrepancies](STRUCTURE.md).

## P3 · The photopic response changes, but the mediator remains open

[Caruso et al.](https://pubmed.ncbi.nlm.nih.gov/39932789/), [data for Figures 1 and 4](https://www.jci.org/articles/view/185796/sd/3). Both groups retained the Pde6b variant. The control group appears first, followed by the group with rod-specific Vhl ablation. According to the Figure 1D legend, each mouse contributes the mean of its two eyes.

| Weeks | ERG n per arm | Mean photopic ERG in µV | Difference in µV and nominal 95% CI | Rod ERG difference in µV | ONL thickness difference in µm |
|---|---|---|---|---|---|
| 4 | 8 and 8 | 180.1 and 220.9 | +40.8 [7.9 to 73.7] | +43.0 | +8.1 |
| 6 | 8 and 8 | 83.9 and 144.3 | +60.4 [22.1 to 98.7] | +29.2 | +11.0 |
| 8 | 6 and 8 | 42.9 and 92.4 | +49.5 [5.6 to 93.3] | +12.0 | +5.4 |

Welch intervals are age-specific without simultaneous adjustment. In an exploratory check during review, Bonferroni correction across only the three photopic contrasts yielded 98.33% CIs of [−1.85 to 83.44], [11.83 to 108.91] and [−6.45 to 105.40] µV. Only the six-week interval excludes zero. We averaged 12 distances per ONL column with 5/7, 6/5 and 5/7 columns per group. No identifiers link ERG and ONL or establish independence across ages. The spreadsheet labels controls “Uninjected” while the methods describe sham injection. The contrast does not separate tamoxifen induction from ablation effects. Photopic ERG includes inner retinal transmission. Lower means at later ages in both arms argue against inferring disease arrest. Perturbation begins before extensive degeneration. Changing primary rod preservation also changes the cone environment. See [oxygen, RdCVF, microglia and counterevidence from other models](CONES_TRANSITION.md).

## P4 · A uniform metabolic signature fails

Caruso’s Figure 4 uses labeled glucose. For ex vivo preparations at 21 days, the table gives differences in m+3 isotopologue amounts in pmol/µg protein, rod-specific Vhl ablation minus control. Destructive sampling occurred at short intervals. We did not divide these values by time to estimate rates.

| Intermediate | Retina 30 s | RPE/choroid 30 s | Retina 90 s | RPE/choroid 90 s |
|---|---|---|---|---|
| 3-phosphoglycerate | +0.125 | −1.026 | +0.080 | −0.854 |
| Pyruvate | +0.058 | −1.144 | −0.507 | −0.951 |
| Lactate | +0.627 | +3.038 | −8.970 | +3.135 |

Only three of six pairs show a positive retinal and a negative RPE difference. None retain both signs after shifting means by one SD against this prediction. We used the **STDV** columns of the XLSX file, distinct from the error bars described as SEM in the figure. The legend gives n=4 for retina and n≥4 for RPE/choroid. The six pairs share the preparation and cannot count as six independent experiments. A smaller effect may exist. This uniform prediction is stronger than the authors’ proposal.

The findings could reflect a persistent change after tissue separation or differences in composition or consumption. A larger labeled pool may arise from greater production or slower removal. In the simplified balance dL/dt = input − output, adding the same rate to both terms preserves the entire trajectory. The rank is one for two rates. Simultaneous bidirectional transport was not measured. A [human RPE experiment](https://pubmed.ncbi.nlm.nih.gov/28901286/) supports lactate-mediated glucose sparing in culture. The RPE-specific HIF2A intervention in Caruso, Figures 5–6, did not reproduce a broad glycolytic change. This limits generalization to arbitrary RPE perturbations.

We retained the [negative energy results](../phase5/continuation/ENERGY.md). Assuming proportionality to glucose increased ATP prediction error by 0.330 on the peak scale at P4 (postnatal day 4 in another study). The NAD⁺/ATP relationship depended on scale and condition. Tissue ATP failed to outperform a constant predictor of Arr3 across four conditions. RNA cannot quantify flux directly. [ATeam sensor](../matrix/ENERGY.md) readings in ns cannot give absolute concentration without calibration.

## P5 · A pathway can precede the lesion without appearing next to it

For a well-defined population, if every TUNEL+ cell should also be positive for the M marker **at the same instant**, its fraction could not exceed that of M. [Table S2](https://doi.org/10.1371/journal.pone.0112142.s005) allows testing this restriction only in the means of different samples. The fractions are not known population probabilities. We don't infer how many real cells are double-labeled.

In rd10 P18, 8.93% TUNEL and 2.61% somatic cGMP differ in **6.32 percentage points**. Even reducing TUNEL by two SEM and increasing cGMP by two SEM, there are 2.98 points left. This scenario leaves positive excesses in four of the ten models for cGMP and three for calpain. It's not a confidence interval. No cut was chosen to classify viability.

**Exploratory sensitivity analysis added during review.** With rounding to hundredths, the maximum error in the difference is (1+2+1+2) × 0.005 = 0.030 percentage points. The 0.01 excesses for cGMP in Cngb1 and calpain in cpfl1 do not survive this check. The remaining examples are rd10, Rho KO and Rpe65 KO for cGMP and Cnga3 and Rpe65 KO for calpain. The Rpe65 age differs between text and table. Even excluding this model, the remaining examples contradict the exact rule for means. Detection sensitivity, labeling duration and peak selection can produce these mismatches.

**Orthogonal check identified during review.** In rd1, the S2 means for cGMP and TUNEL, 11.92% and 5.23%, permit both complete inclusion and no overlap. In [Sahaboglu et al., Figures 1a and 2a](https://pubmed.ncbi.nlm.nih.gov/23392176/), both fractions peaked at P13 but double labeling showed no apparent colocalization. The first statistically detectable difference from WT occurred at P8 for cGMP and P11 for TUNEL. The study also reports no obvious spatial clustering, consistent with a cell-autonomous component in rd1. Observed daily peaks differ from Gaussian centers estimated in Table 2 (11.91 and 13.16 days). Direct double labeling tests simultaneity more effectively than another curve of means. Order of detection cannot establish order within each cell. Model-derived times do not constitute individual follow-up. A bibliographic link to the Arango series precludes assuming independent replication.

In [rd1 with altered CNG](https://pubmed.ncbi.nlm.nih.gov/21149284/), elevated cGMP accompanies delayed degeneration. The [apparent dependence on PARP](https://pubmed.ncbi.nlm.nih.gov/35327647/) changes in this context. [Lysosomal events and reactivation cases](CONES_TRANSITION.md) lack joint measurements in the same cells before and after the first electrical deficit. Pathway order and the last window of reversibility remain unresolved.

## F1 · How to separate indistinguishable explanations

The [reduced model](../../retina_origins/design.py) tests structural identifiability. State variables are synthetic fractions in [0, 1]. Each step lasts 1 τ. The three artificial profiles WT, G1 and G2 have no assigned alleles. The [configuration](../../manifests/origins/design.json) specifies rod perturbation x over time, reserve r, gain 0.5 and loss fractions 0.25 and 0.2 per step. These are synthetic assumptions.

- The loss of support z accompanies x or is cancelled in t=2 and 3 in the idealized intervention. Dysfunction d = (1−r)(a x + b z) separates direct damage (a) from mediated (b) with a+b ≤ 1. The relative function is 1−d.
- Structure S and cell fraction N begin at 1. S next = S(1−0.25 d) and N next = N[1−0.2(1−S)]. Both use the previous state. The labels indicate no load, full compensation, dysfunction or cell loss already occurred. The irreversibility of N is an assumption of this control, without threshold applied to P5 data.
- Comparing (a,b) = (0.5, 0) and (0, 0.5), all observable trajectories coincide without intervention. The sensitivities of dysfunction are (1−r)[x,z]. Rank is one and the result remains **INDETERMINATE**, even including G2. Clamping z independently gives rank two and maximum functional differences of 0.30 and 0.10 a.u. in G1 and G2. This assumes perfect selective manipulation, known inputs and no noise. Rank refers only to the two gains.

**Blinded Matrix v4 control.** In a separate F1 experiment, the Scientist Agent applied the [registered rule](PROTOCOLS.md) to 96 simulated animals in six batches. All 12 calibration controls passed. The glial marker increased in every batch, from +0.354 to +0.409 a.u. The trafficking effect was −0.00104 a.u., nominal 95% CI [−0.02396 to +0.02279]. The zero reference had MAE 0.02054 versus 0.02465 for the effect estimated from other batches. The v4 verdict on the +0.08 prediction was REFUTED. The bench lacks this cross-channel link. The control demonstrates rejection of a specified magnitude under the null without estimating power against a real link. We did not select seeds or alter the four historical studies.

## Next observations, by expected information gain

1. **P4 with P3.** Prioritize paired measurements across an intact retina–RPE interface, distinguishing transport direction, consumption and export alongside cone responses and O₂. Retain a dissociated comparator. If the electrical effect persists without changes in exchange under verified delivery, obligatory mediation loses support. The measurement resolves a mathematical ambiguity and can use the same animals.
2. **P1.** Check Chen’s final S02 when authorized and apply the original contract unchanged. In an orthogonal panel compare A164V, L125R, F45L and WT at matched levels of active pigment, measuring response per molecule and recovery after the first stimulus. Dissociation confined to one host weakens the intrinsic defect hypothesis.
3. **P5.** Track cells in two genotypes with prior function, marker readings and recovery after withdrawal. An early pulse absent at the peak could explain apparent pathway dispensability.
4. **P2.** Link disc incorporation and shedding to clearance per animal at controlled ages and times relative to light onset. Obtain the mapping of length columns before reproducing the RPGR test.
5. **P3.** Distinguish reduced carbon utilization, hyperoxia and removal of viable cells by subtype and region at comparable rod density. Prioritize pathways whose selective perturbation changes function before counts.

[Reproduction and licenses](REPRODUCE.md) · [Gates and revision](AUDIT.md) · [Questions](QUESTIONS.md) · [Map](CAUSAL_MAP.md) · [Numerical results](../../manifests/origins/results.json)
