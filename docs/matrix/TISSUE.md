# Cellular fabric, covering and classification

**F2 · aggregate RNA contrasts.** The IDUA direction depends on the minimum of cores required. The direction of CLRN1 in the putativa glia varies with the stage of cultivation, classification and organoid omitted. The Matrix keeps those readings separate. The samples of RPE, organoids and retina sections of the [energy analysis](ENERGY.md) They have no experimental link between themselves.

## Regional IDUA

The [GSE220155](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220155) provides submacular and temporal peripheral RPE from four adult donors described as healthy. The eight nuclear count matrices add up 1.707 profiles. The [historical protocol](../phase5/continuation/PROTOCOLS/LYSOSOMES.md) requires the minimum of nuclei in both regions and at least three pairs. The analysis uses counts per million (CPM) of each library. First, log2 of the macula/periphery ratio of each pair is calculated, adding pseudocounting to both sides. Then the median logarithms are calculated. The regional medians of the table are descriptive and do not fit the ratio.

| Minimum cores | Pseudocounting | Pairs | Bilateral detection | Median macula, CPM | Median periphery, CPM | Paired medium log2 |
|---|---:|---:|---:|---:|---:|---:|
| 20 | 1 | 4 | 2 | 19.50 | 42.18 | −2.585 |
| 50 | 1 | 3 | 2 | 39.01 | 21.61 | +0.824 |
| 20 | 0.1 | 4 | 2 | 19.50 | 42.18 | −4.223 |

As a later diagnosis, the Matrix removed each donor, with both regions once. The 20 cores remained three pairs in each repetition. **Two omissions gave a positive and two negative signal.**, with both pseudo-counts. At 50 cores the omission was suspended because there would be only two pairs left. No omission represents a new sample.

The result allows you to display static regions and coverage. It does not estimate enzymatic activity, lysosomal flow, an individual's disease or map per cell. The public storage facility does not indicate a specific licence in the series. We keep only aggregate totals, no identifiers, individual values or count files.

## CLRN1 and STAT3 in organoids

The [module](../../retina_matrix/tissue.py) recalculates CPM from sum of counts and total RNA of class in each unit. It requires at least 20 cells of the class, expression of at least 1 CPM on both sides and pseudocounting of 1 CPM. Numerators refer to the affected or altered group and denominators refer to the control of the same study and stage.

**RPGR and PRPF31.** There's a library grouped by condition and stage. The unit available is the clustered set. For RPGR, the published annotation and the marker panel are compared. For PRPF31, the panel and its strict version are compared. Of the 24 contrasts of CLRN1 and STAT3, 21 passed through the floors. The rest of them appear as absent.

| System | Stage | CLRN1 on panel, log2 | Second annotation, log2 |
|---|---|---:|---:|
| RPGR | D40 | −0.094 | +2.623 |
| RPGR | D90 | −0.851 | insufficient |
| RPGR | D150 | +0.698 | +1.396 |
| RPGR | D200 | −1.639 | −3.045 |
| PRPF31 | D85 | insufficient | insufficient |
| PRPF31 | D285 | −0.329 | −0.341 |

In RPGR the change of direction between D150 and D200 appears in both notes. In D40 the choice of annotation itself changes the signal. The grouping prevents estimating the variation between organoids. Crop dates are not repeated measures of the same individual. [Sources, lineages and coverage](../phase5/GLIA_RNA.md)

**USH2A and USH1C.** Each eligible organoid receives one vote on the median of the group, with at least two organoids on the side. Reason uses the medians. The calculation is repeated for the main panel, the strict filter and the alternative selection by SOX9/VIM. There are 24 combinations of group, gene and classification. We omitted one organoid at a time, preserving the floors. The number of eligible omissions and extremes measure sensitivity, without interpretation of confidence interval.

In G8, CLRN1 goes from +0.613 in the main panel (missions from +0.301 to +1.006) to +0.106 in the SOX9/VIM selection (−0.326 to +0.347). STAT3 on the main panel of G8 also crosses zero by omitting a culture. The three subclonal USH2A share controls, parental background and differentiation. In USH1C, condition and lineage are confused. Stages D225 and week 35 do not ensure equivalent maturity. We do not add studies, classifications or shared controls such as replications. [Design, controls and limitations](../phase5/continuation/RNA.md)

Before coupling expression and function, paired measurements of cell identity, survival and activity are required in the same unit, with independent differentiations and lineages. STAT3 RNA is not phosphorylation. RNA of CLRN1 does not quantify glial support.

## Reproduction

The [report](../../manifests/matrix/tissue.json) records hashes of the five aggregate tables and the original TAR. Offline mode uses these tables and total IDUA omissions registered in the code. Optional conference validates SHA-256 of [original file](../../manifests/phase5_ext/lysosome_sources.csv) before processing the eight matrices with the [historical reader](../../scripts/phase5_ext/lysosome_rpe.py). This second route was executed in edition 3.

```sh
python -m retina_matrix.tissue | cmp - manifests/matrix/tissue.json
python -m unittest discover -s tests/matrix -p 'test_tissue.py'
python -m retina_matrix.tissue --source /data/GSE220155_RAW.tar | cmp - manifests/matrix/tissue.json
```
