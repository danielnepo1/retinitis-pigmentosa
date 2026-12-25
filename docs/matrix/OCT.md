# OCT · interpolation of hidden cuts and segmentation in real TIFFs

**F2 · Retrospective evaluation by volume in pixels.** Assay uses healthy cuts from the OCT5k study. It measures the ability to reconstruct the contour in an intermediate sequence index. Reading is a technique, without three-dimensional anatomical record verified, calibration in μm or validation in retinitis pigmentosa. There is no key to prove that each volume belongs to a different person.

[Manual aggregated report](../../manifests/matrix/oct.json) · [Automatic aggregated report](../../manifests/matrix/oct_auto.json) · [Geometry](../../retina_matrix/oct.py) · [Segmentation](../../retina_matrix/automatic.py)

## Data and rights

- Arikan et al., [OCT5k](https://doi.org/10.1038/s41597-024-04259-z), [UCL version 4](https://doi.org/10.5522/04/22128671.v4). The [public record](https://api.figshare.com/v2/articles/22128671) CC0 license to annotation file `OCT5k.zip`, size of 50.785.615 bytes and MD5 `e3480fb94728c8481ad20ebd54ed8e7e`. The copy you got checked out. Module checks SHA-256 integral `ae61b43b11c51f39a755b3b63ba4a6353adb99b1e581792c360caa6740df2611` before opening the ZIP in memory.
- Rasti, Rabbani, Mehridehnavi and Hajizadeh, [Macular OCT Classification Using a Multi-Scale Convolutional Neural Network Ensemble](https://doi.org/10.1109/TMI.2017.2780115)Noor Eye Hospital, Tehran. As [original images](https://sites.google.com/site/hosseinrabbanikhorasgani/available-datasets/dataset-for-oct-classification-50-normal-48-amd-50-dme) They're a distinct source. We used the old edition indicated by the notebook `Prepare_Images_Download.ipynb` OCT5k. The SHA-256 of the RAR package obtained was `da9229443c0601c6ed66d67ceebe39c5edc78762ec5e54d4917105ee635a5d11`. Do not assume that the CC0 of the annotations authorizes redistributing the images. Use only in an authorized environment. No image, examination path or individual contour follows these results in Git.
- The table `Scripts/paths/manual_paths.csv` links the five tracings of each evaluator to the original TIFF. Reading crosses directory, volume identifier, acquisition folder and cut number with all border files. The algorithm orders by the integer number after “Image”. Each sequence contains all indexes between 1 and maximum. The 530 cuts have 1.590 manual outline files. The automatic subset **provided by OCT5k** it is of other volumes and does not allow this direct comparison. Our second assay extracts the two external edges from the corresponding TIFFs.
- The preparation specified in OCT5k adjusts the images to 512 × 512 pixels. The 275 TIFF input coded here is 496 × 512 pixels in width × height. The module resizes with bilinear interpolation at floating point by Pillow. Rounding variations against reference resizing with OpenCV are possible. The optical resolution cited in the source does not establish the physical size of a pixel of this grid. The distance between cuts, eye orientation and spatial alignment were not confirmed. The stacked view uses an ordinal coordinate and two coordinates in pixels of the image. No volume in mm3 is estimated.

## Experiment 1 · manual reference

We use all 20 healthy volumes. There are twelve of 19 cuts, two of 25, three of 31, one of 37 and two of 61. The edges follow the order ILM, OPL, IS-OS, IBRPE and OBPE. The primary target is the axial difference **OBRPE − ILM** in the same column. Do not translate this distance into photoreceptor count.

1. Check in each CSV the header, 512 abscissas, finitude and grid track. For a given column, remove the contribution of an evaluator if there is zero border coordinate or crossover of surfaces. They were. 2.048 columns from zero in four first-cut strokes and 108 columns with crossover. The consensus is the median of the eligible evaluators by border. We demand at least two. There was a hidden column without consensus, excluded from the metric against consensus. The absence of a valid anchor would suspend reconstruction.
2. Keep cuts 1, 3, 5 and other odd like **275 anchors**. Book all 255 internal cuts even before observing errors. The view uses indices started at zero, so its field `hidden` It starts at 1. They are. 130.559 hidden columns evaluable against consensus. Never use a hidden note as a substitute for an anchor.
3. Compare the mean of the two adjacent anchors with natural cubic spline along the cut index. Before spline, estimate anchors smoothed by least squares with penalty α on the sum of the squares of the second differences. Candidates 0, 0.05, 0.5 and 5. For each of five four-volume divisions, choose α for the lowest average error in the other 16 volumes. The permutation starts from the ordered local codes and the seed 30219 in NumPy PCG64. The tie favors smaller α. All divisions have picked zero. Limit grid forecasts and ensure order with maximum accumulated. This geometric adjustment affected 18 columns of spline.
4. Calculate the average absolute error (MAE) in hidden cuts per volume and then give a vote to each volume. Vias is predicted less observed. O P95 aggregates the percentiles with equal weight 95 of absolute error calculated within each volume. For gain, re-show 10.000 times the differences paired by volume, seed 30220. The 2.5 and 97.5 percentiles describe conditional uncertainty in the predictions and the hypothesis of independence between volumes. The columns of an image and the cuts of a volume are not independent replicas.

| Measure in pixels | Linear | Spline |
|---|---:|---:|
| MAE distance | 1.436145 | 1.355908 |
| Viets | −0.027429 | +0.010475 |
| P95 Mean | 3.975000 | 3.576156 |
| ILM MAE | 6.632055 | 6.821731 |
| OBRPE MAE | 6.510211 | 6.739209 |
| Distance MAE against reader 1 | 1.684816 | 1.597251 |
| Distance MAE against reader 2 | 1.667058 | 1.581442 |
| Distance MAE against reader 3 | 1.496749 | 1.457324 |

The mean linear gain minus spline was +0.080237 px, a conditional 95% interval between +0.027187 and +0.134153 px. The absolute mean difference between pairs of evaluators for distance was 1.3554 px. This disagreement between tracings of the same image does not quantify the repeatability of new acquisitions. **Spline has made the position error of the five borders worse.** Common shifts can be cancelled by subtracting two coordinates. There is no evidence of overall superiority of the method or established physical relevance margin.

The aggregate view preserves the indices of the 12 volumes of 19 cuts. Summarize four consecutive columns per point, resulting in 128 points. Absolute error is calculated **before** to aggregate the columns and volumes. The mean is a statistical illustration without foveal alignment or guarantee of individual anatomy. The main numerical result uses 512 columns in the 20 volumes. Copied anchors have zero error in manual view and remain out of the evaluation of hidden cuts.

## Experiment 2 · Automatic segmentation on anchors

The module requires the 530 paths of the old edition. To check the collection, apply SHA-256 separately to each TIFF and concatenate binary summaries in increasing order of volume and cut number. The SHA-256 of this concatenation is in `images_sha256`. The verification of anchors in `anchors_sha256`. Only the 275 anchors go to the decoder. The 255 target images remain out of normalization, segmentation, parameter selection and prediction. The evaluator uses his reference contours.

The initial method normalizes each image between the quantis 2% and 99.75%, apply Gaussian filter and calculate contrasts in blocks of four columns. Dynamic programming chooses a downward axial contrast path for OBRPE, with jump of up to six pixels per block and quadratic penalty. A second upward path to ILM requires low signal in the vitreous and separation from 20 to 165 px. All these values are algorithmic choices in the resized grid. The segmenter doesn't get the notes. We repeated interpolation with the same parameters selected in the other volumes of manual evaluation.

| Distance MAE in px | Segmented anchors | Hided by Linear | Hidden by spline |
|---|---:|---:|---:|
| Initial segmenter | 5.615945 | 5.075402 | 5.064236 |
| Post-responsive sensitivity | 1.490491 | 1.768653 | 1.634573 |

The degradation against hand anchors for spline was +3.708328 px, conditional interval of 95% come in 0.784973 and 8.551422. We found big mistakes in cuts with peaks of intensity near the top and confusion between bands. None of these volumes were taken.

**Later sensitivity.** After examining the errors, we included the external border score with the support of an internal edge of opposite signal 35 to 115 px above. The review reduced the error in this set. The difference against the spline manual reference was still +0.278665 px, descriptive range of 0.185810 a 0.381018. The result is exploratory because the change was motivated by the errors observed. It is indispensable to test it in a new sample before adoption. The lack of physical recording between frames, acquisition artifacts and image dimensions limit extrapolation.

## Reproduction

We used CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. In a private folder, get the [Annotations ZIP](https://ndownloader.figshare.com/files/44436359) UCL. For the second experiment, get the old edition of Rasti according to the holder's conditions. Preserve the tree `Macular-Dataset-R.Rasti_old` and the relative names of column 2 of `manual_paths.csv`. The variable `RASTI_ROOT` indicates the folder containing this tree. The code package doesn't download or distribute exams. Assays with original data are optional for software testing.

~~~sh
export OCT5K_ZIP=/pasta/privada/OCT5k.zip
export RASTI_ROOT=/pasta/privada/originais
python -m retina_matrix.oct "$OCT5K_ZIP" | cmp - manifests/matrix/oct.json
python -m retina_matrix.automatic "$OCT5K_ZIP" "$RASTI_ROOT" | cmp - manifests/matrix/oct_auto.json
python -m unittest discover -s tests/matrix -p 'test_oct*.py' -v
~~~

The tests replace responses from a division and verify that the adjustment of that division and the predictions remain unchanged. There are known surface tests, corrupted reading, crosses, missing values, file identity, isolation of hidden cuts and integral reproduction. To examine an individual volume only locally, use the codes returned by `retina_matrix.oct.volumes` and the functions `outer_view` of the two modules. In the automatic evaluation, the option `paired=True` selects the exploratory review. Do not export individual views or identifiers without specific authorisation.

## Local table per volume

The [revision command](../../retina_matrix/volumes.py) type CSV in the default output. The manual version produces 40 data lines. Option `--originals` produces 160 lines, including the two segmentators and their anchor errors. Local codes allow linking lines to the exam. Keep the exit in an authorised environment, outside the repository and public reports. The table has no HTTP route.

~~~sh
python -m retina_matrix.volumes "$OCT5K_ZIP"
python -m retina_matrix.volumes "$OCT5K_ZIP" --originals "$RASTI_ROOT"
python -m unittest discover -s tests/matrix -p 'test_volumes.py' -v
~~~

- `volume` identify the reserved unit. `fold` indicates its test group, with four volumes per group. The adjustment of `alpha` for spline uses the other 16 volumes, with manual notes. Modes `manual`, `auto` and `paired` They share that choice. The last one is exploratory.
- `linear` and `spline` They evaluate the hidden cuts. `anchors` measures the segmentation of the visible cuts themselves. `cuts`, `columns` and `evaluable` count cuts, total columns and columns with consensus. They are. 130.559 of 130.560 hidden columns by method. `projected` account corrected columns during interpolation.
- `reference_px` and `prediction_px` are the averages of the OBRUS - ILM distances in the same evaluable columns. Error per column is less reference forecast. The table reports absolute error mean, bias and 95 percentile of absolute error in pixels. Each available border also receives its own average absolute error and percentile 95. Empty fields indicate inapplicable measures.
- `grader_*_mae_px` compares the predicted distance with each evaluator in the valid columns of it. `manual_mae_px` uses the corresponding interpolator with manual anchors. `degradation_px` subtracts this reference from the line mode error. A positive value indicates a worsening.

Before issuing the CSV, the command checks the hashes of the used sources and reports, the coverage of the groups, column counts and the agreement of the average error and bias with the published aggregates. To reproduce these means give the same weight to each volume, separating modes and methods.

## Uncertainty in the selected region

In the view and table of cuts, the difference between readers is calculated by column as the mean of absolute differences in thickness between all pairs of available evaluators. Only pairs with both valid tracings are used. The blocks of four columns are formed next. The table of cuts weights each block by the number of columns with consensus. The overall measure of pair disagreement uses the mean by pair and then by volume. The two forms of aggregation may differ where there are no trace. None of them quantifies the error of a new acquisition.

The reports also publish `border_p95`, the average of the percentiles 95 the volume-by-volume error in the order of borders. Para ILM, values are 20.200 px with linear interpolator and 19.727 px with spline. In this subset the average position error increased with spline, while the average 95 percentiles decreased. Evaluate the metric suitable for the purpose before choosing the method.
