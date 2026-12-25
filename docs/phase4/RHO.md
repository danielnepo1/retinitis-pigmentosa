# RHO · Does separating position and substitution improve prediction?

**Separating the components did not improve prediction of surface expression in a different assay.** At held-out positions in Roushar, mean absolute error was 0.1081 with Manian’s composite score and 0.1096 with separate background and deviation terms. When we refitted the models in each resample, the interval for the difference included zero. The light-evoked signaling test remains **blocked because verifiable scores are missing**.

[Original protocol](PROTOCOLS/RHO.md) · [Exploratory extension](PROTOCOLS/RHO_EXPLORATORY.md) · [Matrix](../../results/phase4/rho/matrix.csv) · [Sources](../../manifests/phase4/rho_sources.csv) · [Independent opinion](REVIEW.md)

## What was measured

All variants are in human RHO. Each observation represents one amino acid substitution, grouped by position. There are no patient observations, and biological replicates are not guaranteed for each variant. We checked sequences against P08100 v250, sequence 1, mapped in the atlas to MANE NM_000539.3. Positions are 1-based. Manian’s HGVSP column matches the short notation for every substitution.

| Source and system | Inclusion flow | Use and independence |
|---|---|---|
| Manian et al., PMID 42525778, HEK293T, surface immunoassay and membrane proximity | From 7,244 records we excluded 348 stop and 284 synonymous variants, leaving 6,612 missense variants at 348 positions. Both measurements were available for 6,340. | T is the published baseline composite. Higher values indicate greater trafficking. The authors already compared T with Roushar. Preprint PMID 40093169 reports the same research. |
| Roushar et al., PMID 35850308, HEK293T, HA labeling | Excluding three deletions and T160T from 123 records left 119 substitutions at 86 positions. We checked the CSV against Table S1. | Log10 of Apo surface intensity. A separate experiment selected retinopathy variants. Cross-validation uses Roushar subsets for training and testing with Manian as an external input. |
| McKee et al., PMID 34756884, HEK293T | Of 700 rows, 40 lacked a substitution. The remaining 660 cover 47 positions in 74–97 and 287–309. | The intensity ratio with and without 9-cis-retinal does not measure visual function. Shares authors and platform with Roushar. No pooling of cohorts. |
| Endoplasmic reticulum stress, same Manian publication | 39 rows, one duplicate, 38 substitutions at 33 positions | Normalized log2 values increase with stress. Exploratory outcome from the same study. |

The contact column uses 5W0P, chain A, modified geometry, with non-matched positions removed. There was no complete harmonised conservation source. Clinical labels were not used as outcomes. See [audit](BASELINE_AUDIT.md) for decomposition of the 59 RP observations and the distinction of 115 historical records.

## Testing whether decomposition adds information

At each position, we excluded **all substitutions in Roushar** from Manian and defined F as the remaining mean. For each measured substitution, D = T − F. Because T = F + D, we can compare separate weights with direct use of the sum. This parameterization also changes the ridge penalty. F is specific to this contrast. Do not use the matrix background or deviation to predict T itself. The background in `findings/rho_pairs.csv` uses a different exclusion list.

The model minimizes squared error per substitution with penalty 1 and an unpenalized intercept. MAE and RMSE weight positions equally. Each fold estimates means, scales and coefficients solely from training data, holding out an entire position or segment. MAE is in log10 intensity units. Spearman’s ρ uses all substitutions. Excluding the test group can mechanically produce negative ρ for the training mean, with no molecular interpretation.

| Model in Roushar | MAE | RMSE | ρ |
|---|---:|---:|---:|
| M0 training mean | 0.4642 | 0.4832 | −0.869 |
| M1 original residue, region and fractional position | 0.3642 | 0.4423 | 0.405 |
| M2 Substitution identities and chemistry | 0.4792 | 0.5776 | 0.024 |
| B union of M1 and M2 | 0.4373 | 0.5407 | 0.311 |
| B + F | 0.3204 | 0.4067 | 0.603 |
| B + D | 0.3180 | 0.4055 | 0.522 |
| M3 = B + T | **0.1081** | 0.1405 | 0.839 |
| S = B + F + D | 0.1096 | 0.1423 | 0.838 |

![Held-out position errors and sensitivity analyses](../../results/phase4/rho/performance.png)

Adding T to B reduced MAE by 0.3293, nominal 95% interval [0.2702, 0.3893]. T requires an assay of the variant itself. Gain is comparator MAE minus S MAE. We computed simultaneous Bonferroni intervals across the three contrasts using 10,000 paired resamples of the 86 positions with predictions held fixed.

| Comparator against S | Gain | Adjusted interval | Conclusion limited to assay |
|---|---:|---:|---|
| B + F | +0.21083 | [0.15125, 0.27052] | The deviation adds information to the background |
| B + D | +0.20833 | [0.15537, 0.26567] | The background adds information to the deviation |
| B + T | −0.00154 | [−0.00239, −0.00075] | Separating the coefficients did not bring gain over the sum |

The first two directions persisted in all sensitivity analyses. The S gain over M3 remained negative per segment (−0.00083), without the original window (−0.00454, 66 positions), with the two trafficking measurements (−0.00111, 84) and without any historical pair position (−0.01361, 41). By segment and with two measurements, the adjusted intervals include zero. In the structural set of 108 substitutions and 81 positions, adding contacts to M3 gave +0.00119 [−0.00472, 0.00697]. No structural gain confirmed.

**Post hoc check.** The small contrast was conditional on the fitted model. We therefore drew 2,000 new position samples and refitted all models, keeping copies of each position together. The nominal 95% interval for M3 minus S was [−0.00784, +0.00589]. Without B or a penalty, least squares gave MAE 0.09183 for T alone and 0.09242 for F and D. The gain interval was [−0.00307, +0.00161]. Even compared with M3, the simplest model had lower point-estimate error. This exploratory analysis weakens claims of superiority for the sum and does not establish equivalence. [Refitting results](../../results/phase4/rho/refitting_exploratory.csv)

## Other outcomes and failures

* **Without assaying the substitution.** To predict T in 6,612 substitutions, M0 obtained MAE 0.21649, M1 0.21636, M2 0.20882 and B 0.20600. The B gain over M2 was +0.00283 [−0.00356, +0.00932]. The simple positional context did not show a reliable gain over chemistry. Five blocks of positions were used here, without T, F or D as inputs.
* **McKee.** Holding out positions, M3 gave MAE 0.1421 and M0 0.1541. Holding out entire segments in only three folds, B reached 1.5729 and M3 1.4650, far worse than M0 at 0.1973. Relative position extrapolates across distant ranges. The apparent improvement over B masks a serious failure against the simple baseline.
* **Stress.** M3 had MAE 0.3063 against 0.4100 of B and 0.3532 of the mean. In 36 structural substitutions, adding contacts worsened the MAE by 0.0342. Nominal secondary comparisons, same study and small sample.
* **Disagreement.** The largest absolute residuals of M3 in Roushar were Y178D (observed minus predicted −0.436), T4K (+0.370) and A333V (−0.369). Saturation of the assay, differences in marking and model error are competing explanations. Without Light and Dark confirmed, the functional profiles of the substitutions are inconclusive. Absence of data does not imply normal activity.

![Agreement and discrepancies by substitution](../../results/phase4/rho/agreement.png)

[Coverage](../../results/phase4/rho/coverage.csv) · [Metrics](../../results/phase4/rho/performance.csv) · [Error differences](../../results/phase4/rho/gain.csv) · [Predictions by substitution and split](../../results/phase4/rho/predictions.csv)

## Prior work and editorial decision

A targeted PubMed search on December 24, 2026 with `rhodopsin[Title] AND ("mutational scanning" OR "multiplexed" OR "high-throughput") AND (trafficking OR signaling OR activation)` returned 13 records, including Manian and the corresponding preprint, Scott and Chen. See also [earlier searches](../../findings/prior_art.tsv). The surface analysis revisits known agreement with incremental comparisons and control by position. The evidence does not support a novelty claim or a multidimensional paper in this edition. The [missing signaling data](PENDING_ACCESS.md) are critical to revisiting this decision.
