# Matrix 3.0 · Technical audit

**The seven reports were reproduced in the development benchmark.** Each output of `release.compute` coincided, after canonical serialization and calculation of SHA-256, with the corresponding JSON in the [manifests/matrix](../../manifests/matrix). The assay included ZIP OCT5k v4, the Rasti images and the Celeris example file. Playback checks the execution with the same entries. The validity for another person, population, disease or apparatus remains open.

The additional conference below used separate accounts of the production code. The review focused mainly on OCT, energy, RHO, inventory and inventory validation. For tissue and progression, this audit verified the computational reproduction of outputs. The second extraction of the sources of these two modules was not performed.

## Results conference

| Assay | Calculation of conference | Result |
|---|---|---|
| [Manual OCT](OCT.md) | Direct reading of 1.590 CSVs no ZIP, exclusion of cross-trading or zero tracings per column, median with at least two readers, linear interpolation between the two neighbors and mean of absolute errors per volume | OBPE distance MAE - 1.436145 px ILM in 255 hidden 20-volume cuts |
| [RHO](RHO.md) | Direct reading of [pairs](../../results/phase5/rho/pairs.csv), position separation andridge adjustment by least squares with additional penalty lines. Each position received equal weight in the final error | 653 training replacements in 47 positions and 102 test replacements in 74 disjoint positions. MAE from 0.399835 to B and 0.421316 to A in log2 |
| [Energy](../../manifests/matrix/energy.json) | Trapezoidal integration of absolute error in the post-base curves of the report, divided by the duration of each window | No lactate, MAE of 0.013383 ns for the model and 0.013624 ns for WT aligned. With lactate, 0.086341 and 0.086260 ns, respectively |
| [ERG](../../manifests/matrix/erg.json) | From the tracings read in μV, subtraction of the median in the 20 ms prior to the stimulus and search for the minimum between 5 and 40 ms. Comparison with 20 file tags | MAE of 10.84643 μV and 2.225 ms in seven levels of the same animal file |

### Interpretation and risk of leakage

- **OCT.** The selection function receives only training losses from each fold. The segmentation decodes only 275 reference images. The bytes of the others enter the collection check. The viewer allows you to inspect targets after analysis. An algorithm review motivated by this inspection requires a new reservation for confirmation. The volume identifier does not guarantee independence between people. The absence of the physical scale prevents interpreting pixels as micrometers.
- **Geometry.** In playback, manual spline reduced the MAE from distance to 1.355908 px and increased the MAE of each of the five borders. Common displacements at both borders can cancel at a distance. The spline on automatic anchors had error of 5.064236 px. The exploratory version reached 1.634573 px after examination of errors. These numbers do not validate the absolute position of the layers.
- **RHO.** Transfer reserves entire positions, including when there are missing entries in development. The forecast uses surface measurements as covariates. Adding the response to YC-001 raised the transfer error in this sample. The gain interval includes zero. The analysis is retrospective and does not predict visual function.
- **Energy.** The prediction uses the baseline P23H/+ and the mean WT curve. The post-basal response P23H/+ serves the score. With lactate, the alternative reading by the center of the band reverses the order between the model and the mean WT aligned. The difference is sensitive to digitization. The unit is the life span of fluorescence. Individual series linked by animals and controls are missing to infer ATP concentration.
- **ERG.** The six repetitions share channels and stimuli. The constant zero forecast had less error than using the previous mean in this example. The markings of the device do not constitute an independent clinical evaluation.
- **A bias convention.** A positive value indicates overestimation in OCT and energy. In RHO, progression and in the reserve evaluator indicates underestimation. Invert one of the conventions before comparing the meaning of waste.

## Integrity of the reserve

The regression tests used synthetic data and temporary databases. The initial audit identified reuse by changing the name of the study and reading an approval opinion without result. After the corrections, we repeated the attempts and confirmed the following blockades.

- Repeat a reservation on the same database by study name, hash from the source or target commitment.
- Exchange an outcome value between commitment and score.
- Include approval directly in the database without score and without technical review.
- Remove a file from the inventory review list in memory.

The commitment of targets depends on observations ordered by sample. The custodian should keep identifiers stable, record the real source, separate accesses to the data and preserve the history outside the publishing area. SQLite checks the consistency within the consulted database. A restored copy, a new bank or a complete rewrite by the controller of the files requires external control. Local hashes do not prove biological authorization, authorship or independence. User ID review depends on the management of the system accounts.

## How to Repeat

Run at the root, version environment and paths of the three defined authorized sources. The strict way fails if one of them is missing.

~~~sh
python -m retina_matrix verify --require-all \
  --oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE"
python -m unittest discover -s tests/matrix -v
~~~

The checkout shall list the seven recalculated asays and no omissions. To compare edits, preserve a reliable copy of [inventory](../../manifests/matrix/release.json) and the revision of the code. Reproduce reports does not reopen or consume a prospective reserve.
