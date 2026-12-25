# RHO Instruments

**The calibration of the surface reading remains blocked.** The four tables of WT controls and empty vector measure yeast signaling. Using them to define instrumental surface noise in HEK293T cells would mix systems and scales. The [audit](../../retina_campaigns/instruments.py) - I'm sorry. `calibrated=false`. No adjustment is in the simulator.

## Surface in HEK293T

The [Phase 5](../phase5/RHO.md) evaluated the log2 surface intensity ratio with 9-cis-retinal and Apo condition. The historical setting uses 653 substitutions in 47 McKee positions. The external test uses 102 substitutions in 74 Roushar positions, after deleting overlap and incomplete data. Both studies share researchers and platform.

The module checks whether the position groups are disjoint and recalculates the average absolute error (MAE) of [frozen forecasts](../../results/phase5/rho/predictions.csv). First calculate the mean of errors in each position, then mean between positions. The reference M0 obtained 0.55806. Model B with two baselines was 0.39983 and model A with the YC-001 response was 0.42132. The gain B − A was **−0.02148**. The improvement criterion failed.

The [historical intervals](../../results/phase5/rho/contrasts.csv) 95% cover zero. With 10.000 position resamples and fixed forecasts, the nominal range is −0.04586 a +0.00202. With 2.000 -Reajustments, go to −0.07067 a +0.00481. The audit reads these intervals from the original table. Uncertainty refers to predictive gain. There are no replicated surface instrumental controls identified by batch to estimate the measurement noise.

## Sign in yeast

The [extraction of tables S5.2 to S5.5](../../manifests/phase5_ext/rho_colonies.csv) of the [Scott's thesis](https://hdl.handle.net/1807/102948) contains 12 control readings in arbitrary units. The analysis uses only the wild type of plasmid (WT) and the empty vector. It checks each median against [historical standardisation](../../results/phase5_ext/rho/normalization.csv).

| Reserved table | n by control | Median WT | Median vector | WT − vector | WT planned | Expected vector |
|---|---:|---:|---:|---:|---:|---:|
| S5.2 | 2 | 7.85 | 1.50 | 6.35 | 8.99 | 1.355 |
| S5.3 | 1 | 8.99 | 1.10 | 7.89 | 7.85 | 1.50 |
| S5.4 | 2 | 10.95 | 1.355 | 9.595 | 7.85 | 1.50 |
| S5.5 | 1 | 7.71 | 1.63 | 6.08 | 8.99 | 1.355 |

In each round, the median of the medians of the other three tables predicts each control of the reserved table. Giving the same weight to the four tables, the MAE was **1.665** for WT and **0.24125** to vector. This exploratory comparison describes the variation between tables.

In S5.2, the WT ranged from 5.8 to 9.9 and the two vector readings gave 1.5. In S5.4, WT ranged from 10.7 to 11.2 and the vector ranged from 1.29 to 1.42. The tracks show the extremes observed. With a reading the dispersion is unknown (`null`). There's [three libraries with different selections](../phase5/continuation/RHO.md) And related rounds. The four tables do not support confidence intervals of biological replication or transfer to visual function.

## Reproduction

The report records the SHA-256 of the five CSVs and interrupts the calculation in case of divergence. F2 describes the reproduction of known surface results. The comparison between control tables remains exploratory.

```sh
python -m unittest discover -s tests/campaigns -p 'test_instruments.py' -v
python -c 'import json; from retina_campaigns.instruments import audit; print(json.dumps(audit(), ensure_ascii=False, indent=2))'
```
