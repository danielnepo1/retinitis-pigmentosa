# C3-H v1 · Competing hypotheses

[Machine-readable rows](../../../manifests/discovery/cycle3/hypotheses.json#L1) · [primary paper identifiers](../../../manifests/discovery/cycle3/papers.json#L1) · [Origins questions](../../origins/QUESTIONS.md#L3)

These paths are conjectures. Each grade describes the available project evidence only. Primary
literature is credited separately. Mechanisms proposed from published work alone have no new project
grade. None meets F3 or F4. Predictions are for design, without a reserved evaluation.

## Priority and common failure modes

Start with H01–03. Their discriminators can change the interpretation of the very same measurement.
For a causal reading consider genotype → disease state → survival → recovery into the assay,
and disease state → marker abundance → assigned class. Region → identity and region → capture
create another path. Dissociation → recovery and dissociation → background RNA → measured ratio
can make a selected comparison misleading. Conditioning on recovery or a marker-defined class
can select different subpopulations in each arm. It cannot recreate the same cells before death.
Separate a shift between surviving populations from a change within a tracked cell.

Only after stable independent identity and regional calibration would a bounded negative cone S
justify prioritizing measurements of active protein and photocurrent. A negative S alone could arise
from either comparator increasing. A stronger test measures absolute amounts of all three.
A class-wide common multiplicative shift cancels exactly. A null S could conceal opposite changes
in the comparators. No connectivity in this graph establishes mediation.

| ID | Question and proposed path | Observation | Rival or adverse evidence |
|---|---|---|---|
| C3-H01 | Q08 · Rod stress → cone state → lower Gnat2 ratio | D03-E1 cone S is −0.962. E2 alternate calls give −0.829. Gnat2 also falls in the authors’ analysis. | Genotype changes capture and labels. Strict and opposing-marker checks lose coverage. |
| C3-H02 | Q14 · Retinal zone → subtype mixture → apparent cone S | Control profiles differ by zone. D04 spans 0.099, or 0.270 across four opsin strata. | The two-profile span is small and unstable under deletion. Disease may move the profiles themselves. |
| C3-H03 | Q01 · Rod loss → altered number ratio → bulk RNA imbalance | Bulk transfer failed in D01. D03 shows class-conditional RNA shifts without independent counts. | Expression, marker specificity or genotype-dependent recovery can mimic cell loss. |
| C3-H04 | Q02 · Folding defect → reduced active pigment → weaker light response | Earlier P1 found high trafficking with discordant signaling in 9 of 23 targeted substitutions. | Basal activity, coupling or recovery differs even at equal active pigment. |
| C3-H05 | Q05 · Rim assembly defect → delayed enclosure → short outer segment | PRPH2 and ROM1 studies link disc rim proteins to enclosure. Earlier P2 found abnormal basal discs in a different model. | Loss at the distal tip or altered RPE clearance can also shorten segments. |
| C3-H06 | Q08 · Rod loss → reduced RdCVF support → lower cone glucose uptake | RdCVF binding to BSG1 with GLUT1 is associated with uptake and survival in experimental models. | Oxidative damage or increased RPE consumption could precede loss of uptake. Oxygen changes function in later rd10. |
| C3-H07 | Q12 · Inflammation → viable rod engulfment → early rod loss | Living rod engulfment was observed in rd10. Impaired clearance of apoptotic debris also worsened loss. | Most targets could be irreversibly injured and clearance protective. |
| C3-H08 | Q06 · Segment loss → silent viable cone → recoverable native current | P23H pig studies report local return of segments and responses. In humans, optical response and cone density can disagree. | Different surviving cells or downstream compensation could supply a returning field signal. |
| C3-H09 | Q13 · Altered PROX1 transfer → new Müller-derived neurons → circuit output | A mouse study reports regeneration and delayed loss. Other models show impaired bipolar output. | Protection of pre-existing cells could preserve responses without functional integration. |

## C3-H01 · Selective cone RNA

F2 · exposed P21 RNA, no external test. [PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/) · [PMID 36454759](https://pubmed.ncbi.nlm.nih.gov/36454759/)

- **Prediction** — Within independently identified P21 cones, spatial S remains negative after regional standardization.
- **Refutation** — A precise replicated nonnegative shift within comparable strata challenges this direction. Wide bounds leave it open.
- **Assay** — Spatial counts for all three genes, independent lineage labels and background controls in new rd10 and WT retinas.
- **Unit and confounding** — Animal, regions nested. Litter, sex, dissociation, detection and survivor selection.
- **Open question** — Which component changes absolutely and whether that changes phototransduction.
- **First action** — Recover per-library calls and negative controls before interpreting the cone contrast.

## C3-H02 · Regional selection

F2 · healthy reporter reference only. [PMID 36454759](https://pubmed.ncbi.nlm.nih.gov/36454759/) · [PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/)

- **Prediction** — If only weights change, WT profiles with measured rd10 weights reconstruct the aggregate in the same assay.
- **Refutation** — A calibrated residual outside the prediction envelope or a reproducible within-stratum shift contradicts fixed profiles.
- **Assay** — Coordinate-resolved P21 series with subtype identities independent of the panel and shared standards.
- **Unit and confounding** — Animal. Zone, depth, age, orientation, changing opsins and calibration.
- **Open question** — Diseased subtype profiles and actual capture weights.
- **First action** — Secure an animal–region key before deconvolution.

## C3-H03 · Counts versus molecular state

F1 design with F2 motivation · D02 BLOCKED. [PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/)

- **Prediction** — Under pure composition with calibrated measurement the paired Y−C−B residual approaches zero.
- **Refutation** — Replicated OUTSIDE_MARGIN with passing controls challenges composition alone. No present margin exists.
- **Assay** — New same-region counts, bulk, calibrated class RNA and specificity controls. See D02.
- **Unit and confounding** — Animal. Regional alignment, litter, stage, handling, purity and pooling.
- **Open question** — Contributions of counts, survivor mixture and bias.
- **First action** — Pilot paired measurement error and specificity separately.

## C3-H04 · Rhodopsin quantity

F2 · prior targeted assay reanalysis, no new variant test. [PMID 30514708](https://pubmed.ncbi.nlm.nih.gov/30514708/) · [PMID 42525778](https://pubmed.ncbi.nlm.nih.gov/42525778/)

- **Prediction** — With quantity alone, matching active pigment removes variant differences in evoked response per molecule.
- **Refutation** — Reproducibly different response per active molecule or recovery with matched baseline and pigment.
- **Assay** — Same-preparation folding, surface protein, bound pigment, dark activity, transducin, flash response and recovery.
- **Unit and confounding** — Variant with independent preparation blocks. Host, expression, substitutions at shared positions.
- **Open question** — Photoreceptor relevance of a heterologous signal. OCT-980 quantitative access remains unresolved.
- **First action** — Seek aligned assay metadata before another trafficking transfer.

## C3-H05 · Disc renewal

F2 context · prior P2 measurements plus separate published models. [PMID 37991486](https://pubmed.ncbi.nlm.nih.gov/37991486/) · [PMID 38773095](https://pubmed.ncbi.nlm.nih.gov/38773095/)

- **Prediction** — Delayed closure predicts more open basal discs at matched input before any increase in distal loss.
- **Refutation** — Normal formation and enclosure followed by faster distal loss with increased RPE uptake.
- **Assay** — Longitudinal segment imaging with timed basal disc, ciliary cargo and RPE phagosome measurements.
- **Unit and confounding** — Animal within one model. Zeitgeber time, age, section angle and clearance delay.
- **Open question** — Production and removal rates cannot be recovered from one length.
- **First action** — Check time-of-day and turnover metadata in one genotype first.

## C3-H06 · Cone fuel limitation

F2 context · prior P3/P4 reanalyses, mediation untested. [PMID 25957687](https://pubmed.ncbi.nlm.nih.gov/25957687/) · [PMID 27050517](https://pubmed.ncbi.nlm.nih.gov/27050517/) · [PMID 36736930](https://pubmed.ncbi.nlm.nih.gov/36736930/)

- **Prediction** — At matched local oxygen and supply, uptake and labeled carbon incorporation drop before cone current or density.
- **Refutation** — Preserved calibrated uptake and utilization through current loss with deficits tracking oxidative burden alone.
- **Assay** — Paired cone-resolved tracer uptake, lipid incorporation, local oxygen, oxidative damage and photopic current.
- **Unit and confounding** — Animal. Region, genotype, feeding state, RPE transport and rod density.
- **Open question** — RNA gives no flux. A later oxygen result cannot mediate an earlier P21 observation by itself.
- **First action** — Locate matched carbon and function measurements before any pathway attribution.

## C3-H07 · Microglial clearance

Literature only · no project F1–F4 test of this pathway. [PMID 26139610](https://pubmed.ncbi.nlm.nih.gov/26139610/) · [PMID 31209071](https://pubmed.ncbi.nlm.nih.gov/31209071/)

- **Prediction** — At equal debris burden, fewer viable targets engulfed predicts higher subsequent counts and function.
- **Refutation** — No preservation of functional cells after verified reduction of viable uptake with clearance matched.
- **Assay** — Longitudinal viability, engulfment, debris, counts and electrical responses at the early rod stage.
- **Unit and confounding** — Animal. Injury before imaging, debris load, litter, stage and field selection.
- **Open question** — Engulfment of early rods cannot explain later cone loss without another link.
- **First action** — Check pre-engulfment viability and time alignment in existing recordings.

## C3-H08 · Reversible dysfunction

F2 context · prior P5 and separate published observations, no same-cell test. [PMID 27050517](https://pubmed.ncbi.nlm.nih.gov/27050517/) · [PMID 20576849](https://pubmed.ncbi.nlm.nih.gov/20576849/) · [PMID 39207297](https://pubmed.ncbi.nlm.nih.gov/39207297/)

- **Prediction** — The same tracked viable cone regains an outer segment and native stimulus-locked photocurrent before any increase in cell number.
- **Refutation** — Returning responses map exclusively to other lineages or bypass channels despite adequate tracking and sensitivity.
- **Assay** — Repeated cell registration with viability, segments, native current and downstream output, stages analyzed separately.
- **Unit and confounding** — Animal. Motion, tracking dropout, adaptation, disease stage and circuit remodeling.
- **Open question** — Last recoverable stage, duration and perceptual relevance. Optogenetic bypass does not demonstrate native recovery.
- **First action** — Look for repeated co-registered structure and current in one model.

## C3-H09 · Regeneration or preservation

Literature only · no project F1–F4 test of regeneration. [PMID 40133314](https://pubmed.ncbi.nlm.nih.gov/40133314/) · [PMID 39060177](https://pubmed.ncbi.nlm.nih.gov/39060177/)

- **Prediction** — New lineage-confirmed neurons with mature synapses contribute stimulus-timed output beyond the trajectory of surviving cells.
- **Refutation** — Early neuronal markers persist without synaptic transmission while old cells account for measured output.
- **Assay** — Longitudinal lineage, synapse and circuit records, including glial support and pre-existing cell counts.
- **Unit and confounding** — Animal. Label leakage, baseline reserve, stage, follow-up and integration time.
- **Open question** — Durability and function in humans. A transient gain cannot establish a slower decline.
- **First action** — Audit lineage specificity and slope data before interpreting marker counts.

## Transfer boundaries

The [targeted RHO disagreement](../../phase5/continuation/NEGATIVE_RESULTS.md#L7) and
[OCT-980 access block](../../phase5/FINAL_STATUS.csv#L35) do not predict responses in a person.
[USH2A organoids](../../matrix/TISSUE.md#L36) share background and controls. The separate
[progression exercise](../../matrix/PROGRESSION.md#L3) has zero clinical participants.
[Origins P2–P5](../../origins/SCIENTIFIC_REPORT.md#L1) and the [cone review](../../origins/CONES_TRANSITION.md#L3)
provide separate structural, metabolic and transition evidence. PRPH2 disc formation, a PROX1 lineage
claim, photosensitization of residual circuitry and restoration of native cone physiology require
different controls. OCT thickness, transcription, energy stores, electrical response, circuit transmission
and useful visual performance are distinct endpoints. A level gain with unchanged subsequent slope
does not establish preservation. A failed observation over one window cannot establish irreversibility.
