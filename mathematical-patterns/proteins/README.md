# Human Rhodopsin · structure, trafficking and stability

**H04 and M03.** In cellular assays, the chemical change of an amino acid had, in mean, a higher trafficking penalty when he kept more contact in the rhodopsin structure. The association was modest and sensitive to statistical control. **Adding contacts did not conclusively improve the prediction in another study.** There is still a lack of measurement of whether stability predicts lasting visual function.

This analysis uses 6,612 possible substitutions in human protein RHO, 19 alternatives in each of the 348 positions. Many would require more than one change in DNA. The unit here is a cell-tested amino acid replacement. Frequency of natural mutations and number of patients are other measures.

## Three hypothesis checks

1. **Trafficking and pathogenicity may differ.** In the historical clipping of the ClinVar used in the Manian supplement and collaborators, 40 out of 115 substitutions labeled as pathogenic had a score composed of trafficking ≥ 0.70. The seven classified as benign were above or at the threshold. Among variants of the mechanistic class 1, all 13 were ≥ 0.70, as well as 10 of the 51 of the pure class 2. These are selected groups, with overlapping between classifications. The 0.70 cut is descriptive and does not reclassify variants. The source field is `ClinVar_one_star_in_same_pos_aa`, which aggregates by amino acid and does not restrict the phenotype to RP. [Controls](controls.csv)
2. **The cell signal can be played.** In 119 substitutions common to the studies by Manian and Roushar, Spearman's correlation between the composite score and basal surface intensity was 0.850. Pearson's was 0.933 on the original scale and 0.972 after the decimal logarithm of intensity, reproducing the rounded value of Manian's figure 2C. We also found an inverse relationship with the stress marker of the endoplasmic reticulum in 38 single variants of Figure 4 of the same article, with ρ of −0.782. [Summary](summary.json)
3. **An energy estimate hasn't solved the forecast yet.** We use warp energy differences already published by McKee and collaborators and the basal trafficking measured by Manian. The objective was to predict the surface expression ratio with and without 9-cis-retinal in McKee's study. We take one whole position at a time. The basic model included trafficking and its square. The expanded added the published ΔΔG in Rosetta model units. In TM2, with 343 substitutions, the gain of ρ was −0.018, 95% CI of −0.054 to +0.013. In TM7, with 317 it was −0.027, CI of −0.064 to +0.002. The power is predicted. There are no direct measures of stability and survival of photoreceptors. [Results and errors](energy.csv)

The latter test also illustrates the limited range of the marker. In the [investigation of P23H in experimental models](https://pubmed.ncbi.nlm.nih.gov/28065882/), better trafficking with metformin coexisted with instability and worsening of degeneration. Substances and outcomes differ between studies. There's no recommendation for treatment.

## Does the position in space add up information?

We used the published composite score, in which lower values indicate worse cellular trafficking. The supplementary table has 6,612 composite scores, of which 6,340 contain values of both individual methods after the authors filters. Totals per region below include the entire chain.

| Region according to UniProt | Positions | Substitutions | Score Mean | Score < 0.70 |
|---|---:|---:|---:|---:|
| External or intradiscal | 89 | 1,691 | 0.780 | 553 |
| Transmembrane | 161 | 3,059 | 0.913 | 473 |
| Cytoplasmatic | 98 | 1,862 | 1.035 | 23 |

[Full counts](regions.csv) · [Source data](sources.tsv)

For each position, we calculate the trafficking mean of the five chemically closest substitutions minus the five most distant according to Grantham, including tie-ups in the cuts. A positive difference means that the more distinct substitutions have further harmed trafficking. We call this difference **chemical penalty**.

We connect alpha carbon positions to up to 10 Å away and separated by more than six positions in the sequence. We excluded the initial position, positions absent or not corresponding to the reference and, in AlphaFold, positions with pLDDT below 70. The 5W0P graph uses chain A of a complex modified experimental structure with rhodopsin restricted to rhodopsin and the waste corresponding to the reference. The other geometry is predicted. Both of them use the same cellular scores.

| Structure | Positions | Pairs | Adjusted correlation between contacts and penalty | q | Moran’s I for trafficking | q |
|---|---:|---:|---:|---:|---:|---:|
| 5W0P | 331 | 1,168 | 0.198 | 0.00390 | 0.179 | 0.00028 |
| AlphaFold v6 | 313 | 1,278 | 0.205 | 0.00390 | 0.168 | 0.00028 |

Pearson's correlation is after focusing the variables in each group with the same reference amino acid and one of the three topological regions. Moran's I measures the similarity between neighbors in the graph, using residual trafficking mean by position and binary adjacency. The test exchanges entire positions within these groups. Keeps the graph and 19 substitutions of a position together. We did. 100,000 permutations per structure. The bilateral p-value is twice the smallest tail with correction of a unit, limited to 1. The four tests were corrected by Benjamini–Hochberg. The distances of 8 and 12 Å serve as sensitivity analysis without additional tests. [Results at three distances](contacts.csv)

**A more demanding control changed the interpretation.** By preserving each of the 15 contiguous segments separately, in addition to the amino acid, there were 246 interchangeable positions in 5W0P and 230 in AlphaFold. In the new family of four tests, Moran's I lost statistical support in both structures, with q of 0.111. The relationship between contacts and penalty remained close to the threshold, with r of 0.212 and 0.226 and q of 0.0486 in both. The result depends on how to define the neighborhood and control the region. It does not uphold a universal rule. [Segment control](segments.csv)

## Prediction test outside training positions

We compared two models of regression ridge, with free intercept, standardized variables exclusively in training and fixed penalty of 1. The first uses amino acid identities, region, Grantham distance, absolute differences in hydropathy and simplified formal load, and interactions of these three differences with the region. We encode K/R as +1 and D/AND as −1, too much as 0. The second adds the number of contacts and their interactions with the three differences.

In internal validation, we omitted one whole segment at a time. To predict the data from Roushar, we excluded from training **all substitutions in any position of this study**. We only use the intersection with each geometry.

| Structure and evaluation | Substitutions | Positions | ρ basic | ρ with contacts | Gain of ρ and 95% CI |
|---|---:|---:|---:|---:|---:|
| 5W0P, omitted segments | 6,289 | 331 | 0.333 | 0.345 | +0.012 |
| 5W0P, Roushar | 108 | 81 | 0.359 | 0.391 | +0.032 [−0.027 to +0.087] |
| AlphaFold, omitted segments | 5,947 | 313 | 0.340 | 0.366 | +0.026 |
| AlphaFold, Roushar | 104 | 77 | 0.286 | 0.325 | +0.039 [−0.042 to +0.118] |

The intervals of comparisons with Roushar and McKee use 10.000 complete position resamples, keeping the predictions fixed. They are conditional on the adjusted models. They do not reflect the uncertainty of repeating the training. The strong agreement of the assays in the same substitutions is distinct from the ability to predict positions absent in training. Manian's own study has already used Roushar as a reference, so this retrospective check needs prospective validation. [Table and absolute average error](validation.csv)

![The intervals of the four comparisons cover zero.](intervals.svg)

## Originality and next decision

The rhodopsin functional class grouping has been described [1993](https://pubmed.ncbi.nlm.nih.gov/8253795/). Manian's map identified spatial concentration of intolerance in the intradiscal region. One [study on multiple effects of rhodopsin variants](https://doi.org/10.1073/pnas.2624087123) It also distinguishes abundance and signaling. The comparison between chemical penalty, number of contacts and choice of null model is an exploratory re-analysis. We don't claim uneditedness. To raise H04, it would be necessary to test stability measured directly and sustained function in independent positions and samples. This set only covers RHO, so it does not prove convergence between genes for M03.

## Sources and reproduction

- Manian and collaborators, [Science Advances, 2026](https://pubmed.ncbi.nlm.nih.gov/42525778/), CC BY. [Repository of the authors in the commit used](https://github.com/octantbio/rho-dms/tree/824c066e9130ae921c8d0bd80c34f12050a6cef8). Supplemental Table 1, stress estimates of Figure 4 and Roushar data. We eliminated repeated records of the same exchange on the stress table.
- Stole and collaborators, [JBC, 2022](https://pubmed.ncbi.nlm.nih.gov/35850308/), CC BY. We checked in the PDF of table S1 the basal intensities of the 119 coincident substitutions. Of the 123 lines, three deletions and a labeled T160T exchange were out.
- McKee and collaborators, [JBC, 2021](https://pubmed.ncbi.nlm.nih.gov/34756884/), CC BY. Of the 700 lines in table S1, 660 changed the amino acid. TM2 and TM7 here follow the intervals of the experimental table, 74–97 and 287–309, different from the topological limits used in the other tests.
- [UniProt P08100](https://www.uniprot.org/uniprotkb/P08100/entry) Version 250, sequence 1. [RCSB 5W0P](https://www.rcsb.org/structure/5W0P) and [AlphaFold DB](https://alphafold.ebi.ac.uk/entry/P08100) v6. [AAindex](https://www.genome.jp/aaindex/) GRAR740104, distance from Grantham, and KYTJ820101, hydropathy of Kyte and Doolittle.

The [input files and hashes](sources.tsv) They're registered at Git. Program downloads raw data to a sister folder of the repository called `rhocache`. Full playback uses NumPy and SciPy in [Project versions](../../scripts/requirements.txt) and command `pdftotext` Poppler. For offline verification of the summarized results, standard Python is enough. Run from the repository root, with assertions connected.

```sh
OPENBLAS_NUM_THREADS=1 python3 mathematical-patterns/proteins/rho.py
python3 mathematical-patterns/proteins/chart.py
python3 mathematical-patterns/proteins/verify.py
```

Seed 170401, plus a 5W0P permutation unit. The program confers SHA-256, effective coverage, amino acid identities and table correspondence. If the source changes the identification or content, review the series before updating the hashes file.
