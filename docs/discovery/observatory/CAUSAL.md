# Five tests that could change the interpretation of a retinal signal

**Start with H3 for the mouse RNA question.** If changing which cells enter an assay moves the apparent disease signal, a mechanism inferred from that signal needs an independent test in intact tissue. For cone survival, H2 then asks whether survival and light responses can be affected independently. H1 concerns a specific rod variant. H4 and H5 ask where a returning electrical response originates.

These are **exploratory hypotheses for study design**. The [five records and directed graphs](../../../manifests/discovery/observatory/hypotheses.json) use local identifiers H1–H5 (`manifests/discovery/observatory/hypotheses.json:1`). None is a registration, a proven mechanism or a clinical threshold. The field `genes` indexes relevant symbols, including comparators. It does not assert that every gene causes the disease or lies on one pathway. Uppercase symbols are index keys. Mouse assay labels retain their original spelling.

| Question | What the earlier work left open | Additional comparison proposed here |
|---|---|---|
| [H1](#h1) · Rhodopsin | Response per active pigment, `docs/discovery/cycle3/HYPOTHESES.md:74` | Compare later injury with a missing-allele control after matching early function. |
| [H2](#h2) · Secondary cone loss | Relative RNA and fuel use, `docs/discovery/cycle3/HYPOTHESES.md:41`, `docs/discovery/cycle3/HYPOTHESES.md:96` | Separate the effects of carbon use and GNAT2 activity on two endpoints. |
| [H3](#h3) · Counts and capture | Regional mixtures and bulk RNA, `docs/discovery/cycle3/HYPOTHESES.md:52`, `docs/discovery/cycle3/HYPOTHESES.md:63` | Predict a reversal between two comparator genes from independently measured recovery weights. |
| [H4](#h4) · Timing | Native recovery in a tracked cone, `docs/discovery/cycle3/HYPOTHESES.md:118` | At matched cone input, test dependence on a different circuit after physical rod loss. |
| [H5](#h5) · Source of recovery | Transmission from new neurons, `docs/origins/CAUSAL_MAP.md:22` | Ask whether local dependence on a new lineage increases between early and late observations. |

### How to read the arrows

Each graph is a proposed directed acyclic graph over a limited time window. An arrow proposes a direction to test. The citations identify the observation that motivated a group of arrows or limits its interpretation. No citation establishes the whole chain. The confounder nodes collect potential common causes and measurement conditions. The alternative nodes group distinct competing paths. Consider each rival separately. Do not automatically adjust for variables measured after injury, such as survival, marker positivity or successful capture. Conditioning on them can select unlike populations (`docs/discovery/cycle3/HYPOTHESES.md:12`).

**Evidence boundary.** F1 denotes synthetic design checks. F2 denotes retrospective project analysis. Published animal and human findings belong to the cited investigators. Their inclusion adds no project participants (`clinical_n = 0`) or F3/F4 evaluation. The [source index](../../../manifests/discovery/observatory/sources.json) records access by paper (`manifests/discovery/observatory/sources.json:5`). The D01 transfer prediction remains **REFUTED**. D02, Chen S02, OCT-980 and the sealed G4 and G6 tests remain **BLOCKED** (`docs/discovery/CYCLE4_PREREG.md:3`, `docs/discovery/CYCLE4_PREREG.md:217`). The proposed studies do not change either gate, select a reserve or assign a new verdict.

**Common decision rule for future studies.** Define the target population, time window, minimum contrast, equivalence margins, interval coverage, multiplicity control, missingness policy and replication requirement from disjoint calibration work before inspecting new outcomes. Keep related animals and repeated fields, eyes, cells and measurements together. Balance background, sex, litter and batch, mask readings and use independent animals or litter blocks for uncertainty. Use separately randomized preparations for a host comparison. A small estimate with wide bounds cannot show equivalence. A failed control, unmeasured exposure or absent common support blocks interpretation. These proposals have no calibrated margins or sample sizes (`docs/origins/PROTOCOLS.md:27`, `docs/discovery/cycle3/D02.md:112`).

<a id="h1"></a>
## H1 · Does P23H add rod injury beyond loss of functional pigment?

**Claim to test.** In a rod model with one wild-type RHO allele, a persistent burden of abnormal P23H protein causes excess later loss, even when initial active pigment and native current are comparable to a model missing the other allele. This tests a toxic contribution beyond simple loss of function.

| Proposed edges | Evidence and challenge |
|---|---|
| P23H → misfolded or misplaced rhodopsin → persistent protein stress | The rodent study of P23H reported improved trafficking alongside accelerated degeneration ([PMID 28065882](https://pubmed.ncbi.nlm.nih.gov/28065882/), `docs/phase5/continuation/RHO.md:19`). The intervention could affect several processes. A reference structure containing proline at 23 cannot establish mutant folding (`docs/discovery/STRUCTURE.md:5`). |
| Stress → rod injury and loss → falling native output | This is the proposed missing link. The selected F2 panel contained 23 substitutions with trafficking scores of at least 0.70. Nine had a yeast light response below 0.70. Neither reporter measures longitudinal rod survival ([PMIDs 30514708](https://pubmed.ncbi.nlm.nih.gov/30514708/) and [42525778](https://pubmed.ncbi.nlm.nih.gov/42525778/), `docs/phase5/continuation/NEGATIVE_RESULTS.md:9`, `docs/phase5/continuation/RHO.md:13`). |
| Variant → too little active pigment or abnormal dark signaling → injury or weak output | P23H itself has low values on both scales, about 0.097 and 0.02 in the selected assays (`results/phase5_ext/rho/pairs.csv:6`). Interference with wild-type trafficking could lower active pigment even when the working allele is present. Raw dark fluorescence cannot quantify native basal activation (`docs/origins/SCIENTIFIC_REPORT.md:23`). |
| Background, maturation and light history → protein handling and output | A164V raises the possibility of host dependence. In a transfer test at 20 positions, an expanded model had a larger mean absolute error than the simple mean, 0.449 versus 0.269 (`docs/phase5/continuation/NEGATIVE_RESULTS.md:10`). F45L mice retained rod responses and dark recovery ([PMID 36823167](https://pubmed.ncbi.nlm.nih.gov/36823167/), `docs/phase5/continuation/RHO.md:33`, `docs/origins/SCIENTIFIC_REPORT.md:35`). Neither result assigns P23H to a mechanism. |

**Discriminator.** Compare a P23H heterozygote, a single functional allele with the second allele absent, two wild-type alleles and a separately analyzed F45L reference in matched rod preparations. Calibrate overlapping starting conditions independently. Keep every eligible unit in the assigned comparison. Selecting only post-injury survivors with equal current could conceal the very harm under test.

Measure total rhodopsin, folding and retention, allele-specific delivery to the outer segment, chromophore-bound competent pigment, basal signaling, light-evoked transducin activity per competent molecule, native current and recovery separately. Record protein stress before following rod survival and regional output. A parallel heterologous readout checks host dependence. It cannot substitute for the rod endpoint.

**Prediction and failure.** At comparable initial pigment and current, the P23H group should show earlier stress and a steeper subsequent loss of rods. Selective relief of mutant burden at unchanged active pigment should narrow the slope difference relative to a sham comparison. Precise equivalence of survival despite excess burden, or unchanged excess injury after verified early relief, challenges this path. If wild-type delivery falls first, test interference with that allele. If only kinetics differ, a signaling defect remains plausible. If burden cannot be separated from pigment amount, the toxic contribution remains unidentified.

<a id="h2"></a>
## H2 · Do glucose use and phototransduction limit different cone outcomes?

**Claim to test.** In a stage of rd10 degeneration with both deficits verified, reduced rod-derived cone viability factor (RdCVF) support limits subsequent cone survival, while deficient cone transducin activity limits the early light response of viable cones. The two effects could coexist.

| Proposed edges | Evidence and challenge |
|---|---|
| Rod distress → less RdCVF support through basigin-1 and GLUT1 → lower uptake and incorporation of glucose carbon | The short NXNL1 product has binding, uptake and protection evidence in a model. An administered protein's dependence on binding cannot quantify natural deprivation ([PMID 25957687](https://pubmed.ncbi.nlm.nih.gov/25957687/), `docs/origins/CONES_TRANSITION.md:9`). |
| Reduced carbon use → impaired segment renewal and cone survival → lower local response | A rod Vhl comparison showed photopic differences but left cone-specific mediation unresolved. Opposing tissue differences in labeled 3PG did not extend uniformly to lactate. Separated tissues cannot measure intact exchange ([PMID 39932789](https://pubmed.ncbi.nlm.nih.gov/39932789/), `docs/origins/SCIENTIFIC_REPORT.md:53`, `docs/origins/SCIENTIFIC_REPORT.md:63`). |
| Rod distress → altered GNAT2 activity → lower current in surviving cones | Lower relative Gnat2 RNA is an F2 lead. The panel ranking flips under alternate cell labels even though the Gnat2 shift stays below both partner shifts in the eight overlapping [H3 selections](#h3) (`docs/discovery/CYCLE3.md:41`, `manifests/discovery/cycle3/subsets.json:11`). The authors already reported decreased Gnat2 ([PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/), `docs/discovery/cycle3/SINGLECELL.md:15`). Absolute protein, transducin activation and photocurrent are unmeasured (`docs/discovery/cycle3/SINGLECELL.md:135`). |
| Rod loss → altered oxygen or inflammatory injury → changed survival or output | Later oxygen exposure in rd10 and dual RdCVF/RdCVFL findings support redox alternatives. The short isoform alone lacked a significant count contrast in the cited comparison. Neither result explains earlier P21 RNA directly ([PMIDs 36736930](https://pubmed.ncbi.nlm.nih.gov/36736930/) and [41769936](https://pubmed.ncbi.nlm.nih.gov/41769936/), `docs/origins/CONES_TRANSITION.md:13`, `docs/origins/CONES_TRANSITION.md:14`). |
| Age, region, subtype and baseline retinal pigment epithelium (RPE) supply → measured support and survival | Local differences in supply, oxygen and clearance can confound a regional association. Cone counts and electrical output can diverge (`docs/origins/CONES_TRANSITION.md:20`, `docs/origins/SCIENTIFIC_REPORT.md:67`). |

**Immune rival and shared source.** Engulfment of living rods and clearance of apoptotic debris can have opposing consequences ([PMID 26139610](https://pubmed.ncbi.nlm.nih.gov/26139610/), `docs/origins/CONES_TRANSITION.md:16`). In rd10, global TREM2 deficiency worsened loss and GSDMD inhibition mitigated that phenotype. This does not localize the effect to one cell class or establish direct cone injury. The TREM2 paper's single-cell analysis reuses **GSE183206**. Its experimental perturbations are separate lines of evidence. Its RNA analysis cannot independently replicate D03 ([PMID 42288845](https://pmc.ncbi.nlm.nih.gov/articles/PMC13556085/), section “TREM2 influences myeloid cell accumulation and localization during RD”, `manifests/discovery/observatory/sources.json:128`, `docs/discovery/cycle3/SINGLECELL.md:16`).

**Discriminator.** In new stage- and region-matched animals, first measure local RdCVF, cone-specific uptake and carbon incorporation, absolute GNAT2 abundance and activation, and independent cone identity. Verify binding and transport separately. Raising uptake through another route could demonstrate fuel limitation while leaving the upstream cause open. If activity is intact, the GNAT2 deficit premise fails even if relative RNA is lower. In a separate comparison evaluate selective changes to each process alone and together against sham and age-matched wild type. Verify the other process remains within independently defined bounds for each single change. Record baseline rod density and follow it separately. Check RPE delivery, local oxygen, oxidative damage, immune activity, viability before engulfment and debris clearance. Separate short RdCVF activity from effects of the long redox isoform.

| Predicted contrast against sham | Early native current in tracked viable cones | Later survival of the original cone cohort |
|---|---|---|
| Restore carbon use alone | Remains impaired if GNAT2 activity still limits signaling | Loss slows |
| Restore GNAT2 activity alone | Improves at comparable segment integrity | No comparable slowing if carbon use stays low |
| Restore both | Improvement in current | Slower loss, without a prediction of synergy |

Estimate early current before substantial differential attrition. Also follow all initially registered cones, distinguishing confirmed loss from failed tracking. Use the change in count slope and independent current measurements. The model fails if uptake and incorporation remain normal through loss, if either selectively restored process fails to improve its predicted endpoint with adequate precision, or if a single change recovers both endpoints while the other deficit persists. If the changes also alter rod preservation, redox state or inflammation, the pathway-specific effects remain unresolved. No therapeutic combination follows from the table.

<a id="h3"></a>
## H3 · Can measured subtype recovery predict a comparator reversal?

**Claim to test.** Differences in which cone subtypes are recovered can reverse the Cnga3 versus Pde6c contrast. A lower Gnat2 signal may persist in independently identified cones at common subtype weights. These are separable predictions.

### What the same mice show

D03 compares P21 rd10 and wild type (WT) in GSE183206. Both retinas were pooled within each mouse, **two mice per arm**. The primary and alternate labels changed both rod and cone pools. Rod minus cone went from −0.3463 to +0.2932 log₂. Cone selectivity went from −0.9618 to −0.8291. Strict quality control and the opposing-marker veto lacked sufficient cone coverage (`docs/discovery/CYCLE3.md:33`, `docs/discovery/CYCLE3.md:41`, `docs/discovery/CYCLE3.md:52`). This establishes label sensitivity. The order in which rods and cones fail is unobserved.

For the eight D03-E4 selections, keep alternate rods fixed. Let g, c and p be the equal-mouse rd10-minus-WT shifts in log₂ pooled RNA fractions for Gnat2, Cnga3 and Pde6c. Let r be the rod panel shift. Define the following quantities within each selection (`manifests/discovery/cycle3/subsets_protocol.json:5`, `manifests/discovery/cycle3/subsets.json:9`).

~~~text
m  = (c + p) / 2
S  = g − m                  Gnat2 relative to its two comparators
CP = c − p                  contrast between the comparators
D  = r − (g + c + p) / 3  = r − m − S / 3
~~~

| Alternate cone pool | Selections | Range of CP in log₂ units | Gnat2 compared with each partner |
|---|---:|---:|---|
| Excludes primary mixed calls | 4 | +0.13165 to +0.14844 | Lower in each selection |
| Includes primary mixed calls | 4 | −0.11898 to −0.10728 | Lower in each selection |

These [post hoc F2 calculations](ANALYSIS.md) use the eight overlapping gene triples in the [full input array](../../../manifests/discovery/cycle3/subsets.json#L11) (`manifests/discovery/cycle3/subsets.json:11`). “Mixed” records a marker call. Identity, doublets and background remain unresolved (`docs/discovery/cycle3/DISCORDANCE.md:118`, `docs/discovery/cycle3/AMBIENT.md:18`). No selection is an independent replicate. A common calibration offset between the two comparators can remove the sign split while leaving the change from adding mixed calls intact. The [arithmetic review](REVIEW.md) tests this distinction (`docs/discovery/observatory/REVIEW.md:36`).

**Consequences of the algebra.** For any weight w from zero to one, g − [wc + (1−w)p] is a weighted average of g−c and g−p. Its sign stays negative here. A change in CP alone at fixed m leaves S and D unchanged. At fixed r and m, lowering g moves D **upward**. In the ideal bulk model a selective fall in Gnat2 alone would therefore move the rod-minus-cone balance upward too. It cannot by itself account for the negative D01 contrast. This is a conditional sign check across definitions. The P21 cell-class shifts cannot be inserted as measured components of bulk RNA at other ages.

**Why test subtype recovery?** In the separate P21 reporter controls, the four fixed opsin profiles span 0.654599 log₂ for Cnga3/Pde6c. The CP values above and zero together require a span of 0.267413. In contrast, the same profiles span only 0.472124 for Gnat2/Cnga3 and 0.328165 for Gnat2/Pde6c. Even the smallest observed absolute shifts for those two ratios exceed these spans. For each ratio, the ratio of mixed linear means is an average of the component ratios weighted by their denominator contributions. Its extrema therefore occur at individual profiles (`manifests/discovery/cycle3/regional.json:88`, `manifests/discovery/cycle3/subsets.json:11`).

This comparison allows arbitrary mixture weights for each selection and examines each ratio separately. A feasible CP range does not establish a joint fit to nested pools. Different animals, technologies, and profiles in diseased tissue prevent extrapolating these reference ranges to rd10 (`docs/discovery/cycle3/REGIONAL.md:13`, `docs/discovery/cycle3/REGIONAL.md:50`).

### What an independent test would need

| Proposed edges | Evidence and challenge |
|---|---|
| Injury → altered counts and survivor states → different recovered subtype weights → captured RNA | Disease can change passage through the label rules. Even the distinct alternate markers share biology with the endpoints (`docs/discovery/cycle3/SINGLECELL.md:68`). Fixed healthy regional means span 0.098863 log₂ in S, or 0.270135 using four opsin strata. These are restricted reference calculations, without a diseased bound (`docs/discovery/cycle3/REGIONAL.md:32`, `docs/discovery/cycle3/REGIONAL.md:44`). |
| Survivor states → RNA and, independently, native response | The observed RNA could reflect real differences among surviving cells. No functional consequence is identified by the measured ratio. Pair independent electrical responses with local counts (`docs/discovery/cycle3/D02.md:110`). |
| Region, litter or processing → recovered weights and observed RNA. Gene-specific bias or off-class RNA → observed ratios | A human reference atlas can suggest identities but cannot supply the animal–region key or a mouse recovery calibration ([PMID 41578023](https://pubmed.ncbi.nlm.nih.gov/41578023/), `literature/index.csv:794`, `docs/discovery/cycle3/COHORTS.md:9`). Background and specificity require actual controls. |

**Prospective discriminator, separate from G4 and G6.** Use new P21 rd10 and WT animals. Link sampled area, blinded rod and cone numbers, absolute spatial RNA, bulk RNA, cell-resolved recovery and electrical response within animal and region. Determine anatomical region and subtype independently of the six panel genes. Verify field alignment, doublets, blanks, off-class signal and genotype-dependent recovery against a reference that includes losses before capture. Preserve unknown identities. Do not declare mixed calls to be cones. If independent classification cannot resolve their contribution, abstain.

1. Use the shared cone calls versus the same pool plus primary mixed calls as the proposed primary comparison. Keep the remaining three paired additions as sensitivity checks. First ask whether the unadjusted pattern recurs among all selected captures. Report any failure. Keep this estimate distinct from the verified-singlet comparison below.
2. In independently verified cone singlets, measure subtype shares among recovered cells for each selection A without using target expression. For each animal and gene, predict the recovered mean as **Σₛ w(A,s) μ(s,gene)** from those shares and the intact spatial profile. Compare the resulting log ratios with genuinely withheld captured outcomes. Take log ratios within each animal, then subtract the WT mean from the rd10 mean with equal weights per animal. Predict a positive CP before inclusion and a negative CP after inclusion. Require the split in the held-out, independently identified cone singlets before attributing its disappearance after reweighting to subtype mixture. If only the full capture set shows it, investigate off-class calls and background instead.
3. Separately reweight the **observed captured profiles within each selection** to common subtype shares. The paired CP difference should become equivalent to zero. Reusing one intact profile on both sides would force agreement by construction. Gnat2 should remain lower versus each partner at common weights, with lower absolute copies per cone in intact tissue.
4. A precise residual CP difference after standardization or a failed out-of-sample sign prediction contradicts the measured mixture account. A reproducible nonnegative spatial Gnat2 shift or equivalent absolute abundance challenges the corresponding deficit. Missing strata, failed calibration and weak precision leave the relevant comparison unresolved. A difference among surviving cones still need not be a change within an individual cone.

### Link to D02 without conflating endpoints

D01 compared bulk RNA at rd10 P24 and P23H P18. Its frozen prediction was −2.2913 log₂ and the observation −0.2759. Zero had lower absolute error ([PMIDs 34193554](https://pubmed.ncbi.nlm.nih.gov/34193554/) and [42757827](https://pubmed.ncbi.nlm.nih.gov/42757827/), `docs/discovery/RESULT.md:7`, `docs/discovery/RESULT.md:26`). The P21 CP result does not explain that failure.

For a new matched region, D02 writes the bulk shift **Y = C + U + M + B + e**. C is the shift in log rod/cone numbers, U represents within-stratum deviations at each animal's weights, M the mixture term under a fixed reference, B differential measurement bias and e remaining error. The reference assigns the interaction to U. Report separate rod and cone counts, each panel gene's absolute abundance and the reference used (`docs/discovery/COMPOSITION.md:34`, `docs/discovery/cycle3/D02.md:15`).

Compare the independently predicted U + M from intact profiles with a paired interval for Y − C widened for calibrated B. A second reading of U + M + B repeats the ambiguity. If a second assay shares a fraction λ of B, even the ideal subtraction of λ(Y − C) from that reading leaves (1−λ)(U + M) plus errors. As λ approaches one, uncertainty in the residual grows unless the errors cancel. Calibrate the loading and any separate offset independently. The simulated designs supply no biological values (`docs/discovery/cycle3/D02.md:49`, `docs/discovery/cycle3/D02.md:137`, `docs/discovery/observatory/REVIEW.md:62`). A total residual near zero can hide opposing changes. A CP reversal alone cannot decide D02.

<a id="h4"></a>
## H4 · Can rewiring conceal declining native cone current?

**Claim to test.** After physical rod loss, surviving cones can recruit a route through rod bipolar cells. The extra transmission could preserve local output while the native light response of a tracked viable cone declines.

| Proposed edges | Evidence and challenge |
|---|---|
| Rod loss → cone contacts with rod bipolar cells | In mice, rod bipolar cells received strong cone input after Rho loss. Comparable reorganization was absent in Gnat1 and Elfn1 deficiency, controls for nonresponsive rods and impaired rod transmission ([PMID 40570846](https://pubmed.ncbi.nlm.nih.gov/40570846/), `data/publications.csv:1164`). These genotypes may also differ in development and reserve. |
| New contacts → light-modulated glutamate signaling → rod bipolar responses → sustained local output | A functional contact is plausible. Its contribution while input declines requires matched input and downstream measurements. A separate rd10 study found that some severely altered cones responded to light while downstream sensitivity was reduced ([PMID 36977418](https://pubmed.ncbi.nlm.nih.gov/36977418/), `data/publications.csv:2896`). Pre-existing cone pathways could suffice. |
| Surviving native pathways or an assisted bypass → output | Local segment and electrical changes in a pig model did not follow the same cone throughout ([PMID 27050517](https://pubmed.ncbi.nlm.nih.gov/27050517/), `docs/origins/CONES_TRANSITION.md:26`). Engineered light sensitivity can also produce circuit output (`docs/origins/CONES_TRANSITION.md:28`). Rewiring still driven by native cone current and an externally assisted response are different mechanisms. |
| Age, adaptation and regional reserve → observed connectivity and output | Disease stage and surviving circuitry affect the observable response. Concurrent marker peaks in rd1 did not establish colocalization. Neither population averages nor absent full-field responses can time a single cell's fate (`docs/origins/SCIENTIFIC_REPORT.md:79`, `docs/origins/CONES_TRANSITION.md:52`). |

**Time the events independently.** In preclinical longitudinal fields, register rod disappearance, cone identity, viability, inner and outer segments, native current, cone terminal output, rod bipolar response and local ganglion output. Check adaptation, spatial alignment and repeated-measurement injury. Track all baseline cells. Record a detection failure separately from confirmed loss.

| Event | Observation needed for that label |
|---|---|
| Dysfunction before disappearance | A previously responsive cone shows reduced native current while independent viability and identity checks still pass. |
| Structural degeneration | A repeatable change in segments or independently verified cell loss. Keep these events separate. |
| Native recovery | The same viable cone regains sustained, stimulus-locked native current with assistance absent and the original pathway verified. |
| Compensation or bypass | Downstream output persists or returns without a comparable increase in that cone's current. Test alternate native routes separately from device or engineered activation. |

Bracket each transition between the last verified earlier state and the first verified later state. If the brackets overlap, their order remains unknown. Tracking failure leaves fate unresolved. A failed attempt at one stage cannot define an age, thickness, marker concentration or other threshold for irreversible loss in people.

**Discriminator.** Compare rod loss, silent rods, deficient rod transmission and matched WT over corresponding stages. At a common **nonzero** range of aggregate native cone input, estimate the difference in local stimulus-locked ganglion output with the candidate rod bipolar route available versus selectively interrupted. Subtract the sham difference. Confirm preserved cone current and conventional cone transmission during interruption, reversibility and lack of assisted input. Do not extrapolate beyond the common input range.

Require a positive late contribution and a positive early-to-late change within the rod-loss group. Also require that this change exceed the corresponding change in each of the two signaling controls. A smaller decline than in the controls would fail the within-group prediction. To demonstrate masking as well, local output must be relatively maintained while tracked native input declines. A precise absence of the extra contribution, or the same increase with structurally intact silent rods, challenges the loss-specific hypothesis. New contacts alone cannot establish compensation. A group difference alone cannot exclude other genotype effects.

<a id="h5"></a>
## H5 · Does a later gain depend on a new lineage?

**Claim to test.** In an rd10 model with reduced PROX1 transfer to Müller glia, early improvement can arise from pre-existing cells. If new neurons later contribute to the local response, interruption of their output should have a larger effect after maturation than before it.

| Proposed edges | Evidence and challenge |
|---|---|
| Reduced PROX1 transfer → Müller-derived neurons → mature synaptic machinery | Mouse experiments motivate following the lineage. The early rd10 advantage was small by P60, a challenge to durability ([PMID 40133314](https://pubmed.ncbi.nlm.nih.gov/40133314/), `docs/phase5/CLINICAL.md:21`). A fate marker alone cannot show transmission. |
| Synaptic machinery → functional host connections → a local response that depends on descendants | An earlier causal map proposed selective interruption (`docs/origins/CAUSAL_MAP.md:22`). Input to new cells can coexist with little useful output (`docs/phase5/CLINICAL.md:23`). Test the **change** in dependence over time and space. |
| Altered glial state → protection or reactivation of older cells → response | Existing photoreceptors or inner retinal cells could explain the entire gain. Check whether reducing glial support harms host cells and whether lineage labels leak or transfer (`docs/phase5/continuation/NEGATIVE_RESULTS.md:15`, `docs/phase4/RECOVERY.md:13`). |
| Stage, host reserve and baseline glial health → lineage success and response | Selection on preserved tissue restricts the observable range of reserve. The effect of the residual circuit has not been isolated (`docs/phase5/continuation/CLINICAL.md:36`). |

**F2 timing constraint.** The rd10 optomotor acuity difference between anti-Prox1 and control groups was +0.1223 at P35 and +0.0017 at P60 on the spreadsheet scale (`results/phase5/glia/prox1_acuity.csv:3`, `results/phase5/glia/prox1_acuity.csv:5`). Row counts and repeated observations cannot be reconciled to individual animals across ages. These are group differences, with no paired slope or estimate of the fraction mediated by new cells (`docs/phase5/GLIA_RNA.md:71`). Loss of the perturbation itself could limit persistence (`docs/phase5/GLIA_RNA.md:69`).

**Discriminator.** Set an early and a later window from separate maturation data. Verify persistence of the original change in protein transfer independently of glial RNA. Compare a prespecified target field with a matched distant field, accounting for shared circuitry. Confirm origin independently of transferable labels, mature cell type, light-responsive input, synaptic output and the postsynaptic destination. Monitor glial function, host viability and old-cell current. Exclude device or engineered bypass. Require an early gain with evidence of host transmission.

At each time and field, let L equal local evoked output with descendants transmitting minus output during selective, reversible interruption, corrected by the equivalent sham contrast. Require all four conditions independently. Early local L must lie within a prespecified equivalence band around zero. Late local L must be positive. Local L must increase from early to late. The increase must also exceed the change in the distant field, as expressed by the following interaction.

~~~text
(L(local, late) − L(local, early)) − (L(distant, late) − L(distant, early)) > 0
~~~

A larger decline in a distant field could produce a positive interaction even if local dependence fell. The separate local criteria guard against this error. Require return of output when the interruption ends, unchanged native current in older cells, adequate selectivity and comparable recording sensitivity. A local late dependence would support a contribution from new neurons. It would not by itself show that those neurons were photoreceptors, sufficient for the whole gain or capable of normal vision.

**Failure.** With verified mature descendants, a precise absence of late local dependence challenges the predicted contribution. If the gain disappears before maturity, the proposed sustained gain fails in that window. If no descendants mature, the upstream maturation claim fails under adequate lineage surveillance and the transmission test cannot be interpreted. If the interruption also changes host current or glial support, attribution remains unresolved.

### Which outcome did a study actually demonstrate?

| Claim | Minimum distinguishing evidence | Boundary illustrated by earlier work or a published study |
|---|---|---|
| Preservation | Slower subsequent loss of a defined structural or functional endpoint against a concurrent comparator. Estimate level and slope separately. | A level gain followed by the same slope is partial rescue. A slower decline still permits ongoing loss (`docs/discovery/cycle3/HYPOTHESES.md:145`). |
| Recovered native function | Return of the original function in the same surviving cell, with the native route verified. | A returning regional electrical signal lacks cell identity (`docs/origins/CONES_TRANSITION.md:26`). |
| Endogenous regeneration | New host-derived cells with verified origin, appropriate mature identity and a causal contribution to circuit output. | Mouse PROX1 findings motivate H5. They provide no human intervention result (`docs/phase5/CLINICAL.md:21`). |
| Donor replacement | Independent donor identity, exclusion of material transfer, functional donor–host synapses and attributable local output. | In a two-person graft series, tissue persisted on imaging for 104 weeks without clear gain on microperimetry at the graft site ([PMID 38065067](https://pubmed.ncbi.nlm.nih.gov/38065067/), `docs/phase5/continuation/CLINICAL.md:7`, `docs/phase5/continuation/CLINICAL.md:14`). |
| Assisted performance | Prespecified task with and without assistance, controlled for light, training, residual vision and order. | In the open-label PIONEER study, safety was primary. Nine of ten participants experienced ocular events. Seven of ten showed increased sensitivity with goggles and six met a retrospective cutoff. Aggregate sensitivity and task totals cannot identify their overlap. Native cone recovery remains untested ([PMID 42842903](https://pubmed.ncbi.nlm.nih.gov/42842903/), `docs/phase5/continuation/CLINICAL.md:20`, `docs/phase5/continuation/CLINICAL.md:32`). |
| Demonstrated clinical effect | Specify the population, comparator, prespecified endpoint, duration, uncertainty and safety separately from the proposed mechanism. | In the randomized voretigene neparvovec trial for biallelic RPE65 disease with viable retina, mean one-year bilateral mobility change was 1.8 versus 0.2 light levels. The difference was 1.6 (95% CI 0.72 to 2.41) in the modified analysis, 20 versus 9 participants. This supports a specific functional benefit. It does not establish regeneration or halted degeneration ([PMID 28712537](https://pubmed.ncbi.nlm.nih.gov/28712537/), `data/evidence.csv:2`, `docs/analysis.md:25`). |

Do not transfer the RPE65 finding to other genotypes or products. In RPGR disease, the phase 1/2 botaretigene study reported early functional signals. The separately summarized phase 3 LUMEOS mobility comparison missed its primary endpoint. The randomized XIRIUS study tested another product and endpoint ([PMID 38871269](https://pubmed.ncbi.nlm.nih.gov/38871269/), `data/evidence.csv:5`, `data/evidence.csv:6`, `data/evidence.csv:7`). The later LUMEOS statement comes from the registry summary indexed there.

### Scope of this review

The RNA arithmetic above uses existing group-level gene shifts. The other proposed contrasts are untested. No new biological measurements, patient-level information, clinical decisions or treatment recommendations enter these hypotheses. This review did not authenticate original tissues, reprocess raw reads, resolve unavailable calibration or prove a causal path. It did not examine every full text or establish that these predictions are novel in the literature.
