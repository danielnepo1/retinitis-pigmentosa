# RHO · Does the response transfer across assays?

**The additional YC-001 response failed the transfer criterion.** At previously unseen Roushar positions, mean absolute error rose from 0.3998 to 0.4213 on the log₂ intensity-ratio scale. The interval for improvement includes zero. We still lack the data needed to test light-induced signaling. [Transfer protocol](PROTOCOLS/RHO.md) · [Additional function](PROTOCOLS/FUNCTION.md) · [Original question](../phase4/PROTOCOLS/RHO.md)

## What the data allowed us to test

Both target assays measured the ratio of cell-surface signal with and without 9-cis-retinal. The added predictor came from a different assay, the difference between YC-001 and vehicle in Manian. We used the original S1 tables and checked both Roushar measurements against the CSV copy, residue identities against P08100 v250, Phase 4 hashes, the McKee ratio and the Manian subtraction. The S131P label in the functional figure fails this sequence check. [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) · [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) · [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/)

We trained the model on HEK293T assays, using each substitution as an observation and each amino acid position as the unit for resampling and evaluation. Both baseline measures were available for 6,340 of 6,612 missense variants. Of 660 eligible McKee substitutions, 653 had complete data across 47 positions in regions 74–97 and 287–309. We excluded 12 of 119 Roushar substitutions for positional overlap with McKee and five for incomplete data. This left **102 substitutions at 74 positions**, with no recalibration. Each variant had to have been assayed by Manian. Both 9-cis studies shared investigators and a platform. The panels differed in variant selection and had disjoint positions. There was no clinical replication or blinding.

M0 predicts the training mean. Model B uses both Manian baseline scores and their squares. Model A adds the YC-001 difference. We standardized predictors and fit ridge regression with penalty 1 within each training set. Subtracting one baseline in the difference term may propagate measurement error. The sensitivity analysis removed this baseline and its square from both models while retaining the same substitutions. The earlier failure to extrapolate across segments stands. That analysis used a different model and untransformed ratios. [Input matrix](../../results/phase5/rho/pairs.csv) · [Predictions by substitution](../../results/phase5/rho/predictions.csv)

| Evaluation | MAE M0 | MAE B | MAE A | B − A and nominal 95% interval |
|---|---:|---:|---:|---|
| McKee, held-out positions | 0.2283 | 0.2045 | 0.2009 | +0.00362 [−0.00231 to +0.00952] |
| McKee, three segments | 0.2998 | 0.3026 | 0.2984 | +0.00422 [−0.00126 to +0.00978] |
| McKee → Roushar | 0.5581 | 0.3998 | 0.4213 | −0.02148 [−0.04586 to +0.00202] |
| Roushar, internal, 114 substitutions | 0.1989 | 0.1579 | 0.1574 | +0.00047 [−0.00421 to +0.00476] |
| McKee, 27/37 °C, secondary | 0.1519 | 0.1515 | 0.1449 | +0.00659 [+0.00020 to +0.01319] |

![Gain by comparison and predictions by variant in the external panel](../../results/phase5/rho/transfer.png)

The 10,000 position resamples held predictions fixed. With 2,000 independent refits resampling training and external test positions, the external gain interval was −0.07067 to +0.00481. Removing the Octant baseline increased apparent internal gain to +0.01217 [0.00340 to 0.02117]. External gain was +0.00124 [−0.03024 to +0.03317]. Temperature was a secondary outcome plausibly related to protein folding. The nominal interval neither adjusts for multiple comparisons nor establishes specificity. [All contrasts](../../results/phase5/rho/contrasts.csv) · [MAE, RMSE and correlations](../../results/phase5/rho/performance.csv)

**Post hoc diagnostics.** The log₂ ratio was negative for 549/653 McKee substitutions and 4/102 external substitutions. Model A predicted 67/102 negative ratios on the log scale. Rank correlation improved from 0.686 to 0.730 while MAE worsened. P53R, R135L and R135G had the largest absolute errors under A. Gain was positive in two groups of 23 positions and negative in segment 5, which contained a single position. Variant selection, scale and ceiling effects could explain these results. The test cannot rule out a small gain or establish equivalence.

## Measurements directly on function

- **R135G** had a composite trafficking score of 0.721, delta YC-001 +0.033 and surface ratio +Ret/Apo 1.686. In Figure 5B, the transducin activation constant after light was 4.4 versus 3.5 × 10−3 s−1 in WT, ratio 1.26. The fluorescence amplitude was partial. A higher rate constant for approaching the plateau can coexist with a smaller final signal. The panel was selected by surface response. We excluded ΔN73 because it is a deletion. Figure 5A and text cite S131P, while P08100 has **Leu131** and S1 says L131P. We maintained L131P in the surface analysis according to S1, without assigning it the S131P pigment result. There is one missense left for quantitative comparison of Gt. [Gt Reading](../../results/phase5/rho/transducin.csv) · [Figure 5 and methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9399271/)
- **D190N** illustrates why the amount of pigment matters. In a murine model, spontaneous rate per molecule was estimated at about 16 times the WT. The rates per rod were 0.007 and 0.008 s−1, respectively, with lower functional content. The molecular rate was derived from the cellular rate and the amount of pigment. It is a posterior contextual comparison, without numerically joining these measurements to the human T of 0.469. [Silverman, figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7502766/) · [Functional matrix](../../results/phase5/rho/functions.csv)
- **P23H** had improved trafficking and worse degeneration in a rodent model. Studies of melting temperature and pigment regeneration with other ligands have their own conditions. There are no stability and signaling readings paired in this series of variants. [Athanasiou](https://pubmed.ncbi.nlm.nih.gov/28065882/) · [Pashandi](https://pubmed.ncbi.nlm.nih.gov/41358132/)

## OCT-980

On October 26, 2026, the FDA granted orphan drug designation to an Octant rhodopsin corrector for RHO-adRP. The company identifies the product as OCT-980 and announced Fast Track on 17/12. The record updated on 12/17/2026 describes phase 1/2, recruitment, 18 estimated participants and safety and tolerability as primary outcome, without deposited results. The designation is regulatory. [FDA](https://www.accessdata.fda.gov/scripts/opdlisting/oopd/detailedIndex.cfm?cfgridkey=1155126) · [Octant](https://www.octant.bio/news/octant-receives-fda-fast-track-designation-for-oct-980-in-rhodopsin-associated-autosomal-dominant-retinitis-pigmentosa) · [NCT07408232](https://clinicaltrials.gov/study/NCT07408232)

The site declares 6,612 substitutions with and without OCT-980. The public view v0.2.7 contains display colors in a grid 348 × 20, without exchange keys and assay scores. The link to the publication describes the baseline map. Manian's response table identifies YC-001. We did not recover the quantitative matrix of OCT-980 and did not reconstruct values by color. [Sponsor Map](https://www.octant.bio/pipeline) · [Required data](PENDING_ACCESS.md)
