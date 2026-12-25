# Matrix 3.0 · What the virtual retina can predict

**The strongest evidence of this edition is a thickness comparison in hidden OCT cuts.** In 20 healthy volumes, a hand-held spline in the surrounding cuts reduced the average absolute error from 1.436 to 1.356 pixels. By measuring where each frontier was, the average error increased in the five. A reconstruction can hit the thickness even when it moves the two edges in the same direction.

[Run Matrix](README.md) · [Fonts and permissions](CATALOG.md) · [Conference accounts](AUDIT.md) · [Seven reports](../../manifests/matrix/)

## 1. Reconstruction and segmentation

The [OCT experiment](OCT.md) use 530 cuts corresponding to 1.590 three evaluators' sketches. Algorithms receive 275 backup cuts. The evaluation compares 255 intermediate cuts reserved with the manual consensus. There's a column without consensus between 130.560 assessment columns. Five divisions separate whole volumes in the selection of smoothing. Each volume has equal weight.

| Origin of anchors | Anchors error | Linear MAE in the Hidden | MAE spline in the hidden | Readout |
|---|---:|---:|---:|---|
| Manual Consensus | Reference | 1.436 px | 1.356 px | Isolates the interpolation error |
| Initial segmenter in TIFFs | 5.616 px | 5.075 px | 5.064 px | Measure the initial autochain |
| Exploratory review | 1.490 px | 1.769 px | 1.635 px | Adjusted after inspecting errors |

- With manual anchors, the average spline gain was **0.080 px**. The conditional interval of 95% was of 0.027 a 0.134 px in 10.000 volume paired resamples. The mean disagreement between peer reviewers was observed in the study. 1.355 px. Discordance of annotation and prediction error answer different questions.
- The initial segmenter increased spline error in 3.708 px. The conditional interval was 0.785 to 8.551 px. The review that started looking for support on two edges still needs new independent volumes. It remains selectable as exploratory analysis.
- The tests measure distances in a 2D grid of 512 × 512 px. The order of the cuts guides the 3D view. The collection does not establish an axis scale, spacing between cuts, spatial record or unique identity of the person with the required confidence. There are no measurements in micrometers, cell density or physical volume. The healthy sample does not test retinitis pigmentosa.

## 2. Transfer and biological limits

| Assay | Observed result | Decision |
|---|---|---|
| [Rhodopsin](RHO.md) | Training with 653 replacements in 47 positions. In 102 substitutions of other 74 positions, MAE surface has gone from 0.399835 for 0.421316 log2 when including response to YC-001. CI gain from −0.045864 to +0.002019. | Store the simple comparator. Retrospective transfer does not prove activity under light or vision. |
| [Energy](ENERGY.md) | 216 graphic readings of the main curves and 159 vertices of the supplement. In group P23H/+, MAE of 0.01338 ns without lactate and 0.08634 ns with lactate. Mean WT aligned to baseline obtained 0.01362 and 0.08626 ns. | The order changes with condition and with scanning. No robust advantage. Maintain fluorescence life in ns and experimental time in minutes. |
| [Electroretinogram](ERG.md) | 20 wave markings a in an animal file. Average errors from 10.846 μV and 2.225 Ms. In six repetitions, zero exceeded the predictions based on previous tracings. | Instrumental reading demonstrated. There is no physiological validation of a population or spatial location of the signal. |
| [Woven fabrics](TISSUE.md) | The regional IDUA signal depends on the minimum cut of nuclei. With a minimum of 20 and pseudo-count 1, two of the four donor omissions produced positive contrast and two negative. CLRN1 varies with stage and cell selection. | Store negative stability. Transcription does not demonstrate enzymatic activity or functional support. |
| [USH2A Progression](PROGRESSION.md) | The software protocol was exercised in 74 complete artificial cases. **Zero clinical participants**. | F1. No patient prediction or actual progression. |

## 3. Decision by stage of the plan

| Step | Delivery | Which still prevents us from moving forward |
|---|---|---|
| 1 · Base | Catalogue, identity by content, comparators, separation tests, private CLI evaluation and [dimensioning](SAMPLE_SIZE.md) | Institutional custody, authorisations and stable units identifiers for further studies |
| 2 · RHO | Refitting models, transfer, waste, forecasting intervals and sensitivity to sample changes | Repeated batch control, surface reference and compatible functional source |
| 3 · OCT | Two assays F2, exploratory review, private table by volume and display with observation, prediction, difference and disagreement | Physical metadata, participant identifiers and new sample with the disease |
| 4 · Energy | Reanalysis F2 of signs and routine for series by animal with batch and animal separation | Dryad deposit responded HTTP 403. The crude series and their ties continue to be unchecked. |
| 5 · Confirmation | [Forecast record, unique comparison and two opinions](VALIDATION.md) exercised with synthetic data | An unprecedented reserve, frozen version, previous criteria and independent human decisions |
| 6 · Integration | Measures of each modality preserved in the domain itself | The anatomy and function of the same unit, region and visit are missing, besides independent comparison of the joint model. |

**State of trust.** Six F2 reanalysis reports and a simulation F1. No model was promoted to F3 or F4. The next priority test is to freeze the automatic review before evaluating another set of OCT with person, eye, visit, spacing and guidance known. To claim performance in retinitis pigmentosa, the reserve must represent the disease and allow for evaluation of region and severity. A corrected local functional collection is required to test the connection with vision.

## 4. Editing check

- In a clean tree of the new version and virtual environment, the strict mode recalculated the seven reports with coincident hashes. Without originals, four were recalculated and the three external dependencies were explicit. The full private table had 160 lines, in addition to the header.
- 75 Matrix tests were passed with the originals set up, 30 of v1 and 35 of v2. References A, B and C of the v1 and the package of 30 measurements of the B-year v2 They've been reproduced.
- In Chromium, the interface test ran through the seven modules, exported the aggregate, exchanged methods, samples and cuts, hidden and revealed the reference, checked the recalculation and returned to the campaigns. We exercised WebGL 2 with originals and a 390 px window with Canvas and aggregate data.
- The systemd add-on passed the syntax check with the v2 units. No installation on dedicated server. Automated technical review still requires human scientific conference.
