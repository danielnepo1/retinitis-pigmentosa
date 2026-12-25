# Energy · does the quantity in the tissue predict the state of the cones?

**The new matrix allows measuring glucose, lactate, NAD+, NADH, ATP and ADP in the same retinal sample. The question about the function of individual cones remains open.** The evidence against using the tissue ATP as a substitute for the state of the cones came from another experiment. In one mouse explant condition, the ATP reached 114% of the control and the density of the Arr3 marker was 9%. This discrepancy concerns group means. The assays were not paired at the individual level.

**Adversarial review.** The gain over persistence from using ATP to predict Arr3 increased from −0.038 to +0.050 when FCCP was omitted. Across leave-one-arm-out comparisons the gain ranged from −0.118 to +0.050. This post hoc diagnostic shows the fragility of the mean classification of predictors. The disagreement observed under 1,9-DDF remains. [Opinion and counter-analysis](ASSESSMENT.md)

[Protocol and addendum](PROTOCOLS/ENERGY.md) · [First edition](../METABOLISM.md) · [Sources](../../../manifests/phase5_ext/energy_sources.csv) · [Code](../../../scripts/phase5_ext/energy.py) · [Groups and dispersion](../../../results/phase5_ext/energy/groups.csv) · [Ratios](../../../results/phase5_ext/energy/ratios.csv) · [Forecasts and errors](../../../results/phase5_ext/energy/predictions.csv)

![Metabolic ratios in P4 and separation between ATP and Arr3 ratio in explants](../../../results/phase5_ext/energy/transfer.png)

## What was tested outside Feng's study

Each r ratio compares the mean of a group with the mean of its own control for the same analyte. In each case, we used the observed ratio of NAD+ to predict the ratio of ATP, without sending the ATP from the test group to the predictor. The reference prediction maintains the control level, ratio 1. The proportional forecast is rNAD+. The comparison line is 1 + 0.3980 × (rNAD+ − 1). We fitted only the slope from the [Feng RCS contrast](../../../results/phase5/metabolism/feng_ratios.csv), previously used as a test. For rNAD+ below 1 this line extrapolates. RCS rats, mice with Nmnat1 deletion and WT explants were analyzed separately. The test is for the transfer of a conditional rule between systems, without interpretation of causal effect or equivalence between methods.

### P4 · the scale changes the point conclusion

[Sokolov et al., 2021](https://pubmed.ncbi.nlm.nih.gov/34878972/) investigated the conditional deletion of Nmnat1 in the retina during development. The WT reference is the littermate control Nmnat1 flox/flox without Six3-Cre, on a 129/SV-E background. Figure 5, data 2 contain peak intensities of total retina LC-MS/MS. We check the keys of analytes at each age because the lines change. At P4, six control columns and six KO. The article defines n by animal. The litter identifiers are missing and there was no masking. In each of the 10,000 draw by arm, all analytes of a column remained together. The 95% percentile intervals are conditional on independence between columns and fixed calibration in Feng.

| P4 scale | rNAD+ | rATP | Persistent error | Proportional error | Proportional gain | RCS line error |
|---|---:|---:|---:|---:|---:|---:|
| Peaks, primary target | 0.545 | 0.707 | 0.293 | 0.162 | +0.132 [−0.301 to +0.450] | 0.112 |
| WT table, later audit | 0.638 | 0.841 | 0.159 | 0.203 | −0.044 | 0.015 |

The **primary test is inconclusive**. The gain interval includes zero. The attenuated line showed a gain of +0.181 [−0.114 to +0.233]. The audit used means of six values relative to the WT of the first spreadsheet in Figure 5, panels C and E. The proportional gain changed sign. This spreadsheet uses the same experiment and provides the KO but not the six WT denominators or the factors necessary to reproduce the transformation of peaks. We did not attribute the differences to an error of the authors and did not adjust the scale to obtain agreement. For ATP, the relative table reports an adjusted p-value of 0.50014.

At P4, the ratio between ATP and ADP variations was 0.853 [0.677 to 1.059]. The corresponding ratio for NAD+ and NADH was 0.788 [0.682 to 0.916]. These are ratios of mean signal ratios. The molar concentration and redox balance of each compartment were not estimated. Disrupted differentiation, cellular composition, retinal mass and analytical scale are concurrent explanations for the changes.

At **E18.5**, four columns KO and three WT, rNAD+ was 0.728 and rATP 3.314 [1.836 to 4.988]. The proportional error was 2.586 versus 2.314 for persistence. The authors themselves did not detect significant metabolic changes at this age. The number of columns is small, the comparison is exploratory, the bootstrap ignores kinship and the scale is the one of peaks before the article transformation. One cannot deduce physiological excess of ATP or reconstruct an individual trajectory up to P4. There's no glucose line in that part of the spreadsheet.

### P4 · hypotheses on energy supply

At P4, the glucose ratio was **1.330** [1.083 to 1.613] and lactate **0.594** [0.481 to 0.850]. Using tissue glucose as proportional prediction of ATP increased the error to 0.623. Gain of −0.330 [−0.606 to −0.073] in the face of persistence, secondary and without multiplicity adjustment. High glucose may indicate accumulation due to difficulty in use or lower demand. Lactate can be a product or substrate. The data do not measure uptake, oxidation or transfer between cells.

| RATP forecast, measured 0.707 | Forecast | Absolute error |
|---|---:|---:|
| Persistence and M0 | 1.000 | 0.293 |
| Glucose | 1.330 | 0.623 |
| Lactate or minimum substrates | 0.594 | 0.112 |
| Mean glucose and lactate | 0.962 | 0.256 |
| Mean multiplied by rNAD+ | 0.524 | 0.182 |
| M1 · substrates | 1.003 | 0.297 |
| M2 · redox | 0.854 | 0.147 |
| M3 · combination | 0.936 | 0.229 |
| M4 · capacity doubled in both arms | 0.967 | 0.261 |

As rL is less than rG in this condition, the minimum prediction coincides exactly with lactate. **Both rules are not distinguishable in this arm.** The gain of +0.181 [−0.330 to +0.468] does not identify joint dependence. The decisive comparison requires independent variation of glucose and lactate and a condition in which the order reverses.

In the five simulators, the measurements at the end of the preparation were hypothetically used as initial factors. The NAD+ and NADH ratios separately modified the corresponding normalized pools. The median of 256 paired ratios of final A is a scenario forecast. The central range of the premises of M2, 0.701–0.970, is not biological uncertainty. The closed bolus and arbitrary time of [historical models](../../phase4/METABOLISM.md) remain physiologically uncalibrated. The small M2 error in a group does not demonstrate that the availability of NAD controls the ATP.

## WT · two levels of disagreement

[Chen et al., 2024](https://pubmed.ncbi.nlm.nih.gov/38739438/) used proton NMR to analyze tissue from C3H WT mouse explants grown from P9 to P15. This source is distinct from Chen's work on RHO signaling. The table in Figure 2 provides means and standard deviations in the μM scale, n=5 explants of different animals by condition. The article describes standardization by probabilistic quotient. We didn't get covariance between analytes. The removal of the retinal pigment epithelium (RPE) changes the composition and preparation. Exposures to 1,9-DDF and shikonin occurred from P11 to P15, FCCP from P13 to P15.

| Condition in relation to common control | rNAD+ | rATP | rLactate | rArr3, cells per 100 μm | ΔTUNEL in the outer nuclear layer, percentage points |
|---|---:|---:|---:|---:|---:|
| No RPE | 0.963 | 0.915 | 3.704 | 0.403 | +2.89 |
| 1,9-DDF | 1.341 | 1.137 | 0.614 | 0.089 | +6.31 |
| Shikonin | 1.107 | 0.558 | 0.729 | 0.678 | +17.29 |
| FCCP | 0.798 | 0.699 | 4.571 | 1.119 | +22.03 |

**NAD+ and ATP.** In the four conditions with equal weights, the [average absolute error](../../../results/phase5_ext/energy/rmn_mae.csv) was 0.241 for persistence, 0.225 for proportionality and 0.194 for the Feng line. Under shikonin the average signal of NAD+ increased while the ATP dropped. The proportional rule missed 0.549 on that arm. The apparent mean advantage of the straight line depends on conditions that use the same control. The four errors are not independent replicas. The test does not demonstrate a universal relationship.

**ATP and cone marker.** The post-inspection extension compared tissue ATP with the density of cone arrestin-positive cells (Arr3) in Figure 1. Predicting rArr3 from rATP gave [MAE 0.525 versus 0.487 of constant ratio 1](../../../results/phase5_ext/energy/arr3_mae.csv). The 1,9-DDF arm had the highest mean ATP and lowest staining. Under FCCP the mean marking was above the control, with p=0.22 according to the authors, despite the elevated TUNEL in the outer layer. The [denominators](../../../results/phase5_ext/energy/markers.csv) come from the text, with n=9 for histology control and n=5 per arm. The legend generalizes n=5. The three images per explant in TUNEL are not independent animals.

This disagreement limits the use of tissue ATP as a substitute for a cone marker. Measurements of NMR and histology were compared by condition, without individual association. Arr3 expression change can affect the count. TUNEL does not itself identify the type of cell. A [public assessment of the article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11090511/) discusses the contribution of the RPE and other cell types, incomplete maturation, specificity of the compounds and the absence of isotope tracing. These data do not allow attributing a specific flux to cones, quantifying longitudinal survival or demonstrating electrical recovery.

## Decision and reproduction

The gap in joint metabolic measures was **partially resolved in total retina**. To decide H01, prioritize measures with cone identity and biological unit that link uptake and use of substrates, ATP/ADP and NAD+/NADH calibrated and light response at a defined stage. Reserve an independent system and distinguish cell, marker and function loss. The public collection of the Dryad of Wögenstein remains limited. The HEAD queries of the lactate P23H and redox WT packages (Files 4960336 and 4960343) returned HTTP 403, as well as the Zenodo 22768263 software registry. These responses do not establish that the data have been withdrawn. [Inventory of the previous edition](../../../manifests/phase5/metab_dryad.csv).

The search directed by PubMed combined retina or photoreceptors, metabolism or glucose/lactate, degeneration and journals with accessible numerical supplements. We checked both articles, identifiers, methods and supplements in the PMC. It wasn't a systematic review. Local Protocols in `4116579` (primary), `5f23b24` and `4adb69c` (audits after inspection). The four external entries of the calculation total 377,383 bytes, in CC BY 4.0. The [manifest](../../../manifests/phase5_ext/energy_sources.csv) includes two additional documentary queries and the local calibration table. The executor checks SHA-256 and uses the environment of the first edition of Phase 5.

```sh
export ENERGIA_CACHE=../scratch/energy
python3 scripts/phase5_ext/energy.py --fetch
python3 scripts/phase5_ext/energy.py
python3 scripts/phase5_ext/energy_check.py
python3 -m unittest discover -s tests/phase5_ext -p 'test_energy*.py' -v
```

The `--fetch` option retrieves only missing inputs. To share the reviewer's cache, set `ENERGIA_CACHE` to `../scratch/energy`. Without it the calculation is offline. The eight integrity, sampling and calculation tests work with the clone and installed dependencies. A second new cached execution produced six CSV and a PNG with identical hashes. One [second implementation](../../../scripts/phase5_ext/energy_check.py) from this axis read the peaks by the position of each line in the spreadsheets. It checked the ratios per analyte in the two scales, the percentiles per animal of the simple ratios, the limits of proportional gain and the five average errors of the explants with absolute tolerance of 5.1 × 10⁻⁹. The verification does not recalculate M0–M4 and does not constitute an independent human review. No individual human measurements were used.
