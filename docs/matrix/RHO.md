# RHO · Does the surface forecast transfer to other positions?

**F2 · Retrospective review.** The gain by adding the response to YC-001 remains unproven. Physical surface calibration requires repeated reference controls per batch. Scott's yeast readings measure a different signal. The [primary activity test under light](../phase4/PROTOCOLS/RHO.md) still awaits Chen's final S02. None of the measures establishes visual function.

## Reproduce

At the project root, with NumPy 2.3.5 and Python 3.12, use

~~~sh
python -m retina_matrix.rho
python -m unittest discover -s tests/matrix -p test_rho.py -v
~~~

The first command fits the models and prints a JSON report. The [report version](../../manifests/matrix/rho.json) keeps the aggregate results. The [test](../../tests/matrix/test_rho.py) checks the report, holdout groups, target perturbations and input integrity.

The data consist of [pairs](../../results/phase5/rho/pairs.csv) from Phase 5 with nine decimal places. The [matrix](../../results/phase4/rho/matrix.csv) provides only the substitution identity, position and segment. The [source files and rights](../../manifests/phase5/rho_idua_sources.csv) document [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/), [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) and [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/). The program requires hashes of the evaluated edition, halts on unexpected missing data, overlap or version changes and does not load data by network.

## Reproduction of the frozen protocol

In the HEK293T surface assay, the target is log₂ of the ratio of intensity with 9-cis-retinal to Apo reference intensity. The [protocol](../phase5/PROTOCOLS/RHO.md) defines M0 as the training mean. B uses two Manian baseline predictors, MEE and vehicle, and their squares. A adds the difference between YC-001 and vehicle. Substitutions missing required measurements fall outside the domain. Fitting uses ridge penalty 1, a free intercept, training-set standardization and equal weights per substitution.

- In McKee, 653 of 660 substitutions have complete data at 47 positions. We hold out all substitutions at a position together. The sensitivity analysis holds out an entire segment at a time. Three segments are represented.
- In Roushar, of 119 substitutions, we excluded from the transfer 12 in McKee positions, including any McKee position with missing covariates. Five more have incomplete entries. 102 remain in 74 disjoint positions.
- Diagnostics include a fit with only MEE and MEE² as baseline predictors, a position-wise split of the full Roushar panel and the McKee temperature ratio, each with its own target. Internal Roushar results are descriptive and do not determine the transfer model.

The results use absolute substitution errors aggregated by position before calculating the mean (MAE). The bias is the mean of residuals (observed minus predicted), with the same weights. The root mean squared error uses the same weighting on the squared residuals. Spearman's correlation uses substitutions and is absent if a variable is constant. The points in the graph aggregate each axis by position. The distance between means can hide individual errors, so the MAE is not calculated from the graph.

| Split with two baseline predictors | M0 MAE | B-MAE | A-MAE | Gain B − A and nominal 95% CI |
|---|---:|---:|---:|---|
| McKee by position | 0.22833 | 0.20453 | 0.20091 | +0.00362 [−0.00231 to +0.00952] |
| McKee by segment | 0.29982 | 0.30264 | 0.29843 | +0.00422 [−0.00126 to +0.00978] |
| Transfer to Roushar | 0.55806 | 0.39983 | 0.42132 | −0.02148 [−0.04586 to +0.00202] |

Intervals use 10,000 paired position resamples with fixed predictions and seed 4701. Separately resampling training and test positions and refitting each model 2,000 times with seed 5105 gave a transfer gain interval of −0.07067 to +0.00481. Both analyses use PCG64. The protocol requires positive lower bounds in the position and transfer tests, positive gain by segment and A outperforming M0 in all three. The main intervals cross zero.

After the calculations, the program compares the 4,350 rows of [historical forecasts](../../results/phase5/rho/predictions.csv), three forecasts per line, [30 model records](../../results/phase5/rho/performance.csv) and [ten contrasts](../../results/phase5/rho/contrasts.csv). The maximum rounded divergence was 10⁻⁹, within the tolerance of 10⁻⁷ for rounding of derivatives.

## New exploratory diagnostics

**Distribution shift.** In McKee, 549 out of 653 log2 ratios are negative, compared to 4 out of 102 in the transfer. Only two of the 102 substitutions have some predictor outside the individual training extremes, both in MEE. The marginal verification does not detect any joint extrapolation or systematic differences in the response. B bias is +0.39964 and A bias is +0.41665. The correlation of 0.730 for A coexists with this underestimation.

| MEE range by training quartile | Test substitutions | Positions | B-MAE | A-MAE |
|---|---:|---:|---:|---:|
| Q1 | 59 | 43 | 0.37135 | 0.40731 |
| Q2 | 15 | 13 | 0.46949 | 0.48343 |
| Q3 | 17 | 15 | 0.45708 | 0.45849 |
| Q4 | 11 | 10 | 0.41258 | 0.40786 |

Ranges include their upper bounds. A position may have substitutions in several ranges. The indicators are diagnostic, without subsequent selection of subgroups to claim gain.

**Exploratory predictive intervals.** This second adjustment divides McKee's 47 positions into 28 to train (383 substitutions) and 19 to calibrate (270 substitutions), by permutation of ordered positions, PCG64 3103. Each calibration position provides the maximum absolute error among its substitutions. For a 90% nominal simultaneous coverage of a new position, we use the 18th smallest radius of the 19 maximums, rounding up 0.90 × (19 + 1). The model trained in 28 positions remains fixed. The interval centers differ from the historical protocol forecasts, adjusted in 47 positions.

| Model | Positions with all covered substitutions | Coverage | Total width in log2 |
|---|---:|---:|---:|
| M0 | 59/74 | 79.7% | 1.602 |
| B | 71/74 | 95.9% | 1.629 |
| A | 72/74 | 97.3% | 1.603 |

The intervals are wide. McKee has many more substitutions per position than Roushar. The change in selection, number of substitutions, scale and distribution of the target compromises the hypothesis of exchangeability between calibration and test positions. There's no guarantee of future coverage. Wilson's intervals in the report for proportions are only descriptive under independence from positions.

**Isolation of information.** The transfer function accepts only training measurements, positions of both panels, predictors and keys of test substitutions. Record in the report the SHA-256 of a canonical JSON representation (rounded to nine decimal places) of the allowed data, protocol, parameters, calibration partition, ranges and predictions. The disturbance of all test targets in memory alters errors and coverage, preserving the seal. As the sources are already known and share platform and researchers, this software verification does not equal blind evaluation. An independent review requires further observations in separate storage and frozen parameters prior to evaluation.
