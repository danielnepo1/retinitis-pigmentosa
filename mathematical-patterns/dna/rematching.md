# Does the choice of pairs change the results?

**Post-hoc sensitivity analysis.** In 500 new pairings, the four average differences between missense variants associated with the RP in the strict cut and rare variants of gnomAD were positive in all repetitions. This occurred in the set of 480 pairs of 46 genes, in the discovery group (182 pairs of RHO, USH2A and EYS) and in the reserve (298 pairs).

| Mean difference per pair, RP less gnomAD | Original | Median 500 | Percentage 2.5 to 97.5 |
|---|---:|---:|---:|
| Distance from Grantham | 21.97 | 22.47 | 19.21 to 26.43 |
| Change in load class, percentage points | 13.96 | 13.33 | 10.10 to 16.98 |
| Absolute change of hydropathy | 0.621 | 0.641 | 0.492 to 0.792 |
| Exchange involving cysteine, percentage points | 9.38 | 9.58 | 7.29 to 11.67 |

The [CSV complete](rematching.csv) records load and cysteine as differences in proportions. The percentiles describe only the variation of the pairing. They do not estimate population uncertainty or provide new tests of significance.

## Distances in protein

In the eight genes with at least ten pairs, we order the amino acid positions in each group, retaining ties. We calculated the mean of `ln(1 + distância entre posições consecutivas)` and subtract the mean of the mean of the RP. Negative values indicate lower spacing on this scale.

- CRB1, EYS, PRPH2, RHO and USH2A had a negative difference in 500 pairings.
- PDE6B and NR2E3 maintained this direction in 497 and 496, respectively.
- ABCA4 had the highest sensitivity to the selection of pairs. In 481 repetitions, the difference was negative and in 19 it was positive. The range between percentiles was −0.344 to +0.037.

These measures describe catalogued variants. Signal stability does not eliminate bias of classification, coverage or selection of variants. A rare comparator can be pathogenic. The analysis does not represent a temporal sequence of mutations or measures response to treatment.

## Reproduction

At the root of the repository, after generating the atlas and main tests, run `python3 -B mathematical-patterns/dna/rematch.py` with NumPy and the original local cache in `../fase3cache`. The [script](rematch.py) checks the SHA-256 sums of the gnomAD files used, the sizes of the sets, the identifiers of the [main pairs](pairs.csv) and the 20 original statistics in [tests.csv](tests.csv) and [space.csv](space.csv).

Each repetition reuses the function of [Atlas matching](../../mutation-atlas/pairs.py), without replacement within the gene and maintaining nucleotide exchange and the context CpG. The seed is `fase3:<gene>:principal-repareamento-<i>`, with i of 1 to 500. The order of the two lists varies and, if there is a shortage of comparators, which variants of RP enter. The joint mean gives the same weight to each pair. Quantis use linear interpolation and exclude the original draw.
