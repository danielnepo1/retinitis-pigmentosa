# Rod energy in minutes

**F2 · re-analysis of published means.** How much of the curve of a sensor in Rho P23H/+ mice retinas can be predicted with a WT adjustment and the baseline of the P23H/+ group? The error depends on the condition. With lactate, even the mean WT without adjustment had less error than the model. The available curves do not yet allow for a reserved animal to be predicted.

## What was measured

[Wögenstein et al., Science Advances, 2026](https://doi.org/10.1126/sciadv.aeg8687) measured the fluorescence lifetime of the ATeam1.03 sensor in retinal cuts. The ATP connection reduces life span. The increase in signal in nanoseconds (ns) follows ATP depletion. Converting ns to concentration requires independent calibration in the same preparation. The physical scales of this module are minutes of acquisition and ns of reading. The [v1 metabolic motor](../lab/energy.md) It's still arbitrary.

| Panel | System and condition | Cuts | Informed animals |
|---|---|---:|---:|
| 2D(a) | WT 129S6, 8–12 weeks, non-lactate | 6 | 6 |
| 2D(b) | WT 129S6, 8–12 weeks, lactated | 8 | 5 |
| 5B | P23H/+ C57B6/J, 8 weeks, no lactate | 7 | 5 |
| 5D | P23H/+ C57B6/J, 8 weeks, lactated | 6 | 5 |
| S2A | WT 129S6, control | 3 | 3 |
| S2C | WT 129S6, recovery | 5 | 2 |

Numbers per panel. The identities shared between panels are unknown. Do not add denominators. Genetic funds and ages differ. The contrast does not isolate an effect of the variant. The averages were already public and guided this exploratory analysis. There was no blind test, external validation or measurement of visual function.

[Dryad 463784](https://doi.org/10.5061/dryad.gxd25482w) log 5.633.954.818 bytes in the three priority packages, according to the [inventory](../../manifests/phase5/metab_dryad.csv). Could check [metadata DataCite](https://api.datacite.org/dois/10.5061/dryad.gxd25482w). Accesses to the deposit and API, including README, returned HTTP 403 in this environment. That limits this execution. The contents of the packages, the configurations and bonds per animal, session, cut and batch follow without confirmation. No raw package has been incorporated.

## Digitization and temporal border

The [main features](../../manifests/matrix/energy_traces.json) and [supplementary](../../manifests/matrix/energy_supplement.json) are adaptations of graphs by wögenstein et al. under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each table includes DOI, panel reference, PDF address, applied transformation and hashes. The [extractor](../../retina_matrix/energy_digitize.py) Rejects another issue.

* For Figures 2 and 5, the extractor recovers the original JPEG with Poppler. The origin of the pixels is in the upper left corner. The 0 and 35 minute and 1.4 and 2.4 ns marks define the related scales. The mean is identified by the color in five neighboring columns. When the trace is covered, the center of the symmetrical band of standard deviation is used. This occurred in 6 of the 216 graphic points. The maximum deviation between readings was 3.04 pixels.
* The sampling grid of the drawing is 25 seconds. Each curve has 6 basal points from 1.25 to 3.33 min, before the middle change in 3.5 min, and 48 points from 3.75 to 23.33 min. The stretch after the second exchange is left out. These dots sample a printed line. They are not independent replicas.
* In Figure S2, the 159 vertices of two averages come from the vector traits of the PDF. The scales use 0 and 30 min, 1.4 and 2.4 ns. The beginning is discarded until the fourth vertex for compatibility with the other panels.
* The tabulated inclinations in `slopes` come from the average points in 2D(c), 2E(c) and 5E, [measured separately](../../manifests/phase5/metab_readings.csv). The range varies between each mean and the shared origin in ±2 pixels. Published inclinations use their own windows. You shouldn't replace them with the slopes of the entire trajectory.

## Model and transfer test

The [balance sheet](../../retina_matrix/energy_model.py) It's deliberately reduced. A standard reserve available A and its counterparty D = 1 − A satisfy of/dt = sD − dA. Positive replacement rates and consumption d are in min−1. At each constant phase, the analytical solution converges to s/(s+d), with s+d rate. The function `step` returns the integrated substitutions and checks the conservation. For zero rates the state remains fixed. Tests with subdivision of time check convergence.

The reader basal sum, linear drift and gain times D/(1 + saturation × D). After starting at A = 1 and linear response, the increment has exponential shape. The graphs support the reduced shape adjustment

    Δτ(t) = amplitude × [1 − exp(−taxa × max(t − atraso, 0))]

with t in minutes since the exchange. Amplitude, joint rate and total delay are effective. Even in linear hypothesis, the amplitude combines gain and d/(s+d). The reader's contribution, demand, calibration, diffusion and delay are not separated. The drift and saturation are fixed at zero in this graphical application. The adjustment for least squares uses equal weights because there is no instrumental uncertainty per reading. A standard deviation band between cuts does not replace that control.

There are nine initializations, a rate of 0.01/duration at 10/step minimum, a delay from zero to half of the window and a non-negative amplitude. Jacobian rank, active limits and different solutions are registered at up to 1% of the lowest cost. This local diagnosis does not prove global identification. For each condition, the adjustment uses **only the mean WT** subtracted from its basal. The P23H/+ forecast adds exclusively to the P23H/+ previous mean. There's no readjustment with any subsequent data. The average absolute error (MAE) integrates the error module by trapezoidal rule and divides it by the observed interval.

| Condition in P23H/+ | Model, ns | Persistence, ns | Mean WT, ns | WT aligned to baseline, ns |
|---|---:|---:|---:|---:|
| No lactate | 0.01338 | 0.17221 | 0.08310 | 0.01362 |
| Lactate | 0.08634 | 0.17144 | 0.06523 | 0.08626 |

The difference between model and mean aligned is less than 0.00025 ns in both cases. When reading all the curves by the center of the band and redo the adjustment, the difference with lactate changes signal. Alternative readings can change an orderly one by up to 0.00764 ns. **There is no robust advantage over the aligned mean.** O [report](../../manifests/matrix/energy.json) it contains curves, parameters, tilt errors, bias, root of the mean quadratic error and sensitivity analysis.

**Stability and recovery.** The S2A control up to 23.5 min showed an inclination of +0.000246 ns/min and a mean residual quadratic deviation of 0.00380 ns after removing the linear trend. It's the fabric and instrument medium together. In S2C, apply the 2D model(a) to the baseline of that panel gave MAE of 0.06015 ns before return in 21.5 min, contra 0.09176 ns for persistence. The first descending crossing of the half of the increment, by interpolation between vertices, occurred about **2.79 min after return**. The top reference is the mean of the last three points before the return. The last three points of the curve were 0.01555 ns above the baseline. This recovery is a description of the mean signal. The model does not foresee the return phase.

## Reproduction

From the root, with Matrix dependencies installed, normal calculation dispenses network, PDFs and extraction libraries.

```sh
python -m retina_matrix.energy | cmp - manifests/matrix/energy.json
python -m unittest discover -s tests/matrix -p 'test_energy*.py'
```

To audit since [original](https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/PMC13644791.1.pdf) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/sciadv.aeg8687_sm.pdf), use also `pdfimages`, Pillow and PyMuPDF (extraction verified with 1.26.6).

```sh
python -m retina_matrix.energy_digitize PMC13644791.1.pdf | cmp - manifests/matrix/energy_traces.json
python -m retina_matrix.energy_digitize --supplement sciadv.aeg8687_sm.pdf | cmp - manifests/matrix/energy_supplement.json
```

## Future series with animal identification

Command `python -m retina_matrix energy-series file.csv` processes locally an authorized table. The first line UTF-8 should be exactly

```csv
kind,study,protocol,control_sha256,sensor,region,genotype,strain,age_weeks,condition,group,batch,animal,session,slice,minute,lifetime_ns,noise_ns,drift_ns_min
```

* A line acquisition. `kind` accepted `synthetic` or `retrospective`. A single study, protocol, sensor. `ATeam1.03`, region `mouse_rods` and control reference per table. `control_sha256` declares the hash in tiny hexadecimal of the controls used by the custodian. Format checking does not validate the content or consent.
* Maintain consistent internal animal and batch identifiers throughout the table. Each animal and batch belongs to a partition. Sessions are nestled in the animal and cuts in the session. `strain` It's the genetic background, unique by genotype. Report age in weeks. `condition` separate `depletion` and `lactate`.
* Assign WT to `train` (≥2 animals), `interval` (optional) and `test`. Keep P23H/+ at `transfer`. By condition, each series needs the same grid for the exchange, with ≥3 negative times since −3.5 min and ≥6 uniform non-negative times up to 20 min. Exclude recovery.
* Provide life-time and positive reading uncertainty in ns and drift independently in ns/min. Use controls prior to the test. The routine removes the drift to estimate baseline and the reinsert in the forecast. Do not infer metadata by filename.
* A [routine](../../retina_matrix/energy_series.py) weighs animals equally, then sessions and cuts inside the animal. The adjustment incorporates the noise scale of the controls and correlation AR(1) estimated only in training. It shows dispersion of trajectories between animals and between repeated sessions. The lack of a replica leaves the session estimate absent. Lack of consistent steering, poor position or active limit block the adjustment.
* In the test, the MAE integrated gives the same final weight to each animal. The gain is MAE of the model's less MAE reference. With at least two animals, 2.000 animal-paired resamples, seed 314159, provide percentiles of 95% conditional to the adjustment. Few animals and intralote dependence strongly limit accuracy.
* The envelope of similar solutions expands by the quantile according to the maximum deviations of each animal from the partition `interval`. At n ≥ 9, ceiling order statistics of 0.9 × (n+1) are used. The simultaneous coverage observed in WT requires covering the entire trajectory of all cuts of the animal. Nominal interpretation requires interchangeality. The track is not transferred to P23H/+.

The CSV is never published by the module. The result includes hash from the file and aggregate statistics. The synthetic series are isolated in the tests, in F1. Retrospective analysis requires auditing of controls, batch independence, margin and tolerance of justified errors, external reserves and revision before predictive use. No file authorizes automatic promotion.
