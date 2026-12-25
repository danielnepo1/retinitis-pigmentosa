# USH2A · Synthetic check of structural progression

**F1 · Clinical access blocked.** No real participants were analyzed. The [local protocol RUSH2A](../phase4/PROTOCOLS/RUSH2A.md) Stays frozen. The program generates artificial data exclusively to exercise the calculations, exclusion conditions and integrity testing of the software.

The research question is whether the mean sensitivity at transition points of basal static perimetry adds information to predict the area of the ellipsoid zone (EZ) in OCT at 48 months. An area estimate in mm2 does not determine the view, effect of an intervention or individual prognosis.

## Reproduce

~~~sh
python -m retina_matrix.progression
python -m unittest discover -s tests/matrix -p test_progression.py -v
~~~

The [interface](../../retina_matrix/progression.py) exposes only `report()`- No input parameters. The report compares the hashes of the protocol and the [Phase 4 contract](../../scripts/phase4/rush_contract.py) the expected review and generates the cases internally. The [reference record](../../manifests/matrix/progression.json) contains test aggregates, with `synthetic=true`, `clinical_n=0` and `eligible=false`. There is no import of clinical records or option to suspend the blockade.

## How the exercise works

The didactic grid has six internal sites with two peripheral neighbors each, in addition to a duplicate center. That's 20 readings in 19 locations per repetition. Geometry is invented and global mean is the arithmetic mean of 19 locations. The official grid, dictionary and study conventions remain absent. The generator uses the seed 3048 and imposes the relationship between the posterior structural value, the initial area and the level of the internal sites, with noise and flooring at zero. By construction, the additional predictor may reduce error. The [control test](../../tests/matrix/test_progression.py) replaces the artificial response with exact persistence and confirms that the gain disappears.

1. Check artificial inclusion criteria and require the original eye indicator. Never choose your eye for the result. The window is the 48 month nominal visit up to six months before or after. Between visits of the same person and eye, order by the distance to month 48, with lexicographic tie of the identifier. Require area of degree in mm2.
2. Calculate the mean of the center within each repetition before the mean of the two or three valid repetitions. The reliability should be up to 30, with explicit grid, completeness and approval. In the sensitivity analysis, the three repetitions and false positives were required below 15%. Points with censoring without dictionary block the analysis of the case.
3. Apply the contract rule per artificial person with baseline sensitivity of at least 8 dB and peripheral fall of at least 7 dB. Select qualifier fractions in descending order and preserve tied groups until reaching five locations or more. The point selection function does not receive the future OCT result.
4. Require at least 50 complete cases and ten in each of the five test partitions. Use the same partitions per person in the three models, with 4702 seed on the sorted keys. P maintains baseline area. B uses intercept, initial area and medium sensitivity. Adds the mean of transition. Standardization and regression parameters for least squares come exclusively from training. A singular matrix blocks the comparison.
5. Report average absolute errors outside the training partition, observed bias less predicted, intercept and inclination of observed against predicted, dispersion of predictions and negative extrapolations. The report shows differences **A − B and A − P**, where negative values favor A. Each percentile interval of 95% use 2.000 paired conditional resamples of artificial persons, seed 4702. The predictions and partitions are kept fixed.
6. Repeat zero-floor score without erasing negative predictions from primary assessment. Describe the initial EZ subgroups around 3 mm2 and overall sensitivity around 4 dB, as well as the EZ quartiles determined at each training. Compare available and excluded after eye choice with available denominators for each variable. The simulation does not represent upper limits of clinical equipment, surgery, cataract or edema.

| Generator flow | Home | Sensitivity |
|---|---:|---:|
| Artificially created cases | 84 | 84 |
| Eligible | 82 | 82 |
| Specified and bound eye | 81 | 81 |
| Quality repetitions | 79 | 66 |
| Transition available | 78 | 65 |
| Valid basal OCT | 77 | 64 |
| Gift and Graduation Follow-up | 75 | 62 |
| Inside the window and complete | 74 | 61 |

The tests confer the duplicate center, inclusive thresholds, physical unit, tie-off per visit, censorship, sample insufficiency and singularity. Changing the outcomes of a partition on an artificial copy preserves the predictions of this partition, the allocation of cases and baseline tracks.

## What prevents real validation

A future application would require governance, documented authorization, applicable terms, formal ethical determination and protected storage, with independent review. It is necessary to check the grid of sites, the mapping of thresholds, central repetition, peripheral adjacency and censorship with the custodian. Published denominators need to be reconciled before calculations. None of them were used as artificial amounts of complete cases. Even after legitimate access, the plan provides internal validation by people. External replication requires a distinct cohort and another protocol.

[Documented trends](../phase5/continuation/PENDING_ACCESS.md) · [Topographic overlay study](https://pubmed.ncbi.nlm.nih.gov/42986169/)
