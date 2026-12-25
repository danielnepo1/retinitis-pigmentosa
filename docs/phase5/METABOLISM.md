# Available energy and retina usable energy

**The rule that transferred the mean of two WT cell classes to P23H rods missed more than predicting no response to lactate.** Using only WT rods reduced the error in this retained condition. In a second study, the prediction that ATP would increase in the same proportion as NAD+ also missed more than persistence. The results come from an aggregate contrast by domain. The diversity of cellular classes and the disparity between measures prevent a joint calibration of H01 in cones.

[Initial Protocol](PROTOCOLS/METABOLISM.md) · [Sources and licenses](../../manifests/phase5/metab_sources.csv) · [Tables](../../results/phase5/metabolism/)

![Two metabolic transfer tests with read and simulation uncertainties](../../results/phase5/metabolism/tests.png)

## What cells did lactate compensate for glucose removal?

Wögenstein et al. measured the fluorescence life span of the ATP sensor ATeam1.03 in acute mouse eye sections. The fall of ATP increases that time. The depletion rate is the inclination of τMC per minute. In glucose transport block aglycemia, the protocol compares absence or presence of lactate. The lactate group had already received it before the glycemia. The aglycemia interval was 20 min in the rod and 40 min in the internal neurons. The reading light activates the rods. The authors analyzed a region without outer segments for rod and the entire picture for internal neurons. Changes in demand, access to the environment and metabolism of adjacent cells may also explain differences. [Article and methods](https://pubmed.ncbi.nlm.nih.gov/42842674/)

| Group and age | Cuts / animals without lactate | Cuts / animals with lactate | Inclinations without → lactate, ns/min | Decreased inclination and sensitivity to ±2 px |
|---|---:|---:|---:|---:|
| Rods WT 129S6, 8–12 weeks | 6 / 6 | 8 / 5 | 0.04434 → 0.02232 | 49.7% [47.8 to 51.5) |
| Internal neurons WT 129S6, 8–12 weeks | 8 / 6 | 9 / 5 | 0.00644 → 0.00006 | 99.0% [95.1 to 103.1] |
| Rho Rods P23H/+ in C57B6/J, 8 weeks | 7 / 5 | 6 / 5 | 0.04353 → 0.02940 | 32.5% [30.9 to 34.1.] |

The estimate is 1 − Mean tilt with lactate / Mean tilt without lactate. The limit above 100% corresponds to a possible slightly negative slope close to zero. The intervals consider only the accuracy of the graphic reading. The cutting and animal data correspond to N and n in the subtitles. There may be several slices per animal or animals in more than one condition. We don't add up the denominators. The percentage refers to the slope, without conversion into quantity of ATP or visual function.

| Forecast for P23H/+ | Expected reduction | Absolute error, percentage points | Reading error track |
|---|---:|---:|---:|
| Null effect of glucose-free lactate | 0% | 32.5 | 30.9–34.1 |
| Full replacement | 100% | 67.5 | 65.9–69.1 |
| WT Class Mean | 74.3% | 41.9 | 37.4–46.4 |
| Same class, WT rods | 49.7% | 17.2 | 13.8–20.6 |

The class reduced the transfer error by 24.7 percentage points compared to the mean WT. Even the rule by class overestimated the response of the P23H/+ rods. Genetic funds, age groups and external nuclear layer changes differ. The residue cannot be attributed to the mutation. The null-effect rule tests the extreme form of joint dependence. Coexistence of glycolysis and oxidative phosphorylation as requirements to maintain baseline ATP remains compatible with partial compensation from another source.

In the driving test, without initial glucose and changing the normalized lactate from 0 to 1, M1, M3 and M4 raised the final in all 256 draws. M0 and M2 were invariant by construction. The median change was +0.342 in M1, +0.291 in M3 and +0.417 in M4. We kept in M4 the capacity duplicated in both scenarios. They're the results of a theoretical bolus. The absence of a calibrated relationship between the final and inclination of τMC prevents the choice of these three models by this test. [Simulations](../../results/phase5/metabolism/lactate_simulated.csv)

### What was in Dryad

The [inventory](../../manifests/phase5/metab_dryad.csv) version 10, ID 463784, sum 13,427,285,438 Bytes. The render copy of the README was read in [public record CC0](https://doi.org/10.5061/dryad.gxd25482w). Direct download of the README file returned HTTP 403. The 13 packages listed contain images, regions and analysis settings according to README. The list did not display small spreadsheets of results. Figures 2 and 5, 4.65 GB combined, would be the entry for a reanalysis of the WT and P23H ATP. Figure 3 treats oxidative blockade, 4 and 6 lactate, S6 basal redox, and S3 and S8 calcium responses. The two code ZIPs mentioned in the README do not appear among the 14 items. The record points to [software in Zenodo](https://doi.org/10.5281/zenodo.22768263), with metadata consulted via DataCite and list of files inaccessible in this execution.

The analysis used the CC BY 4.0 version of the [article by Wögenstein et al.](https://doi.org/10.1126/sciadv.aeg8687) and the averages of the 2D(c), 2E(c), 5E panels. We didn't download the image ZIPs. On pages 4 and 8 of the PDF, we extract the original JPEG with pdfimages, manually identify mean line, zero and superior marks and check by code the color horizontal mark. [Coordinates](../../manifests/phase5/metab_readings.csv) in pixels from the upper left corner. For each mean, the slope is the value of the top mark times (y_zero − y_average)/(y_zero − y_top). The fractional gain cancels the scale. To calculate extremes we vary in ±2 px the two ordered and the common origin per panel. More informative reanalysis would require the export of inclinations with animal ID, cutting, protocol and adjustment window, including compatible genetic background controls.

## How far does NAD+ predict ATP in the RCS retina?

[Feng et al.](https://pubmed.ncbi.nlm.nih.gov/42365006/) published the data file in Figure 4. The contrast is between retinas of RCS rats, a model associated with MERTK, with and without the experimental exposure of the article. The RDY reference uses water. The exposure started in P21 according to the methods. The results text associates energy assays to the four-week period and informs collection in P51. It also uses the term intragastric, while methods describe drinking water. We kept the label on the group. Metabolism tables do not allow for solving this divergence. The RDY group with NMN was kept in audit and does not enter calibration.

| Panel and variable | Inputs per arm | RDY Water | Water RCS | RCS NMN | Ratio between the RCS averages and conditional range |
|---|---:|---:|---:|---:|---:|
| 4a NAD+, ng/ml on the axis | 8 pools of two rats | 7.814 | 2.101 | 4.676 | 2.225 [1.955 to 2.566] |
| 4c ATP, nmol/mg protein | 10 | 1.298 | 0.782 | 1.163 | 1.488 [1.370 a 1.622] |
| 4d OCR, pmol/min/μg protein | 10 | 125.55 | 75.87 | 113.03 | 1.490 [1.445 a 1.539] |
| 4r photopic amplitude b at 10 cd·s/m2 | 12 | 132.50 | 18.62 | 55.00 | 2.954 [2.176 a 3.958] |

Sheet “The relevant raw data.xlsx“Figure 4” sheet. Lines 4–7, 18–21 and 25–28. In 4r, line 122 and four-week NMN group. The label in 4a is NAD in the spreadsheet and NAD+ in the figure and method. The methods mention normalization by protein, and the axis shows ng/ml. We use the reason on the scale provided. In 4d, the legend describes rats, but the OCR method details HsRPE. The amplitude of wave b has no unit declared in the spreadsheet. The eyes were individually recorded and there is no explicit link with animal in the spreadsheet. For 4c, 4d and 4r, we preserve the published n values without ensuring that each entry corresponds to a distinct animal. Each reason uses the denominator of its own assay. Tissue aggregation may also reflect differences in composition and number of surviving cells. [Groups and deviations](../../results/phase5/metabolism/feng_groups.csv) · [Reasons](../../results/phase5/metabolism/feng_ratios.csv)

**Exploratory audit after reading.** In the same position as the spreadsheet, three out of ten ATP numbers and six out of ten OCR numbers coincide exactly between the two RDY arms. In 4th, the eight differences RDY are integer numbers in the published scale, verified with tolerance of 10⁻⁹. The organization of columns and transformations need clarification. Observation does not determine the cause or allow pairing animals. RCS and RDY controls were not removed. The percentiles of 2.5 and 97.5% are derived from 10.000 independent resamples of the entries in each arm RCS, PCG64 52026. These are conditional diagnoses for unverified independence. Biological uncertainty, pool preparation and possible dependencies between the assays are not resolved. [Tabular audit](../../results/phase5/metabolism/feng_audit.csv)

### Conditional forecast test

We isolated the ATP from the RCS + NMN arm of the prediction function. We use the mean experimental ratio of NAD+ of 2.225 as input. The contrast is internal to the article and the qualitative results were already known. Model parameters come from Phase 4 without adjustment. In each draw, we multiply the pool NAD initial total per 2.225 maintaining the oxidized fraction. We split the final by the undisturbed exit and summarized the 256 reasons. M4 also doubles capacity. In the sensitivity of M3 we changed only N, preserving H. Measuring NAD+ does not allow identifying the total or the oxidised fraction.

| Rule or model | Estimated reason | Absolute error against 1.488 |
|---|---:|---:|
| Persistence, M0 and M1 | 1.000 | 0.488 |
| Reference RDY | 1.660 | 0.172 |
| Direct proportionality to NAD+ | 2.225 | 0.738 |
| Intercept tape calibrated in RDY and RCS without exposure | 1.298 | 0.190 |
| M2 redox | 1.300 | 0.188 |
| M3 combined | 1.029 | 0.459 |
| M4 capacity and redox | 1.118 | 0.370 |
| M3 sensitivity with only oxidized N | 1.023 | 0.465 |

M2 had the lowest error among the five models, even higher than the RDY comparator. The central range of the premises of M2 Go on. 1.023 a 2.064. The amplitude of M3 It's between 1.000 and 1.444, with overlap to the experimental resample range. A retained group does not causally distinguish redox from capacity. Different reserves and changes in cellular composition can produce the same result. In M4 the algebraic equivalence between capacity and rate rescheduling persists. The groups with higher ATP also had higher mean CRO and amplitude b, without information to estimate individual covariantion or mediation. [Full Comparison](../../results/phase5/metabolism/atp_predictions.csv)

## Exploratory extension in rd1 cones

The qualitative result of [Xue et al.](https://pubmed.ncbi.nlm.nih.gov/33847261/) He was already known. A [extension](PROTOCOLS/XUE_METABOLISM.md), recorded after the two previous analyses and before reading the bars, measures under which conditions a trained rule in the lactate medium erra. The authors measured PercevalHR, a reporter from the state ATP/ADP, in cones of retinas of mice rd1 (Pde6b) at 20 days postnatal. The tissue went through 12 minutes of incubation before microscopy. The values were normalized by the control of the same medium. The reasons describe changes related to control in each condition. The absolute difference of ATP/ADP between means is not known.

| Panel and a half | Images per arm | Approximate ratio between bars | Reading limits |
|---|---:|---:|---:|
| 4B, high glucose | 45 | 0.633 | 0.576 to 0.691 |
| 4B, lactate | 27 | 1.230 | 1.163 to 1.305 |
| 4B, pyruvate | 24 | 1.209 | 1.143 to 1.282 |
| 4C, lactate | 36 | 0.723 | 0.676 to 0.769 |
| 4C, pyruvate | 36 | 0.971 | 0.925 to 1.018 |

In 4B the Txnip/control ratio reversed the direction between glucose and the other two media. Transfer 1.230 from lactate missed 0.597 in glucose and 0.022 in pyruvate. The 0.309 MAC exceeded the zero of 0.288, but the reading tracks overlap. In addition, with only two targets on opposite sides of 1, any constant forecast between the two gives the same MAE Minimal. Signal inversion is more informative than error classification.

In 4C, both arms have Txnip. The difference between the ratios of lactate and pyruvate was approximately −0.249 between −0.342 and −0.156 under reading variation. This difference is compatible with a step of LDHB-dependent lactate use. It does not establish metabolic flow, functional benefit or visual recovery. The means also differ by concentration and formulation. The article mentions two pyruvate concentrations in the methods and an aggregate comparison bar in each panel. The values between brackets are images of regions of interest, approximately three per retina. The link between image, retina and animal is not on the chart. The number of independent biological replicas remains undetermined for this test.

Reading uses [JPEG 4 on CC BY 4.0](https://pmc.ncbi.nlm.nih.gov/articles/PMC8081528/), 695 × 710 pixels, and the same coordinate convention as the previous analysis. Due to the overlapping of dots, we checked the tops in the PDF of 10.314.263 bytes, p. 8, image 2086 × 2130. The top of the 4B treated pyruvate is y... 336 in this image and y... 111.5 in the main JPEG. We varied each order and origin at ±2 px in JPEG, conservatively spreading the marginal limits. The tracks ignore the biological dispersion. The PDF version was an additional manual conference within the budget, expendable to re-do the calculations. [Coordinates](../../manifests/phase5/metab_xue.csv) · [Reasons](../../results/phase5/metabolism/cones_chart.csv) · [Errors](../../results/phase5/metabolism/cones_transfer.csv) · [LDHB Contrast](../../results/phase5/metabolism/cones_ldhb.csv)

## What's still open

The quantitative reanalysis of the three articles favors discriminating response by cell type, state and substrate when formulating the next test. These are different assays in rat retina, rods and internal neurons of mouse and cones rd1. No single line was joined between them. To directly assess H01, there is a lack of data per biological unit of viable cones with energy activity, substrates, redox, comparable function and follow-up. Priority control is to reserve a complete genotype or experiment, with measured function regardless of survival and sensor changes. The RNA data do not replace those measurements.

The [PRODYGY record](https://clinicaltrials.gov/study/NCT05748873) it remained active, without recruitment and without results posted in the consultation of 24/12/2026. Register 33 participants and update of 15/05/2026. The primary safety and tolerability outcome and the SPVN06 modality do not provide clinical validation to these contrasts.

## Reproduction

The [program](../../scripts/phase5/metab.py) requires the fixed environment of Phase 4 and pdfimages, tested in Poppler 25.03.0. At the root of the repository, run in virtual environment with [these dependencies](../../scripts/phase4/requirements.txt).

```sh
python3 scripts/phase5/metab.py --fetch
python3 -m unittest discover -s tests/phase5 -p 'test_metab*.py' -v
```

The option to fetch only missing entries in the external directory `../scratch/phase5/metab` or `METAB_CACHE`, with SHA-256 and verified sizes. The files used by the calculation are `woeg.pdf`, `feng.zip` and `xue4.jpg`, 13,024,778 Bytes in all. To run offline with these files, omit `--fetch`. The reused Xue and PRODYGY material from Phase 4 for context is in `../scratch/metab`. The versions of the articles and DOI are in the [manifest](../../manifests/phase5/metab_sources.csv). The manual check of scales and the extraction of metadata from articles are documented and not repeated by the executable. The ATP prediction function receives only the permitted means without ATP of the test group. The other rules use anchoring groups in separate arguments. Seven tests confer keys, denominators, scale, absence of data, null controls and computational independence of predictions. Reuse of data from the articles themselves prevents calling the contrasts external biological replication.
