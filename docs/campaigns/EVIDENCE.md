# Evidence for campaigns

The function `assess` in [evidence.py](../../retina_campaigns/evidence.py) it checks the files of the historical edition and returns abstract, opposite results, metrics with drives, fonts and hashes. The level **F2** indicates reproduction of known results. Classification is restricted to re-analysis. It does not promote the model researched for predictive validity. The simulations are classified as their own.

The module reuses the A–C readings verified by version 1, with additional checks on aggregated data. For comparisons of tabulated values, absolute tolerance of 10⁻⁸. The modification of a frozen entry shall interrupt the calculation. Additional files have their hashes defined in the module, from the copy `855a66f205cfa989ec3143350c77e8f6523439ee`. The evaluator does not download data or change reference files.

## What each mission can test

| Mission | Measure and controls | Limitation |
|---|---|---|
| [A · Rhodopsin](../lab/rho.md) | MAE of [surface of Roushar](../../results/phase4/rho/predictions.csv) by position, with 119 substitutions in 86 positions. Each position has equal weight. M3 gives 0.10808 and S 0.10962 in fluorescence log10. In [Scott.](../../results/phase5_ext/rho/predictions.csv), the 20 transfer positions do not appear in the 33 of training. MAE of 0.26860 for the mean and 0.44945 for M3, on WT ratio. | Mistakes in frozen predictions. In Scott, 9 out of 23 substitutions with high trafficking had low signal. It's not replacing Chen's primary test. Light, Dark and plenty await final S02. |
| [B · Energy](../lab/energy.md) | Mean and baseline RCS test arm ratios of [Feng](../../results/phase5/metabolism/feng_groups.csv). The error in anticipating ATP for the NAD+ ratio was 0.73772 against 0.48774 of the constant. The gain interval in P4 includes zero. | The analysis separates retina from rats, rod, cones and total murine retina. There's no identification by animal among Feng's asays. |
| [C · Glia](../lab/glia.md) | Nas [Lee fractions](../../results/phase5/glia/prox1_profiles.csv)Each file gets the same weight. The change from d0 to d4 of the difference between groups is calculated. SMART gives −0.354 percentage point for cycle and +4.037 for parent. | Profiles don't count as animals. Survival and integration may explain the same acuity contrasts in algebraic diagnosis. |
| [D · Integration](../phase5/continuation/ENERGY.md) | In four [conditions of explanation](../../results/phase5_ext/energy/markers.csv), use ATP tissue to predict the marker Arr3 resulted in MAE of 0.52538 against 0.48736 for constant reason 1. Each condition gets a vote. | Common name and no individual pairing demonstrated. Reading is exploratory and omission of FCCP reverses order. The [PIONEER limits](../../results/phase5_ext/clinical/limits.csv) allow functional association in both senses. |

Campaign D indicates which connections admit descriptive comparison and which ones remain blocked. There is no automatic causal link between the three models. A study would require data in the same unit and context to test a relationship of this type.

## IDUA Map

`regions()` returns [median CPM by region](../../results/phase5_ext/lysosome/regions.csv) of healthy RPE in GSE220155, four donors, filter of at least 20 nuclei per region. ♪ The macula has ♪ 19.50431185 CPM and temporal periphery 42.17902755 CPM. There is no continuous estimate per cell, half-life or enzymatic activity.

The [donor paired contrast](../../results/phase5_ext/lysosome/contrasts.csv) He uses a pseudo-count of 1 CPM. The median log2 of the macula/periphery ratio changes −2.58539 a +0.82362 when the requirement increases from 20 for 50 cores and three pairs remain. Dividing the two regional medians of the image does not reproduce this contrast. [Limitations on coverage and interpretation](../phase5/continuation/LYSOSOMES.md).

## Bibliographic search

`library(query)` gathers in memory [the original base](../../data/publications.csv) and [its expansion](../../literature/index.csv) by the PMID, after checking hashes. The Union contains 26.169 records. The twenty publications marked as depicted at any source are out of the results. A record marked as preprint is still flagged. Sorting uses the index editorial year and then PMID, in descending order.

The local query accepts up to 120 characters and returns up to 30 records. It simultaneously searches for the normalized terms without accents in titles, initial authors, journals, PMIDs, DOIs, year, symbols and themes. There are equivalences for terms like rhodopsin and rods. The index is a photograph of the deposited review. Please refer to PMID and version rights in the primary source before including any new evidence. The [bibliographic note](../../literature/README.md) explains duplications between versions of a publication.

To play checks from the root, run the command below.

~~~sh
python -m unittest discover -s tests/campaigns -p 'test_evidence.py' -v
~~~
