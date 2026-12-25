# Phase 5 · What new functional measures change in RP research

**Extension of 24 December 2026** · [Executive PDF Summary](../../../reports/Phase5-continuation.pdf) · [Offline Panel](../../../Dashboard-phase5.html) · [Tables and figures](../../../results/phase5_ext/) · [Reproduce](REPRODUCE.md) · [Critical assessment](ASSESSMENT.md)

**Scientific priority.** Get Chen's Dataset S02 with the dictionary and run the light signaling test at held-out RHO positions. There is now a stronger experimental reason for this choice. Of the 23 substitutions with a trafficking score of at least 0.70 in human cells, **nine were below 0.70 in the light assay in yeast**. Five continued to disagree when considering published error margins. An expanded model had a larger error than the simple mean when moving to another panel.

This disagreement may result from the biology of the pigment, measurement or cellular system. A164V illustrates the problem. The variant has a trafficking score of 0.976 and a signal of 0.01 in yeast, but the study recovered functional pigment in the mammalian system. The next test needs to distinguish receptor abundance, basal activity and signal under light before inferring rod function. The 0.70 cut is descriptive. **There is no demonstration of cure, clinical efficacy of an intervention or complete recovery of vision.**

[70 items and their states](FINAL_STATUS.csv) · [267 source records](SOURCES.csv) · [Protocols](PROTOCOLS/) · [Negative results](NEGATIVE_RESULTS.md) · [Nine access barriers and purchase decisions](PENDING_ACCESS.md) · [History and revision](REVIEW.md)

## 1. What's been resolved since Phase 4

The most advanced base was already the [Phase 5 first edition](../FINAL_REPORT.md), in [PR 2](https://github.com/danielnepo1/retinose-pigmentar/pull/2), SHA `84d64f32c2544dd3ed70c8649af5b987bbb103fe`. It descends directly from [Phase 4](../../phase4/FINAL_REPORT.md). The extension began on `fase5/continuidade-mecanismos`. An [ancestry check](REVIEW.md) distinguishes what already existed from studies performed in this extension. 96 historical genes remain, 73 in the strict cut and 480 main pairs. IDUA is in curated extension, outside of these denominators.

| Axis | Available at baseline | Additional work of this edition |
|---|---|---|
| [5B · RHO](RHO.md) | Surface comparison and a mapped case of transducin kinetics. | We recovered Scott's public S2, checked 34 missense substitutions in 33 positions against the thesis and extracted another 23-substitution panel. We matched these to Manian and companion assays and generated 800 predictions with controls and sensitivity analyses. |
| [5C · Metabolism](ENERGY.md) | [Dryad Inventory](../../../manifests/phase5/metab_dryad.csv) from 14 files and tests of Wögenstein, Feng and TXNIP/LDHB by domain. | We calculated ratios for glucose, lactate, NAD+, NADH, ATP and ADP in the same murine retina samples in P4. We tested the five historical formulations and comparators in new data. We also checked four explant conditions with common control. |
| [5D · IDUA](LYSOSOMES.md) | [Allelic submatrix and two atlases](../IDUA.md), 12 variants of the Lin series and two comparators. | We processed eight matrices of the retinal pigment epithelium (RPE), covering 1,707 nuclei from four healthy donors. We compared the regional distribution with canine pathology and with CLN3 and PPT1. |
| [5E · Glia](RNA.md) | [Nine Lee arrays and acuity](../GLIA_RNA.md), differences by model and stage, compared with zebrafish and other mammals. | We reviewed two human ASCL1 systems and lineage-traced mouse glia under YAP. We've quantified co-expression, dependence on the capture and influence of each file. |
| [5F · Replication](RNA.md) | Access to RPGR was solved in the first edition, with pilot and 65,101 cells across eight libraries from two non-isogenic lines. PRPF31 and [deduplication of 20 columns RDH12](../../../results/phase4/rna/rdh12_duplicates.csv) were already integrated. | We reviewed two distinct series, 14 USH2A organoids and seven USH1C. We compared counts summed by organoid and class, composition and robustness to the classification. |
| [5G · RUSH2A](CLINICAL.md) | Prediction protocol and synthetic contract, draft with minimum fields. | We confirmed that the hashes of form and governance have not changed. [Draft ready for review by the responsible investigator](../DRAFT_RUSH2A.md). There was no use of individual data. |
| [5H · Recovery](CLINICAL.md) | [11-domain matrix](../../../results/phase5/clinical/matrix.csv) for regeneration, transplantation and optogenetics. | We recovered the five Hirami documents and identified changes in criteria. We calculated the limits of agreement between light sensitivity and tasks in the PIONEER. |

The inventory maintains 53 items and adds 17. The totals are 13 completed, nine partially completed, 12 refuted in the scope tested, 17 inconclusive, nine blocked by data and ten untested. The denominator includes related technical tasks and hypotheses. It's not a success rate.

## 2. Minimum inputs still required

- **RHO.** Missing [S02 final of Chen](https://doi.org/10.1073/pnas.2624087123) with reference, scales and exclusions. [Scott S2 2019](https://doi.org/10.25386/genetics.7414109.v1) is a supplementary assay. The table and controls for Scott's larger 2024 library are also missing. For OCT-980, we need the quantitative matrix with vehicle, units, dispersion and filters for the 6,612 announced substitutions. The orphan designation and Fast Track do not provide that matrix. The [NCT07408232](https://clinicaltrials.gov/study/NCT07408232) has safety and tolerability as a primary objective.
- **Cells and tissues.** H01 lacks joint measurements of substrate use, redox state, energy and function in the same cone unit. Arg100Gly requires retinal allele-specific RNA, controls and enzymatic activity in the corresponding tissue. To generalize RNA, independent lineages and differentiations are lacking in comparable stages.
- **Clinic.** For RUSH2A, eligibility confirmed by JAEB, signatory, applicable ethical evaluation, contract and dictionary with participant-eye-visit link, baseline perimetry and baseline EZ area and at 48 months. For PIONEER, protocol and appendix to audit duration and losses, as well as joint tabulation protected by visit, task and condition of the device.

The [detailed record](PENDING_ACCESS.md) identifies where to obtain each entry, conditions, alternative materials and the next action. No requests were sent, no terms were signed and no ethical approval was assumed.

## 3. What additional sources support

### Preserve existing function

![Trafficking and RHO signaling with comparison of models](../../../results/phase5_ext/rho/function.png)

**RHO.** [Scott](https://pubmed.ncbi.nlm.nih.gov/30514708/) and [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) provide different experimental measurements. Spearman's correlation was 0.677 on the directed panel. T4K, M39R, L125R, A164V and V345M remained below the signal cut with trafficking above it when considering the margins. M39R is borderline. In L125R, the raw mean in the dark is 3.49 and under light is 3.14. The published normalized activity of 0.42 incorporates the baseline level. It cannot be interpreted as evoked amplitude.

By leaving one position out at a time, the isolated trafficking model (T) reduced the mean absolute error (MAE) from 0.488 to 0.307 relative to the training mean. For the contrast of interest, model B (identity, position and chemistry) had MAE 0.499 and model M3 (B plus T) had MAE 0.428. The gain was +0.071 with a nominal 95% interval from −0.037 to +0.174. The interval with refitting was −0.094 to +0.258. **Incremental gain was not established.**

In 20 disjoint positions of another panel, the MAE was 0.449 for M3, 0.277 for T and 0.269 for the simple mean. Only G188E had T below the cut in this test. The thesis and directed S2 repeat the same measurements, and Scott's two panels share a laboratory. Separation by position does not establish independent laboratory replication. The responses to YC-001, 9-cis-retinal and OCT-980 remain distinct. [P23H with metformin](https://pubmed.ncbi.nlm.nih.gov/28065882/) shows why trafficking improvement does not establish neuroprotection.

![Energy ratios and cone marker in different experiments](../../../results/phase5_ext/energy/transfer.png)

**Energy.** The new [Nmnat1 series](https://pubmed.ncbi.nlm.nih.gov/34878972/) provides a test outside Feng, which has been used only for calibration. In P4, six samples per arm, peak ratios KO/control were 1.330 for glucose, 0.594 for lactate and 0.707 for ATP. The proportional ratio NAD+–ATP had a gain of +0.132 on the constant ratio 1, range of −0.301 to +0.450. In the relative scale of the authors, the gain fell to −0.044. Lactate alone and the minimum of the substrate ratios yielded identical predictions. The five simulations do not distinguish the need for both substrates in this arm.

In [WT explants](https://pubmed.ncbi.nlm.nih.gov/38739438/), the 1,9-DDF arm had 113.7% of control ATP and 8.9% of control Arr3+ cone density. These are condition means without individual pairing. The order of the average errors to predict Arr3 changed by omitting FCCP. The finding reinforces the need to measure each cell class. It does not quantify flux, cone death or vision.

**IDUA.** The [Lin series](https://pubmed.ncbi.nlm.nih.gov/42838055/) comprises 14 people from 12 families. Seven of the nine studied systemically in depth did not exhibit MPS I manifestations in the last evaluation. For Arg100Gly, specific activity of 133.36% of the reference in the coding construct and about 1.3% of canonical reads in the allelic blood assay measure different stages. There's no inferable diagnostic threshold. In healthy RPE, only 2/4 donors had IDUA RNA detection in both regions. The paired median changed from −2.585 to +0.824 log2 when the minimum number of nuclei varied. [Canine pathology](https://pubmed.ncbi.nlm.nih.gov/36601751/) reinforces the involvement of the inner retina in severe systemic deficiency. Quantification of LIMP2 excluded the RPE. The source of selective human vulnerability remains uncertain.

![Glia and status signals in the new series](../../../results/phase5_ext/rna/glia.png)

**Glia in organoids.** Using the same classification panel, CLRN1 decreased in RPGR D200 and PRPF31 D285. In the three USH2A D225 subclones and the 35-week USH1C line, glial contrasts were +2.245, +1.268, +0.613 and +0.503 log2. In G8, the overall contrast was −0.103 against +0.613 in the class. The [opinion](ASSESSMENT.md) shows that the SOX9/VIM selection combined with omission of an organoid also allows negative signal in G8. The series are external sources of disagreement. One differentiation in USH2A and two lines confounded with the condition in USH1C prevent population inference. STAT3, LDHB and TXNIP also vary with class or origin. Abundance of RNA does not measure metabolic activity.

### Regenerate functional cells

In [Lee](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937340/), PROX1 protein transfer, glial RNA and acuity alteration are different measures. In rd10, the mean acuity contrasts decreased from +0.1223 at P35 to +0.0017 at P60. In both human ASCL1 systems, by equalizing the expected reading depth, the excess of profiles with neuronal markers decreased. The detection of GLUL/RLBP1/SLC1A3 support was rare even in controls. In murine YAP, a single file gathered all the positive bipolar profiles of the control. The result does not support a mandatory sequence of states.

A [comparison of species and pathways](../GLIA_RNA.md) includes NFI, Notch and YAP/TAZ. Data do not connect, in the same lineage, quiescence, reactivity, cycle, maturity, support maintenance and function in the circuit. We do not estimate transition rates from transcriptomic snapshots. In [Hirami transplant](https://pubmed.ncbi.nlm.nih.gov/38065067/), the primary survival criterion is structural at 52 weeks. The amendment of the protocol corrected the direction of the full-field stimulus threshold (FST). In two people, anatomical persistence for 104 weeks did not establish local functional integration.

### Recover function by alternative route

[PIONEER](https://pubmed.ncbi.nlm.nih.gov/42842903/) was an open-label study with ten participants and a primary safety objective. There was a transient ocular arterial occlusion of severe intensity. Seven had increased sensitivity, six achieved a retrospective cut of 0.6 log and the sponsor reported a favorable change in tasks with glasses for four of the eight evaluated. **Between zero and four people may have presented both documented improvements.** The totals do not even identify the sign of the association. The 2021 account belongs to the program. Spatial and temporal resolution, location, mobility, autonomy, device dependence and durability should remain separate. The quality of the residual circuit is a plausible modifier, yet without estimation.

## 4. Which hypotheses lost support?

Within the tested scope, the data contradicted five predictions. Trafficking did not guarantee light signaling. The expanded model failed to outperform the mean on transfer. A proportional tissue glucose rule failed to improve ATP prediction at P4. CLRN1 did not decrease uniformly at late time points. The bipolar marker contrast under YAP was unstable across files. The B-to-M3 gain, the regional bias of IDUA and the NAD+–ATP proportionality were inconclusive. The record of [negative results](NEGATIVE_RESULTS.md) also preserves McKee's transfer failure, the lack of decomposition gain and YC-001 results.

## 5. Reproducibility and passing decisions

| Step | Status | Evidence and scope |
|---|---|---|
| G0 · base | PASS | [Ancestry and inspection of previous work](REVIEW.md). |
| G1 · regression | PASS | 78 and 82 historical files checked. Roushar refits on five subsets and atlas recount. |
| G2 · provenance | PASS | [Sources](SOURCES.csv), [manifests](../../../manifests/phase5_ext/), hashes and units. Missing license declarations were flagged. |
| G3 · protocol | PASS | [Local plans](PROTOCOLS/) prior to the main calculations, with prior exposure and exploratory addendum identified. |
| G4 · available execution | PASS | [Derivatives](../../../results/phase5_ext/) and [execution record](../../../manifests/phase5_ext/execution.txt). |
| G4 · Light from Chen, OCT-980 and RUSH2A | BLOCKED | No final tables or authorised access. |
| G5 · transferable predictive gain of RHO | FAIL | The gain criterion was not met. The contrast B−M3 is uncertain and M3 had greater error than the mean in the 20 positions retained. |
| G5 · biological replication in cones, lines and circuitry | BLOCKED | Study holdouts and uncertainty diagnostics were performed. There are still independent units missing with the necessary outcomes. |
| G5 · estimate clinical efficacy | Not applicable | No clinical trial was conducted by the project. The available series do not provide the basis for comparative effectiveness. |
| G6 · critical | PASS | [Separate computational reviewer](ASSESSMENT.md), leakage check, reimplementation and consideration of objections. External human review pending. |
| G7 · reproduction | PASS | [90 tests, new clean copy execution and offline panel](REPRODUCE.md). No difference in regenerated files with cache checked. |
| G8 · decision | PASS | Four discriminating questions below. No therapeutic extrapolation. |

## 6. Four hypotheses justifying the next investment

A [15-route matrix](MECHANISMS.csv) traces genetic context, defect, cellular state, degeneration, reserve and test opportunity. ED indicates direct experimental evidence in the system, AS association, HP hypothesis, EX extrapolation and SIM simulation. The classification is by link. No universal cause of RP is inferred.

| Priority | Hypothesis and groundwork | Result that would weaken it |
|---|---|---|
| 1 · Preservation in RHO | The difference between trafficking and signal depends in part on the competent pigment fraction and the coupling in the host. A164V and L125R separate explanations of basal activity and signal under light. | In an independent panel, the response by amount of pigment and gain over the dark agree with trafficking in different systems, within experimental uncertainty. |
| 2 · Energy of cones | The loss of function may arise despite maintained tissue ATP, with dependence on the use of substrates by class and stage. Partial support by explants and contrasts TXNIP/LDHB. | Under reserved conditions with reversal of the relative supply of substrates, total ATP predicts function as well as cone-specific measures with equivalence margins defined before analysis. |
| 3 · IDUA Processing | The canonical transcript fraction of Arg100Gly can limit the local enzyme despite the high activity of the coding construct. | In paired retina context, junctions, active protein and substrate degradation remain preserved or vary independently from processing. |
| 4 · Glial state | The initial state of support and reactivity modifies progression from neuronal markers to maturation and integration. Lee's time course and unstable signs of ASCL1 and YAP justify measuring these steps. | In held-out cell lines and differentiations with comparable capture, initial state does not improve prediction of fate and transmission beyond stage, genotype and intervention, with sufficient precision to rule out relevant gain. |

## 7. Decisive analysis and roadmap

The highest value executable test is [Chen's frozen protocol](../../phase4/PROTOCOLS/RHO.md). Maintain final Light as primary outcome, check the scale, reference and C264F, omit entire positions and retain segments in sensitivity. The main comparison is B versus B with trafficking. Require a lower interval limit above zero and coherent direction per segment. Dark and abundance are separate outcomes. Do not select the nine disagreements to define the test. For a subsequent discriminating assay, the highest value would be to measure on the same platform the amount of functional pigment, activity in the dark and response evoked on an independent panel, including concordant controls. That would separate quantity defect, baseline signal, and coupling.

| Horizon | Delivery and decision |
|---|---|
| 30 days | Check official access to S02 and dictionary, PIONEER appendix and JAEB eligibility conditions. Use [Chen draft](../DRAFT_CHEN.md) and [RUSH2A](../DRAFT_RUSH2A.md) only with contact authorization. |
| 90 days | If S02 arrives, audit the schema and perform protocol without recalibration in the test. If the table remains inaccessible, preserve the block and look for another quantitative signaling assay with independent origin. For RNA, select new differentiations before repeating contrast. |
| 180 days | Seek validation in a distinct system with measures connected by cone or tissue, test the pigment disagreements and reevaluate the availability announced in the PMC for 30 April 2027. If RUSH2A access is regularized, apply version 1.0.1 with partition per participant and baseline persistence. Report what remains blocked. |

## 8. What to Buy

**Nothing for now.** Chen's XLSX has high scientific value, but access to the isolated article may not include it. The PIONEER appendix would help to audit duration, training, and losses. Agreement requires joint results. It was not possible to check official price or guarantee that a purchase would deliver these entries. The books considered serve as a methodological reference. There's no evidence that they include missing matrices. [Titles, DOI, free alternatives and acquisition criteria](PENDING_ACCESS.md).
