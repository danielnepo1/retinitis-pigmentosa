# C5-ARTIFACT/1 · does the fall of cone transcripts in bulk retina outlast the fall of cone markers?

**F2, exploratory.** A retrospective reading of public tables collected by others. It promotes no evidence and changes no gate: G4, G6 and D02 stay as they were, and D03 stays F2.

Each animal's cone phototransduction signal is divided by its cone marker signal, both relative to the wild-type mean of the same table. P is the phototransduction index, C the marker index and A = P − C, all in log2. A group difference counts as separated when its exact two-sided permutation p is at or below the threshold of the design.

## Verdict per contrast

| Dataset | Contrast | n model, control | Stage tier | Δ P | Δ C | Δ A | p of A | Threshold | Fraction remaining | Verdict | Basis | Identity-only markers | Stable without each marker |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSE3249 | Rpe65-/- vs wild type at 2 months | 3, 3 | REPORTED | -1.091 | -1.112 | +0.021 | 4/5 | 1/10 | -0.020 | **ARTIFACT** | explained | ARTIFACT (explained) | yes |
| GSE3249 | Rpe65-/- vs wild type at 4 months | 3, 3 | REPORTED | -0.982 | -1.054 | +0.072 | 9/10 | 1/10 | -0.073 | **ARTIFACT** | explained | INDETERMINATE (partial) | yes |
| GSE3249 | Rpe65-/- vs wild type at 6 months | 3, 3 | REPORTED | -0.973 | -1.146 | +0.173 | 3/10 | 1/10 | -0.178 | **ARTIFACT** | explained | INDETERMINATE (partial) | yes |
| GSE94534 | rd10 vs wild type at P30 | 3, 3 | LATER | +0.557 | +0.806 | -0.248 | 3/10 | 1/10 | not estimated | **INDETERMINATE** | not_down | INDETERMINATE (not_down) | yes |
| GSE156533 | Rho P23H/WT vs wild-type littermates at P90 | 4, 3 | LATER | +0.376 | +0.397 | -0.021 | 6/7 | 1/20 | not estimated | **INDETERMINATE** | not_down | INDETERMINATE (not_down) | yes |
| GSE200621 | rd10 with saline vs wild type at P28 | 3, 3 | LATER | +0.282 | +0.033 | +0.249 | 1/10 | 1/10 | not estimated | **INDETERMINATE** | not_down | INDETERMINATE (not_down) | yes |
| GSE238216 | Rpe65-/- vs wild type at P64, base diet | 4, 4 | LATER | -1.862 | -1.701 | -0.160 | 6/35 | 1/20 | +0.086 | **ARTIFACT** | explained | INDETERMINATE (partial) | no |
| GSE281959 | not read | | | | | | | | | HELD | Held for the owner's decision. Not read. | | |

Contrasts: 4 ARTIFACT, 0 SURVIVES, 3 INDETERMINATE. Datasets held and not read: 1.

## Verdict per dataset

A dataset takes the verdict that all its contrasts share. If they differ it is INDETERMINATE (contrasts_disagree).

| Dataset | Verdict | Basis | Verdicts of its contrasts |
|---|---|---|---|
| GSE3249 | **ARTIFACT** | every contrast | Rpe65-/- vs wild type at 2 months: ARTIFACT (explained); Rpe65-/- vs wild type at 4 months: ARTIFACT (explained); Rpe65-/- vs wild type at 6 months: ARTIFACT (explained) |
| GSE94534 | **INDETERMINATE** | every contrast | rd10 vs wild type at P30: INDETERMINATE (not_down) |
| GSE156533 | **INDETERMINATE** | every contrast | Rho P23H/WT vs wild-type littermates at P90: INDETERMINATE (not_down) |
| GSE200621 | **INDETERMINATE** | every contrast | rd10 with saline vs wild type at P28: INDETERMINATE (not_down) |
| GSE238216 | **ARTIFACT** | every contrast | Rpe65-/- vs wild type at P64, base diet: ARTIFACT (explained) |
| GSE281959 | HELD | not read | |

## Overview

Counted from the result.

- Down and separated before adjustment (4 of 7 contrasts): GSE3249, Rpe65-/- vs wild type at 2 months; GSE3249, Rpe65-/- vs wild type at 4 months; GSE3249, Rpe65-/- vs wild type at 6 months; GSE238216, Rpe65-/- vs wild type at P64, base diet.
- Not down (3): GSE94534, rd10 vs wild type at P30 (Δ P +0.557); GSE156533, Rho P23H/WT vs wild-type littermates at P90 (Δ P +0.376); GSE200621, rd10 with saline vs wild type at P28 (Δ P +0.282).
- Not feasible (0): none.
- The identity-only markers give another verdict than the main reading in: GSE3249, Rpe65-/- vs wild type at 4 months (INDETERMINATE, partial); GSE3249, Rpe65-/- vs wild type at 6 months (INDETERMINATE, partial); GSE238216, Rpe65-/- vs wild type at P64, base diet (INDETERMINATE, partial).
- Not stable when one marker is left out: GSE238216, Rpe65-/- vs wild type at P64, base diet.
- The NNLS residual differs from A in sign or in separation in: GSE3249, Rpe65-/- vs wild type at 2 months; GSE3249, Rpe65-/- vs wild type at 4 months; GSE3249, Rpe65-/- vs wild type at 6 months; GSE238216, Rpe65-/- vs wild type at P64, base diet.
- Cone markers, log2 model over control, in GSE3249, Rpe65-/- vs wild type at 2 months: Arr3 -1.961, Rxrg -0.221, Gnat2 -1.479, Pde6h -1.408.
- Cone markers, log2 model over control, in GSE3249, Rpe65-/- vs wild type at 4 months: Arr3 -1.264, Rxrg -0.231, Gnat2 -1.569, Pde6h -1.598.
- Cone markers, log2 model over control, in GSE3249, Rpe65-/- vs wild type at 6 months: Arr3 -1.427, Rxrg -0.224, Gnat2 -1.774, Pde6h -1.840.
- Cone markers, log2 model over control, in GSE238216, Rpe65-/- vs wild type at P64, base diet: Arr3 -2.475, Rxrg -0.326, Gnat2 -2.288, Pde6h -4.172.

## After the run

Written after the values were read. Nothing in this section is part of the pre-registration.

Deviations from the plan: none.

**Scale of GSE3249.** The series record gives the processing as "CGOS Acquisition, RMA normalization". The values of the pinned series matrix are not log2 intensities. Over 45,101 probe sets and 18 samples the minimum is 0.01, the median 0.832 and the maximum 116.39. The median of a probe set over the 18 samples is 1 to within 0.000001 for 24,504 probe sets and is never above 1.0000002. No value is below 0.01 and 1,482 values equal 0.01. That is the shape of a scaling per probe set with a floor, which the record does not describe. The format rule of the plan (log2 when the maximum is at most 32, else linear) read the values as linear, as written before they were seen. Each index divides a gene by its own control mean, so for a gene with one probe set a scale per probe set cancels. For a gene with several probe sets the plan takes their plain mean, which after such a scaling weighs each probe set equally. No value of a probe set used sits at the floor. The probe sets of one gene agree in sign for Arr3, Pde6h and Opn1sw at all three ages. The two probe sets of Slc24a2 disagree in sign at 4 and 6 months, and one of them (1453885_at) is weak. Nothing was changed after seeing this.

**Paper of GSE3249.** The plan and the series matrix name PubMed record 17012256 as the publication of the series. The third novelty search returned the same record, so the authors' own reading of these arrays is quoted under Novelty.

**Cohort table of this cycle.** Four of the five series read here are rows of manifests/cycle5/COHORT_ELIGIBILITY.csv under their BioProject numbers (PRJNA371448, PRJNA658272, PRJNA825553, PRJNA998380), and GSE238216 is also an alias of its row GSE238218. That table classes all of them INELIGIBLE and none carries a reserve mark. Its column outcomes_opened says no for them, which was true when the table was written. Their processed bulk tables have now been read. The table is a frozen record and was not edited.

**Custody.** The plan, the reference, the analysis module and its tests are byte for byte as committed in 42b3fe8: the first eight lines of manifests/cycle5/artifact/artifact.sha256 did not change. The overview and this section are written by a separate module added after the run, retina_cycle5/artifact_page.py, which computes no index and no verdict. A second run of the analysis on the pinned tables gave result.json byte for byte (sha256 26a278a01f312d92f1b94725260100cc3f569a4fd1f4544f9a263fde454dfe4e).

What the result says and what it does not say:

- Rpe65-/- (GSE3249 at 2, 4 and 6 months; GSE238216 at P64). The cone outcome fell, and the four cone markers fell by about as much: Δ A lies between -0.160 and +0.173 where Δ P lies between -0.973 and -1.862, and A is not separated in any of the four. The rule gives ARTIFACT in all four contrasts. For these tables the answer to the question of the study is no: the fall of cone phototransduction transcripts does not outlast the fall of the cone markers.
- What ARTIFACT does not say. Arr3, Gnat2 and Pde6h are themselves genes of the cone cascade. A table of whole retina cannot tell fewer cones from the same cones with their whole cone programme turned down. The verdict says that the outcome set adds no fall beyond the markers. It does not count cones.
- The sign of the residual depends on Rxrg. Rxrg moved far less than the other three markers in all four contrasts (Overview). With Rxrg left out, A is positive and separated in all four: the outcome fell less than Arr3, Gnat2 and Pde6h. With the two identity markers alone (Arr3, Rxrg), A is negative in all four and separated in three, which the rule calls INDETERMINATE, partial. Whether Rxrg counts cones in whole retina is not settled here: the reference holds 85 Rxrg counts, 71 of them in cones, and no series has cone counts from the same animals.
- GSE238216 is the weakest of the four. It is the one contrast that is not stable when one marker is left out (without Arr3 or without Pde6h it becomes INDETERMINATE, partial), and its NNLS residual is negative and separated while A is not.
- rd10 (GSE94534 at P30, GSE200621 at P28) and Rho P23H/WT (GSE156533 at P90). The cone outcome was not lower per million than in controls, so the rule stops at INDETERMINATE, not_down. Rod markers fell in all three and the cone markers rose against them (rod controls in the per-contrast tables). This is the effect the plan lists among its limits: scaling by the column total raises every surviving gene when rods die. In these tables the loss of rods therefore works against a fall of cone transcripts per million. The stress record had a change of cone fraction imitating one.
- The markers did not move together where rods are lost. In GSE94534 Arr3 rose by +1.636 and Gnat2 by +0.143. The marker index is then an average of genes that disagree, and it is no clean count of cones in these tables either.
- No consistent residual where the outcome was not down. The rule does not grade A there. For the record, with four markers the two rd10 series give Δ A of opposite sign (-0.248 and +0.249) and the P23H series gives -0.021. The groups of GSE200621 also differ by an intravitreal injection.
- No contrast is SURVIVES. Nothing here supports a fall of cone phototransduction transcripts inside surviving cones, and nothing here excludes one. D02 stays BLOCKED, G4 and G6 stay as they were, D03 stays F2.

## Novelty

- **reported before**: Adjusting cone transcripts for the loss of cones. Hassall 2020 normalised PCR to a cone reporter in Rho-/- mice for that purpose.
- **reported before**: Reading the fall of cone phototransduction genes in Rpe65-/- whole retina as a loss of cones. The paper of GSE3249 says so (Cottet 2006), and Znoiko 2005 reports the fall together with cone loss.
- **unknown**: A per-animal ratio of cone outcome genes to cone markers, with exact permutation tests, across public whole-retina tables of several models. None of the 40 records read does this.

Three searches cannot show that something was never published, so the third label is unknown and not new. No claim of novelty is made for any part of this study.

The searches, as run:

- `retina AND (deconvolution OR "cell type composition" OR "cellular composition" OR "cell composition") AND (degeneration OR "retinitis pigmentosa") AND (bulk OR microarray OR "RNA-seq" OR transcriptome)`: 11 matched, 11 returned
- `cone AND (opsin OR phototransduction) AND (mRNA OR transcript OR expression) AND ("cone number" OR "cone loss" OR "cone density" OR "number of cones") AND (normalized OR "per cone" OR adjusted) AND (Rpe65 OR rd10 OR rd1 OR P23H OR "retinitis pigmentosa")`: 27 matched, 20 returned
- `Rpe65 AND cone AND (opsin OR phototransduction) AND (mRNA OR transcript OR "gene expression") AND (downregulation OR "down-regulation" OR decreased OR reduced)`: 12 matched, 12 returned

According to PubMed: 43 records returned, 40 unique (three appear in two searches). The second search matched 27 and returned 20, so seven matched records were not seen, and PubMed reported that it could not search two of its phrases as written ("number of cones", "per cone"). Read for each of the 40: the title, the opening of the abstract, and the first abstract sentences (up to five) that match a list of terms about normalisation, cone number, composition and transcripts. Twelve abstracts were read whole. No full text was read. The 11 records of the first search are about macular degeneration and choroidal neovascularisation (6), a deconvolution method (2), glaucoma, myopia and FGF21 deficiency (1 each). None adjusts cone transcripts in a model of retinitis pigmentosa. The closest records:

- Hassall et al., Int J Mol Sci 2020 (PMID 32842706, [doi:10.3390/ijms21176055](https://doi.org/10.3390/ijms21176055)): Rho-/- mouse. "To account for gene expression changes attributed to loss of cone photoreceptor cells, we normalized PCR in the remaining number of cones to a cone cell reporter (OPN1-GFP)." A fall of Crx "preceded a significant downregulation in cone opsin transcripts that coincided with declining cone function". One model, PCR, a reporter in place of marker transcripts.
- Cottet et al., FASEB J 2006 (PMID 17012256, [doi:10.1096/fj.06-6211com](https://doi.org/10.1096/fj.06-6211com)): The paper of GSE3249: arrays of Rpe65-/- retina at 2, 4 and 6 months. "Cone-specific phototransduction genes are strongly decreased, reflecting early loss of cones." The ARTIFACT verdict on these arrays agrees with the authors' reading.
- Znoiko et al., Invest Ophthalmol Vis Sci 2005 (PMID 15790918, [doi:10.1167/iovs.04-0653](https://doi.org/10.1167/iovs.04-0653)): Rpe65-/- mouse. Cone opsin and cone transducin alpha mRNA decreased while rhodopsin mRNA did not, with "significant cone loss in both the central and ventral retina between 2 and 3 weeks of age". In the authors' words, "the expression of cone-specific genes is downregulated and is accompanied by cone degeneration at early ages".
- Zhang et al., J Neurosci 2008; a correction was published in J Neurosci 2008;28(45):11741 (PMID 18400900, [doi:10.1523/JNEUROSCI.0317-08.2008](https://doi.org/10.1523/JNEUROSCI.0317-08.2008)): Lrat-/- and Rpe65-/- retina at postnatal day 15, before the onset of ventral and central cone degeneration. Protein of cone transducin alpha and of cone PDE6 alpha-prime was reduced, "whereas their transcript levels were unchanged, suggesting posttranslational degradation".
- Sato et al., Exp Eye Res 2010 (PMID 20398652, [doi:10.1016/j.exer.2010.03.020](https://doi.org/10.1016/j.exer.2010.03.020)): Rpe65-/- mouse. "expression of M-opsin mRNA in Rpe65(-/-) mice did not differ significantly from that in wild-type mice at 3 and 5 weeks", while M-opsin protein was not observed. A report of no fall of one cone transcript in this model at those ages.

## Not checked

- Cone counts. No series in the screen has cone counts from the animals that gave the RNA, so no marker was tested as a count of cones.
- GSE281959. It is held in the plan and was not read.
- Another scale for the three not_down tables, for example cone transcripts per transcript of cells other than rods. That question was not pre-registered and was not opened.
- The screen had one reader. GEO's own search and ArrayExpress could not be reached from this environment (manifests/cycle5/artifact/screen.json, blocks), so series outside the BioProject catalogue route were not seen.
- Full texts of the 40 PubMed records, and the seven records that the second search matched and did not return.
- Probe-set annotation of the array beyond the platform table that the plan pins. Cnga3 has no probe set on it, so the array outcome set has six genes.
- How many animals one sample holds in GSE3249 and GSE94534. The records do not say.
- An independent review, a second analyst and a rerun in the reference container.

## What each verdict means

- ARTIFACT: the fall of the cone phototransduction index is matched by the fall of the cone markers. Less than half of it remains after the division and what remains is not separated from the controls. It does not show that a surviving cone expresses these genes normally: a cone that lowers markers and phototransduction genes together gives the same bulk result.
- SURVIVES: at least half of the fall remains after the division and it is separated from the controls. It is a fall beyond the cone markers in bulk tissue. It does not show a fall inside each cone: the loss of one cone subtype, or a marker that rises per cone, can give the same result.
- INDETERMINATE: the rule could not decide. The basis says why: not_down, partial, unresolved, infeasible or contrasts_disagree.

## What this reading cannot say

- Bulk tissue cannot tell fewer cones from cones that each hold less of every cone transcript. ARTIFACT means that no fall beyond the fall of the cone markers was found, and nothing more.
- Three of the four markers named by the owner (Arr3, Gnat2, Pde6h) take part in the cone light response. In the identity-only reading Arr3 is still cone arrestin; only Rxrg is outside the cascade.
- A marker can change per cell in disease. A marker that falls per cone hides a fall inside cones. A marker that rises per cone creates one.
- Three or four samples per group. With 3 against 3 only complete separation counts. ARTIFACT is not proof of absence: a residual under half of the fall cannot be told from none at this size.
- Scaling by the column total raises every surviving gene when rods die. P is read against that total, so the step 'down' is conservative. A is free of it.
- Arrays compress ratios near the background, which pulls P, C and A toward zero (GSE3249).
- The tier LATER rests on a source from another study and assumes that the decrease persists at the sampled age.
- Sex, batch, strain background and time of day are not modelled.
- A verdict describes one table of one study in the mouse. It says nothing about human retinas, about a diagnosis or about a treatment.

## GSE3249 · Rpe65-/- vs wild type at 2 months

Values: linear values. Stage source: PMID:17012256, sampled at 2 months. Smallest p of the design: 1/10.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| GSM70908 | control | -0.117 | -0.090 | -0.027 | 0.9395 | 0.0284 | -0.171 | -0.167 | -0.045 |
| GSM70909 | control | +0.044 | +0.074 | -0.029 | 1.0523 | 0.0279 | +0.115 | +0.115 | -0.016 |
| GSM70910 | control | +0.066 | +0.012 | +0.054 | 1.0082 | 0.0277 | +0.041 | +0.038 | +0.058 |
| GSM70899 | case | -1.163 | -1.181 | +0.018 | 0.4410 | 0.0114 | -0.502 | -0.180 | -0.246 |
| GSM70900 | case | -0.960 | -1.144 | +0.185 | 0.4524 | 0.0131 | -0.588 | -0.269 | -0.044 |
| GSM70901 | case | -1.157 | -1.016 | -0.141 | 0.4945 | 0.0132 | -0.539 | -0.374 | -0.387 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | -1.091 | 1/10 | yes |
| Cone markers, C | -1.112 | 1/10 | yes |
| Adjusted, A = P − C | +0.021 | 4/5 | no |
| Rod markers | -0.538 | 1/10 | yes |
| Rod phototransduction | -0.269 | 1/10 | yes |
| Rod phototransduction over rod markers | +0.269 | 1/10 | yes |
| Rod phototransduction over cone markers | +0.843 | 1/10 | yes |
| Cone markers over rod markers | -0.574 | 1/10 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.224 | 1/5 | no |

Identity-only markers (Arr3, Rxrg): Δ A -0.315, p 2/5, ARTIFACT (explained). Without each marker in turn: Arr3 -0.176 ARTIFACT; Rxrg +0.521 ARTIFACT; Gnat2 -0.080 ARTIFACT; Pde6h -0.061 ARTIFACT.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 1.6212 | -1.961 |
| Rxrg | cone_markers | used | 1.4342 | -0.221 |
| Gnat2 | cone_markers | used | 1.6831 | -1.479 |
| Pde6h | cone_markers | used | 1.6063 | -1.408 |
| Opn1sw | cone_outcome | used | 3.0885 | -3.276 |
| Opn1mw | cone_outcome | used | 1.4651 | -0.918 |
| Pde6c | cone_outcome | used | 1.7120 | -1.766 |
| Cnga3 | cone_outcome | missing | not estimated | not estimated |
| Cngb3 | cone_outcome | used | 1.4914 | -0.772 |
| Gngt2 | cone_outcome | used | 1.1602 | -0.551 |
| Slc24a2 | cone_outcome | used | 0.9923 | -0.680 |
| Nrl | rod_markers | used | 1.2469 | -0.439 |
| Nr2e3 | rod_markers | used | 1.2440 | -0.653 |
| Gnat1 | rod_outcome | used | 1.1711 | -0.293 |
| Cnga1 | rod_outcome | used | 1.1597 | -0.392 |
| Cngb1 | rod_outcome | used | 1.1245 | -0.363 |
| Pde6a | rod_outcome | used | 1.0949 | -0.031 |
| Gngt1 | rod_outcome | used | 1.1208 | -0.110 |
| Slc24a1 | rod_outcome | used | 1.3090 | -0.495 |
| Vsx2 | other_signature | used | 0.7061 | +0.391 |
| Trpm1 | other_signature | used | 0.5156 | +0.852 |
| Grm6 | other_signature | missing | not estimated | not estimated |
| Slc1a3 | other_signature | used | 0.9875 | +0.265 |
| Gad1 | other_signature | used | 0.9429 | +0.101 |
| Tfap2b | other_signature | used | 0.9436 | +0.221 |
| Rbpms | other_signature | used | 0.7124 | +0.851 |

## GSE3249 · Rpe65-/- vs wild type at 4 months

Values: linear values. Stage source: PMID:17012256, sampled at 4 months. Smallest p of the design: 1/10.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| GSM70911 | control | +0.031 | +0.126 | -0.095 | 1.0911 | 0.0300 | -0.097 | +0.001 | -0.111 |
| GSM70912 | control | -0.043 | -0.258 | +0.215 | 0.8364 | 0.0260 | -0.133 | -0.130 | +0.214 |
| GSM70913 | control | +0.011 | +0.101 | -0.090 | 1.0725 | 0.0277 | +0.206 | +0.118 | -0.073 |
| GSM70902 | case | -1.158 | -1.377 | +0.219 | 0.3851 | 0.0086 | -0.262 | -0.219 | -0.045 |
| GSM70903 | case | -0.742 | -0.869 | +0.126 | 0.5477 | 0.0160 | -0.384 | -0.371 | -0.008 |
| GSM70904 | case | -1.047 | -0.946 | -0.100 | 0.5190 | 0.0131 | -0.343 | -0.424 | -0.290 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | -0.982 | 1/10 | yes |
| Cone markers, C | -1.054 | 1/10 | yes |
| Adjusted, A = P − C | +0.072 | 9/10 | no |
| Rod markers | -0.321 | 1/10 | yes |
| Rod phototransduction | -0.334 | 1/10 | yes |
| Rod phototransduction over rod markers | -0.013 | 1 | no |
| Rod phototransduction over cone markers | +0.719 | 1/10 | yes |
| Cone markers over rod markers | -0.732 | 1/10 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.124 | 3/5 | no |

Identity-only markers (Arr3, Rxrg): Δ A -0.448, p 1/10, INDETERMINATE (partial). Without each marker in turn: Arr3 +0.006 ARTIFACT; Rxrg +0.495 ARTIFACT; Gnat2 -0.067 ARTIFACT; Pde6h -0.073 ARTIFACT.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 1.6380 | -1.264 |
| Rxrg | cone_markers | used | 0.9964 | -0.231 |
| Gnat2 | cone_markers | used | 1.6029 | -1.569 |
| Pde6h | cone_markers | used | 1.5748 | -1.598 |
| Opn1sw | cone_outcome | used | 2.4889 | -3.709 |
| Opn1mw | cone_outcome | used | 1.6547 | -1.173 |
| Pde6c | cone_outcome | used | 1.9219 | -2.246 |
| Cnga3 | cone_outcome | missing | not estimated | not estimated |
| Cngb3 | cone_outcome | used | 1.4120 | -0.795 |
| Gngt2 | cone_outcome | used | 1.1952 | -0.829 |
| Slc24a2 | cone_outcome | used | 0.6277 | +0.251 |
| Nrl | rod_markers | used | 1.1464 | -0.360 |
| Nr2e3 | rod_markers | used | 1.1860 | -0.298 |
| Gnat1 | rod_outcome | used | 1.0610 | -0.183 |
| Cnga1 | rod_outcome | used | 1.2018 | -0.340 |
| Cngb1 | rod_outcome | used | 1.2000 | -0.280 |
| Pde6a | rod_outcome | used | 1.2178 | -0.522 |
| Gngt1 | rod_outcome | used | 1.1432 | -0.238 |
| Slc24a1 | rod_outcome | used | 1.2290 | -0.480 |
| Vsx2 | other_signature | used | 0.9983 | +0.175 |
| Trpm1 | other_signature | used | 0.9507 | -0.291 |
| Grm6 | other_signature | missing | not estimated | not estimated |
| Slc1a3 | other_signature | used | 0.8753 | +0.646 |
| Gad1 | other_signature | used | 0.9327 | +0.145 |
| Tfap2b | other_signature | used | 1.0605 | +0.126 |
| Rbpms | other_signature | used | 0.8087 | +0.635 |

## GSE3249 · Rpe65-/- vs wild type at 6 months

Values: linear values. Stage source: PMID:17012256, sampled at 6 months. Smallest p of the design: 1/10.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| GSM70914 | control | +0.124 | +0.239 | -0.116 | 1.1805 | 0.0330 | +0.023 | +0.106 | -0.097 |
| GSM70915 | control | -0.107 | -0.150 | +0.043 | 0.9013 | 0.0246 | +0.064 | +0.022 | +0.042 |
| GSM70916 | control | -0.027 | -0.123 | +0.096 | 0.9182 | 0.0262 | -0.092 | -0.138 | +0.075 |
| GSM70905 | case | -1.132 | -1.326 | +0.194 | 0.3989 | 0.0102 | -0.439 | -0.278 | -0.045 |
| GSM70906 | case | -0.729 | -1.123 | +0.394 | 0.4590 | 0.0121 | -0.402 | -0.247 | +0.189 |
| GSM70907 | case | -1.068 | -1.023 | -0.045 | 0.4921 | 0.0146 | -0.623 | -0.315 | -0.243 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | -0.973 | 1/10 | yes |
| Cone markers, C | -1.146 | 1/10 | yes |
| Adjusted, A = P − C | +0.173 | 3/10 | no |
| Rod markers | -0.487 | 1/10 | yes |
| Rod phototransduction | -0.277 | 1/10 | yes |
| Rod phototransduction over rod markers | +0.210 | 1/10 | yes |
| Rod phototransduction over cone markers | +0.869 | 1/10 | yes |
| Cone markers over rod markers | -0.659 | 1/10 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.039 | 9/10 | no |

Identity-only markers (Arr3, Rxrg): Δ A -0.443, p 1/10, INDETERMINATE (partial). Without each marker in turn: Arr3 +0.090 ARTIFACT; Rxrg +0.692 ARTIFACT; Gnat2 +0.016 ARTIFACT; Pde6h -0.001 ARTIFACT.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 1.4360 | -1.427 |
| Rxrg | cone_markers | used | 1.0721 | -0.224 |
| Gnat2 | cone_markers | used | 1.4205 | -1.774 |
| Pde6h | cone_markers | used | 1.3888 | -1.840 |
| Opn1sw | cone_outcome | used | 3.0955 | -3.956 |
| Opn1mw | cone_outcome | used | 1.4368 | -1.309 |
| Pde6c | cone_outcome | used | 1.8216 | -2.504 |
| Cnga3 | cone_outcome | missing | not estimated | not estimated |
| Cngb3 | cone_outcome | used | 0.9860 | -0.702 |
| Gngt2 | cone_outcome | used | 1.0163 | -0.328 |
| Slc24a2 | cone_outcome | used | 0.6345 | +0.026 |
| Nrl | rod_markers | used | 1.1037 | -0.400 |
| Nr2e3 | rod_markers | used | 1.3450 | -0.575 |
| Gnat1 | rod_outcome | used | 1.0801 | -0.216 |
| Cnga1 | rod_outcome | used | 1.2232 | -0.340 |
| Cngb1 | rod_outcome | used | 1.0735 | -0.250 |
| Pde6a | rod_outcome | used | 1.0914 | -0.248 |
| Gngt1 | rod_outcome | used | 0.9803 | -0.229 |
| Slc24a1 | rod_outcome | used | 1.1177 | -0.406 |
| Vsx2 | other_signature | used | 1.1014 | +0.130 |
| Trpm1 | other_signature | used | 1.3267 | -0.765 |
| Grm6 | other_signature | missing | not estimated | not estimated |
| Slc1a3 | other_signature | used | 0.6140 | +0.660 |
| Gad1 | other_signature | used | 1.0172 | +0.084 |
| Tfap2b | other_signature | used | 0.8166 | +0.416 |
| Rbpms | other_signature | used | 0.7336 | +0.755 |

## GSE94534 · rd10 vs wild type at P30

Values: share of the column total. Stage source: KAR-06, sampled at P30. Smallest p of the design: 1/10.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| WT-1_Counts | control | -0.108 | +0.069 | -0.177 | 1.0491 | 0.0270 | +0.126 | -0.085 | -0.176 |
| WT-4_Counts | control | +0.098 | +0.167 | -0.069 | 1.1231 | 0.0347 | -0.144 | +0.002 | -0.055 |
| WT-23_Counts | control | +0.002 | -0.273 | +0.275 | 0.8278 | 0.0227 | +0.006 | +0.079 | +0.256 |
| Rd10-3_Counts | case | +0.656 | +0.826 | -0.169 | 1.7724 | 0.0990 | -2.431 | -1.989 | -0.187 |
| Rd10-4_Counts | case | +0.461 | +0.873 | -0.412 | 1.8314 | 0.0965 | -2.143 | -1.941 | -0.421 |
| Rd10-5_Counts | case | +0.547 | +0.683 | -0.136 | 1.6053 | 0.0810 | -1.696 | -1.405 | -0.156 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | +0.557 | 1/10 | yes |
| Cone markers, C | +0.806 | 1/10 | yes |
| Adjusted, A = P − C | -0.248 | 3/10 | no |
| Rod markers | -2.086 | 1/10 | yes |
| Rod phototransduction | -1.777 | 1/10 | yes |
| Rod phototransduction over rod markers | +0.309 | 1/10 | yes |
| Rod phototransduction over cone markers | -2.583 | 1/10 | yes |
| Cone markers over rod markers | +2.892 | 1/10 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.263 | 1/5 | no |

Identity-only markers (Arr3, Rxrg): Δ A -0.600, p 1/10, INDETERMINATE (not_down). Without each marker in turn: Arr3 +0.198 INDETERMINATE; Rxrg -0.389 INDETERMINATE; Gnat2 -0.414 INDETERMINATE; Pde6h -0.308 INDETERMINATE.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 70.7807 | +1.636 |
| Rxrg | cone_markers | used | 8.8883 | +0.271 |
| Gnat2 | cone_markers | used | 277.9692 | +0.143 |
| Pde6h | cone_markers | used | 170.6286 | +0.610 |
| Opn1sw | cone_outcome | used | 678.7588 | -0.172 |
| Opn1mw | cone_outcome | used | 285.0971 | +0.797 |
| Pde6c | cone_outcome | used | 121.6465 | +0.843 |
| Cnga3 | cone_outcome | used | 24.5209 | +0.736 |
| Cngb3 | cone_outcome | used | 39.1725 | +0.577 |
| Gngt2 | cone_outcome | used | 105.4220 | +0.404 |
| Slc24a2 | cone_outcome | used | 147.4747 | +0.486 |
| Nrl | rod_markers | used | 2328.8490 | -2.308 |
| Nr2e3 | rod_markers | used | 675.0877 | -1.845 |
| Gnat1 | rod_outcome | used | 23485.9101 | -1.916 |
| Cnga1 | rod_outcome | used | 1500.7482 | -1.710 |
| Cngb1 | rod_outcome | used | 1096.8026 | -2.024 |
| Pde6a | rod_outcome | used | 3898.5302 | -1.436 |
| Gngt1 | rod_outcome | used | 1147.0260 | -1.466 |
| Slc24a1 | rod_outcome | used | 2466.8353 | -2.108 |
| Vsx2 | other_signature | used | 233.4362 | +0.812 |
| Trpm1 | other_signature | used | 277.4265 | +0.755 |
| Grm6 | other_signature | used | 89.8228 | +0.577 |
| Slc1a3 | other_signature | used | 370.9937 | +0.956 |
| Gad1 | other_signature | used | 383.9646 | +0.456 |
| Tfap2b | other_signature | used | 189.2739 | +0.457 |
| Rbpms | other_signature | used | 31.9493 | +0.359 |

## GSE156533 · Rho P23H/WT vs wild-type littermates at P90

Values: share of the column total. Stage source: TOM-06, sampled at P90. Smallest p of the design: 1/35.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| WT_7 | control | -0.092 | +0.020 | -0.112 | 1.0140 | 0.0305 | -0.087 | -0.070 | -0.109 |
| WT_9 | control | -0.017 | -0.138 | +0.121 | 0.9089 | 0.0251 | -0.021 | +0.025 | +0.108 |
| WT_12 | control | +0.102 | +0.107 | -0.006 | 1.0772 | 0.0284 | +0.101 | +0.042 | +0.003 |
| P23H_6 | case | +0.518 | +0.702 | -0.183 | 1.6262 | 0.0696 | -1.009 | -0.853 | -0.180 |
| P23H_8 | case | +0.382 | +0.320 | +0.063 | 1.2482 | 0.0496 | -0.870 | -0.723 | +0.054 |
| P23H_11 | case | +0.069 | -0.098 | +0.167 | 0.9344 | 0.0459 | -1.205 | -0.989 | +0.148 |
| P23H_13 | case | +0.526 | +0.650 | -0.124 | 1.5693 | 0.0593 | -0.669 | -0.558 | -0.116 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | +0.376 | 3/35 | no |
| Cone markers, C | +0.397 | 6/35 | no |
| Adjusted, A = P − C | -0.021 | 6/7 | no |
| Rod markers | -0.936 | 1/35 | yes |
| Rod phototransduction | -0.780 | 1/35 | yes |
| Rod phototransduction over rod markers | +0.156 | 1/35 | yes |
| Rod phototransduction over cone markers | -1.177 | 1/35 | yes |
| Cone markers over rod markers | +1.333 | 1/35 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.024 | 4/5 | no |

Identity-only markers (Arr3, Rxrg): Δ A -0.186, p 1/7, INDETERMINATE (not_down). Without each marker in turn: Arr3 +0.093 INDETERMINATE; Rxrg -0.034 INDETERMINATE; Gnat2 -0.084 INDETERMINATE; Pde6h -0.050 INDETERMINATE.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 399.0700 | +0.745 |
| Rxrg | cone_markers | used | 7.8782 | +0.361 |
| Gnat2 | cone_markers | used | 222.2595 | +0.180 |
| Pde6h | cone_markers | used | 100.5482 | +0.362 |
| Opn1sw | cone_outcome | used | 541.1286 | +0.167 |
| Opn1mw | cone_outcome | used | 214.3975 | +0.383 |
| Pde6c | cone_outcome | used | 76.3182 | +0.477 |
| Cnga3 | cone_outcome | used | 10.0304 | +0.484 |
| Cngb3 | cone_outcome | used | 8.1972 | +0.376 |
| Gngt2 | cone_outcome | used | 97.2798 | +0.368 |
| Slc24a2 | cone_outcome | used | 54.8498 | +0.420 |
| Nrl | rod_markers | used | 1743.4645 | -1.060 |
| Nr2e3 | rod_markers | used | 749.6044 | -0.801 |
| Gnat1 | rod_outcome | used | 14542.1431 | -0.793 |
| Cnga1 | rod_outcome | used | 942.9946 | -0.792 |
| Cngb1 | rod_outcome | used | 987.5482 | -0.767 |
| Pde6a | rod_outcome | used | 1433.9135 | -0.747 |
| Gngt1 | rod_outcome | used | 1019.5539 | -0.620 |
| Slc24a1 | rod_outcome | used | 660.9699 | -0.932 |
| Vsx2 | other_signature | used | 121.4516 | +0.359 |
| Trpm1 | other_signature | used | 277.2465 | +0.378 |
| Grm6 | other_signature | used | 63.8072 | +0.356 |
| Slc1a3 | other_signature | used | 178.5882 | +0.417 |
| Gad1 | other_signature | used | 226.9142 | +0.256 |
| Tfap2b | other_signature | used | 120.9154 | +0.310 |
| Rbpms | other_signature | used | 47.9987 | +0.338 |

## GSE200621 · rd10 with saline vs wild type at P28

Values: share of the column total. Stage source: KAR-06, sampled at P28. Smallest p of the design: 1/10.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| WT1_count | control | -0.057 | -0.036 | -0.021 | 0.9754 | 0.0273 | -0.013 | +0.011 | -0.024 |
| WT2_count | control | -0.026 | -0.113 | +0.087 | 0.9247 | 0.0258 | -0.017 | -0.019 | +0.076 |
| WT3_count | control | +0.079 | +0.137 | -0.058 | 1.0999 | 0.0307 | +0.029 | +0.008 | -0.046 |
| NS1_count | case | +0.424 | +0.108 | +0.316 | 1.0774 | 0.0462 | -1.276 | -1.522 | +0.280 |
| NS2_count | case | +0.166 | -0.133 | +0.299 | 0.9122 | 0.0368 | -1.141 | -1.439 | +0.255 |
| NS3_count | case | +0.253 | +0.114 | +0.139 | 1.0820 | 0.0475 | -1.487 | -1.854 | +0.088 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | +0.282 | 1/10 | yes |
| Cone markers, C | +0.033 | 1 | no |
| Adjusted, A = P − C | +0.249 | 1/10 | yes |
| Rod markers | -1.301 | 1/10 | yes |
| Rod phototransduction | -1.605 | 1/10 | yes |
| Rod phototransduction over rod markers | -0.304 | 1/10 | yes |
| Rod phototransduction over cone markers | -1.638 | 1/10 | yes |
| Cone markers over rod markers | +1.335 | 1/10 | yes |
| Cone phototransduction beyond the NNLS mixture | +0.206 | 1/10 | yes |

Identity-only markers (Arr3, Rxrg): Δ A +0.188, p 1/5, INDETERMINATE (not_down). Without each marker in turn: Arr3 +0.124 INDETERMINATE; Rxrg +0.396 INDETERMINATE; Gnat2 +0.185 INDETERMINATE; Pde6h +0.308 INDETERMINATE.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 92.9464 | -0.403 |
| Rxrg | cone_markers | used | 7.9708 | +0.403 |
| Gnat2 | cone_markers | used | 198.9394 | -0.187 |
| Pde6h | cone_markers | used | 141.8521 | +0.188 |
| Opn1sw | cone_outcome | used | 574.8827 | -0.397 |
| Opn1mw | cone_outcome | used | 202.3544 | -0.330 |
| Pde6c | cone_outcome | used | 101.7153 | +0.577 |
| Cnga3 | cone_outcome | used | 16.8780 | +0.323 |
| Cngb3 | cone_outcome | used | 20.0217 | +0.521 |
| Gngt2 | cone_outcome | used | 31.1688 | +0.312 |
| Slc24a2 | cone_outcome | used | 107.9979 | +0.636 |
| Nrl | rod_markers | used | 1695.7605 | -2.105 |
| Nr2e3 | rod_markers | used | 411.7530 | -0.779 |
| Gnat1 | rod_outcome | used | 14269.5388 | -1.950 |
| Cnga1 | rod_outcome | used | 688.7285 | -1.419 |
| Cngb1 | rod_outcome | used | 906.7988 | -1.529 |
| Pde6a | rod_outcome | used | 2906.5925 | -1.491 |
| Gngt1 | rod_outcome | used | 544.2132 | -1.464 |
| Slc24a1 | rod_outcome | used | 1560.2337 | -1.788 |
| Vsx2 | other_signature | used | 244.9060 | +0.608 |
| Trpm1 | other_signature | used | 215.5234 | +0.551 |
| Grm6 | other_signature | used | 111.9554 | +0.477 |
| Slc1a3 | other_signature | used | 230.6496 | +0.855 |
| Gad1 | other_signature | used | 386.6656 | +0.324 |
| Tfap2b | other_signature | used | 188.6936 | +0.490 |
| Rbpms | other_signature | used | 47.8001 | +0.815 |

## GSE238216 · Rpe65-/- vs wild type at P64, base diet

Values: share of the column total. Stage source: PMID:17012256, sampled at P64. Smallest p of the design: 1/35.

| Animal column | Group | P | C | A | Cone markers relative to wild type | Cone share of RNA, by NNLS | Rod markers | Rod phototransduction | NNLS residual |
|---|---|---|---|---|---|---|---|---|---|
| chip.WT_M1_y | control | +0.033 | -0.033 | +0.066 | 0.9777 | 0.0297 | -0.173 | -0.004 | +0.065 |
| chip.WT_M2_y | control | -0.097 | +0.032 | -0.128 | 1.0221 | 0.0303 | -0.094 | -0.050 | -0.132 |
| chip.WT_F3_y | control | -0.019 | -0.130 | +0.111 | 0.9136 | 0.0275 | -0.165 | +0.004 | +0.106 |
| chip.WT_F4_y | control | +0.077 | +0.120 | -0.043 | 1.0867 | 0.0252 | +0.361 | +0.047 | -0.034 |
| chip.RPE_CtF1 | case | -1.627 | -1.497 | -0.130 | 0.3542 | 0.0067 | -0.125 | -0.298 | -0.364 |
| chip.RPE_CtF2 | case | -1.826 | -1.718 | -0.108 | 0.3041 | 0.0050 | +0.023 | -0.075 | -0.369 |
| chip.RPE_CtM4 | case | -2.026 | -1.595 | -0.431 | 0.3311 | 0.0063 | +0.005 | -0.253 | -0.629 |
| chip.RPE_CtM5 | case | -1.974 | -2.008 | +0.034 | 0.2486 | 0.0030 | +0.030 | -0.265 | -0.302 |

| Reading | Δ (log2) | p | Separated |
|---|---|---|---|
| Cone phototransduction, P | -1.862 | 1/35 | yes |
| Cone markers, C | -1.701 | 1/35 | yes |
| Adjusted, A = P − C | -0.160 | 6/35 | no |
| Rod markers | +0.001 | 1 | no |
| Rod phototransduction | -0.222 | 1/35 | yes |
| Rod phototransduction over rod markers | -0.223 | 1/7 | no |
| Rod phototransduction over cone markers | +1.479 | 1/35 | yes |
| Cone markers over rod markers | -1.703 | 1/35 | yes |
| Cone phototransduction beyond the NNLS mixture | -0.417 | 1/35 | yes |

Identity-only markers (Arr3, Rxrg): Δ A -1.001, p 1/35, INDETERMINATE (partial). Without each marker in turn: Arr3 -0.347 INDETERMINATE; Rxrg +0.913 ARTIFACT; Gnat2 -0.311 ARTIFACT; Pde6h -0.510 INDETERMINATE.

| Gene | Set | State | Wild-type mean | log2 model over wild type |
|---|---|---|---|---|
| Arr3 | cone_markers | used | 269.2179 | -2.475 |
| Rxrg | cone_markers | used | 7.9662 | -0.326 |
| Gnat2 | cone_markers | used | 180.0001 | -2.288 |
| Pde6h | cone_markers | used | 153.4364 | -4.172 |
| Opn1sw | cone_outcome | used | 358.7157 | -5.300 |
| Opn1mw | cone_outcome | used | 144.5472 | -2.399 |
| Pde6c | cone_outcome | used | 142.5062 | -3.066 |
| Cnga3 | cone_outcome | used | 13.4842 | -2.429 |
| Cngb3 | cone_outcome | used | 31.4085 | -1.737 |
| Gngt2 | cone_outcome | used | 23.3124 | -0.957 |
| Slc24a2 | cone_outcome | used | 169.9736 | -0.736 |
| Nrl | rod_markers | used | 1697.8967 | -0.169 |
| Nr2e3 | rod_markers | used | 469.4870 | +0.124 |
| Gnat1 | rod_outcome | used | 12266.4155 | -0.161 |
| Cnga1 | rod_outcome | used | 1206.8527 | -0.395 |
| Cngb1 | rod_outcome | used | 962.5809 | -0.006 |
| Pde6a | rod_outcome | used | 3367.4977 | -0.267 |
| Gngt1 | rod_outcome | used | 1299.8834 | -0.372 |
| Slc24a1 | rod_outcome | used | 1763.7029 | -0.158 |
| Vsx2 | other_signature | used | 209.7444 | +0.558 |
| Trpm1 | other_signature | used | 281.9293 | -0.035 |
| Grm6 | other_signature | used | 91.4767 | +0.528 |
| Slc1a3 | other_signature | used | 246.0436 | +0.128 |
| Gad1 | other_signature | used | 324.9105 | +0.012 |
| Tfap2b | other_signature | used | 200.9085 | +0.004 |
| Rbpms | other_signature | used | 47.6077 | -0.280 |

## Held

GSE281959: registered in the plan with pinned table and contrasts, and not read. The same code runs on it if the owner releases it.

## Records

- Plan, written before any bulk value was read: `manifests/cycle5/artifact/plan.json`
- Marker reference from the wild-type animals of GSE183206: `manifests/cycle5/artifact/reference.json`
- Screen and reasons for exclusion: `manifests/cycle5/artifact/screen.json`, `SCREEN.csv`
- Result: `manifests/cycle5/artifact/result.json`
