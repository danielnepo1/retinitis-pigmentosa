# RHO · when surface expression and signalling differ

**In 34 human rhodopsin substitutions, 23 had a composite trafficking score of at least 0.70. Nine of these 23 presented a response less than 0.70 in Scott's light assay.** This observation contradicts a deterministic rule of agreement between the two assays in this selected panel. This relationship alone cannot establish an intrinsic signaling defect in the retinal protein. Chen's primary test is still blocked.

[Criteria](PROTOCOLS/CLINICAL_RHO.md) · [Scales](PROTOCOLS/RHO_SCALES.md) · [Subsequent sensitivity](PROTOCOLS/RHO_SENSITIVITY.md) · [Pairs of measures](../../../results/phase5_ext/rho/pairs.csv) · [Code](../../../scripts/phase5_ext/rho.py)

![Trafficking and activation in 34 missense substitutions and performance across three subsets](../../../results/phase5_ext/rho/function.png)

## The source that allowed a functional test

The [Scott study in Genetics](https://pubmed.ncbi.nlm.nih.gov/30514708/) provides a [public Table S2, CC BY 4.0](https://doi.org/10.25386/genetics.7414109.v1). It is another table, distinct from Chen's Dataset S02 and the major library of [Scott 2024](https://pubmed.ncbi.nlm.nih.gov/38324225/). We checked the activation values and ranges of all 34 missense substitutions against S2.2 of the [thesis by Benjamin M. Scott, Toronto, 2018](https://hdl.handle.net/1807/102948). These are the same measurements. In parallel, we recovered another panel selected from colonies in chapter 5 of the thesis. Both belong to the same lab and platform. Chen, Liu and Chang also coauthored Scott 2024. These libraries or their versions are not presumed to be independent.

**Targeted panel.** Of the 36 mutant lines we excluded V81Δ and Q344−, keeping both substitutions at position 164. Columns E and F contain raw mCherry fluorescence in the dark and in light. The G column provides light activation after discounting the vector and normalizing by the WT of each experiment. That's nine colonies per mutant. The article describes human RHO with 9-cis-retinal and a readout via a chimeric G protein and transcription in yeast. Normalized activation is neither the difference between the two raw means, a visual gain measure, nor a purified transducin rate. The difference in arbitrary units remains as a diagnosis. This panel does not completely separate the response to the ligand from the receptor amount itself.

**Selected colonies.** In tables S5.2–5.5 (pp. 222–225 of the thesis, pages 236–239 of the PDF), there are signal readings at six hours in three libraries with different selections. Visual extraction of printed numbers, without graphical interpolation. We used only colonies with one annotated missense substitution and no second substitution, even a synonymous one. Plasmid controls P23H do not count as selected colonies. We excluded I256L and G106R by explicit risk of mixing. The remaining 27 readings gave 24 substitution × table combinations and 23 substitutions after medians of G188E (four readings) and M216T (two tables). In S5.4 the source notes constitutive activity for M216T and T92I. High signal can incorporate this component. Successive rounds of a library do not provide biological replication.

We divided the signal by the median of the WT controls of plasmids of the table itself, without estimating the denominator by the WT colonies recovered by the selection. Control at S5.2 ranged from 5.8 to 9.9. The secondary analysis subtracts the median empty vector signal from the numerator and denominator. The drop of N15S below the vector produces a negative value on this scale, maintained without truncation. There is no CI per colony. [Extraction](../../../manifests/phase5_ext/rho_colonies.csv) · [Standardisation](../../../results/phase5_ext/rho/normalization.csv)

**Trafficking and pharmacological response.** The matrix of [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) was checked by hash and matched by human substitution in P08100 v250, sequence 1. T is the baseline composite of assays in HEK293T. All eligible substitutions have passed the reference check against 6,612 Phase 4 values. Data from [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/) and [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) are surface ratios +9-cis/Apo log2. The column of YC-001 is the difference for the vehicle of Manian. They are distinct assays, without pairing exposure or measurement of signaling before and after the drug. The result of [P23H with metformin in rodents](https://pubmed.ncbi.nlm.nih.gov/28065882/) illustrates the dissociation between trafficking and degeneration. There is no estimate of functional response to YC-001 or OCT-980.

## Agreement and disagreement

| Panel | Spearman ρ | Both <0.70 | T <0.70 and signal ≥0.70 | T ≥0.70 and signal <0.70 | Both ≥0.70 |
|---|---:|---:|---:|---:|---:|
| Directed | 0.677 | 10 | 1 | 9 | 14 |
| Colonies | 0.404 | 1 | 1 | 10 | 11 |
| Same colonies, background subtracted | 0.374 | 2 | 0 | 10 | 11 |

The descriptive cut of 0.70 came from the historical protocol. It does not define normality or pathogenicity. Among the nine discordant substitutions in the main direction, T4K, M39R, L125R, A164V and V345M continue with T−1.96 SE ≥0.70 and upper signal limit below 0.70. In M39R the first limit is 0.7016, very close to the cut. R135G has a T of 0.721 and activation of 0.01, but the T margin crosses the cut. D190N is the only case in the opposite direction on the directed panel and has both edges crossing the cut. The T-band assumes normal approximation and Scott's CI column is treated as the half-width. The subsequent verification does not control multiplicity and does not remove system differences. In the colonies, the extremes of the WT give 9 to 12 cases in the main direction, or 7 to 10 removing the two poor-growth entries. G188E changes quadrant when discounting vector. [Margins](../../../results/phase5_ext/rho/margins.csv) · [Scale](../../../results/phase5_ext/rho/scale.csv)

### Two explanations that data help to separate

- **A164V and A164E in the same position.** T is 0.976 and 0.062, respectively. The yeast signal in both is near background (0.01 and 0.05). In A164V, the [study, figs. 7–8 and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC6366926/) observed membrane location and functional pigment recovery in a mammalian system. The thesis also presents A164V with low ratio in the selection of colonies. The pattern favors testing host dependence, pigment production and coupling. It doesn't prove that RHO in the human membrane is inactive.
- **L125R.** T of 1.171, normalized response of 0.42 and raw means of 3.49 in the dark and 3.14 in the light. The mean in light includes a signal already present in the dark. Scott's article points that out. [Stojanovic et al.](https://pubmed.ncbi.nlm.nih.gov/12871954/) implicate disrupted interactions between helices in L125R and A164V and chromophore binding. This is mechanistic evidence from another system, with no paired quantitative stability measurements across all substitutions. We don't infer the basal state of a rod from the reporter.

## Does trafficking reduce error at new positions?

We used the implementation of Phase 4. The training mean is M0. The T model contains only the trafficking measured from the variant itself. B uses identity, chemistry, region and position. M3 adds T to B. Ridge with penalty 1 and free intercept, standardization only in training. MAE with equal weight per position. For transfer, we trained on the targeted panel and excluded positions 15, 164 and 299 from the colony panel before testing. The scale and selection change between panels. The 20 positions are disjoint. Both panels came from the same laboratory.

| Panel and partition | M0 | T | B | M3 | B−M3 and 95% nominal CI gain |
|---|---:|---:|---:|---:|---:|
| Directed, 33 positions | 0.488 | 0.307 | 0.499 | 0.428 | +0.071 [−0.037 to +0.174] |
| Directed, 11 segments | 0.503 | 0.304 | 0.547 | 0.517 | +0.030 [−0.087 to +0.149] |
| Colonies, 23 positions | 0.266 | 0.281 | 0.399 | 0.421 | −0.023 [−0.095 to +0.035] |
| Colonies, 13 segments | 0.258 | 0.280 | 0.420 | 0.439 | −0.019 [−0.093 to +0.040] |
| Transfer, 20 positions | 0.269 | 0.277 | 0.492 | 0.449 | +0.043 [−0.119 to +0.194] |
| Transfer with background subtraction | 0.288 | 0.327 | 0.521 | 0.496 | +0.026 [−0.132 to +0.175] |

**The incremental gain criterion failed.** The isolated T model improved against the mean in the targeted panel (+0.181, CI [0.090 to 0.265]), without gain shown in the transfer (−0.008 [−0.124 to +0.108]). M3 missed more than the mean in the transfer. The excess of descriptors in relation to the number of positions and the different response range may explain this performance. The intervals use 10,000 paired resamples of positions, fixed forecasts and seed 4701. With 2,000 subsequent refits in the targeted panel, intervals were [−0.094 to +0.258] for B−M3 and [+0.070 to +0.261] for M0−T. The analysis is exploratory and conditioned to the choice of variants. It does not reclassify the historical surface result or the Light test.

[Performance](../../../results/phase5_ext/rho/performance.csv) · [Contrasts](../../../results/phase5_ext/rho/gains.csv) · [800 forecasts](../../../results/phase5_ext/rho/predictions.csv) · [Refits](../../../results/phase5_ext/rho/refitting.csv) · [Missing data](PENDING_ACCESS.md)
