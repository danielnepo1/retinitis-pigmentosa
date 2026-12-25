# M04 and M05 • Does metabolism anticipate visual loss?

**The results do not support a universal metabolic threshold or clinical prediction based on protein distance.** In organoids, a threshold rule had a greater error than the mean when changing genotype. In the network, an initial sign of association with the electrical response of the retina was sensitive to the confidence cut of the connections. The difference between these findings and a direct clinical measurement is essential to decide the next test.

![To the left, contrasts between organoids PDE6B and controls at five ages. On the right, the relationship between proximity in the physical network and lower initial amplitude changes with the cut between the same nine genes.](dashboard.svg)

[Decisions prior to the examination](design.md) · [Contrasts per gene](markers.csv) · [Time tests](temporal.csv) · [Proximity per gene](distances.csv) · [Aggregated clinical results](associations.csv)

## M04 • A common threshold should work outside the series used to find it

The original question requires joint series of **metabolic flow and cone function**, before, during and after the acceleration of loss. None of the four organoids sets have these measurements in sequence. We did a more limited test. Does the expression of genes associated with metabolism identify a consistent change in the expression of cone markers?

We chose HK2, PKM, LDHA and SLC6A6 from the [study on glycolysis in models of RP and organoids USH2A](https://pubmed.ncbi.nlm.nih.gov/41569027/). PKM aggregates isoforms and SLC6A6 acts in taurine transport. The cone panel includes ARR3, GNAT2, CNGB3 and PDE6C. As contrast, we included RHO, SAG and PDC in the rod panel. The expression of these genes depends on the maturation and composition of the culture. PDC is not exclusive to the rods.

### A new time set in PDE6B

We added [GSE141531](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141531), associated with [Gao and collaborators](https://pubmed.ncbi.nlm.nih.gov/32211407/). There's **one sample per group at each time**. The times correspond to distinct cultures of an affected lineage and one of reference. The chart line only connects the observed contrasts.

| Model day | Control day | Metabolism | Cones | Rods |
|---:|---:|---:|---:|---:|
| 90 | 90 | +0.261 | +0.964 | +0.499 |
| 123 | 120 | −0.411 | +0.151 | +1.138 |
| 151 | 150 | −0.451 | +1.098 | +1.453 |
| 180 | 180 | −0.113 | −0.421 | +0.239 |
| 230 | 230 | −0.651 | −0.889 | +0.551 |

Each entry is the median of the module in the RNA contrast of the affected lineage with the reference. For each gene we calculate log2[(median CPM in the model + 1)/(median CPM in control + 1)]. CPM are counts per million, calculated with the entire library. A negative number may mean lower expression per cell, less cells of a different class or maturation. It doesn't estimate the fraction of missing cones.

### What can resist reference changes?

- The change between the initial contrast and the end was **−1.989 for cone markers in PDE6B** and **+1.032 in PRPF31** ([GSE206529](https://pubmed.ncbi.nlm.nih.gov/35974011/), days 100 and 130, isogenic reference). Change is calculated per gene before taking the median. Ages and lineages differ. In PRPF31, the difference remained negative in both stages and only approached zero.
- The metabolic panel had a temporal change of −0.784 in PDE6B and +0.137 in PRPF31. The values adjusted by the other tests were 0.052 and 0.736. Among the 13 metabolic contrasts, only PRPF31 at 130 days had q less than 0.05 (median −0.425, q = 0.034).
- In [RP2](https://pubmed.ncbi.nlm.nih.gov/32531192/) at 150 days, the two comparisons shared the reference group. The metabolic panel was below the control and the cone panel above, both in the KO group and in R120X. In [Dominant RDH12](https://pubmed.ncbi.nlm.nih.gov/40365019/) and [recessive](https://pubmed.ncbi.nlm.nih.gov/42884126/) the contrast of cone markers was negative. The metabolic signs were opposite. For RDH12 we used differences in the VST scale published in GSE283720, preserving the shared controls. The magnitude of this scale cannot be combined with the CPM ratios.

**Specificity test of gene sets.** For each marker, we draw a gene among the 300 closest in expression in the reference, excluding the 11 markers. In temporal contrasts pairing simultaneously considers the values of beginning and end. We repeat 100,000 times, without repeating a gene within a set. Bilateral p uses twice the smallest empirical tail with a score correction. We applied Benjamini–Hochberg to the 39 tests, 11 age contrasts or genotype plus two temporal changes, each in three modules. The 2.5–97.5% percentiles in [temporal.csv](temporal.csv) describe the null of random sets. The sets are not paired by coexpression or cell type. These tests do not measure uncertainty among patients, and the lack of PDE6B replicas prevents inference on the population.

### Attempt to transfer a change point

After viewing these data, we adjusted a two-level exploratory model in PDE6B. It predicts the median of the cone panel by the metabolic panel range measured at the same time. We tested the average points between ordered consecutive values, with two or more times on each side. The criterion was to minimize quadratic error requiring an increasing relationship. The adjustment uses only the five pairs of PDE6B. The external comparison to the adjustment uses both contrasts of PRPF31 and the two of RP2, all in CPM and already seen before this further analysis. The reference provides the mean of the cone panel in PDE6B for any observation.

| Measure | Result |
|---|---:|
| PDE6B adjusted cut-off point, log2 scale | −0.262 |
| Average absolute error of the two-level model in PRPF31 and RP2 | 0.609 |
| Average absolute error using only the mean in PDE6B | 0.564 |
| Cut change when removing one marker at a time | −0.662 to +0.056 |

The two-level model missed more. The result remained unfavorable by changing the pseudo-count of 1 CPM to 0.5 or 5. By removing HK2, the meaning of the comparison changed. The adjustment is unstable and does not estimate temporal anticipation, energy flow or a treatment threshold. [All forecasts](step.csv) · [Error sensitivity](performance.csv)

## M05 • Does physical proximity help to predict gravity?

We use published abstracts from [Commander and collaborators](https://pubmed.ncbi.nlm.nih.gov/37261916/). A [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10445682/#T1) it contains baseline averages of the electroretinogram amplitude (ERG) of cones in 14 genetic groups, with 473 evaluations in total. A [Supplemental Table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10445682.1/jciinsight-8-167546-s046.pdf) contains progression rates for five of the groups. ERG measures the electric response of the retina. Initially low amplitude and faster annual fall are distinct outcomes.

| Gene | Annual average amplitude loss remaining at 30 Hz | IC semi-width of 95% in percentage points |
|---|---:|---:|
| EYS | 16.0% | 2.9 |
| USH2A | 15.0% | 1.5 |
| PRPF31 | 9.6% | 2.2 |
| RPGR | 9.0% | 1.8 |
| RHO | 6.8% | 1.5 |

The rates summarize observations of supplementation studies, with selection by measurable initial amplitude. They do not correspond to cell loss or controls without any treatment. The arms and inclusion criteria differ between analyses. The historical estimates available for four genes have possible overlapping of participants and difference of criteria in RPGR. [Transcription of the clinical abstracts used](cohort.csv)

### Network and testing

The [STRING 12.0](https://string-db.org/) offers a [network of human physical associations](https://stringdb-downloads.org/download/protein.physical.links.v12.0/9606.protein.physical.links.v12.0.txt.gz) with [protein symbols](https://stringdb-downloads.org/download/protein.info.v12.0/9606.protein.info.v12.0.txt.gz). The links may represent participation in the same complex and do not reveal causal direction. The network aggregates tissues and may favor more studied proteins. We stop by a single symbol, without replacing genes unmapped by neighboring proteins. Among the seven absent or ambiguous symbols, five are nuclear RNAs without protein products.

For each protein, we use the mean of the inverses from the minimum number of bindings to the reference proteins in the main component. High values correspond to greater proximity. The list was restricted to the available anchors. H01 lost NXNL1 and LDHB and the metabolic module M04 lost SLC6A6. The H01 index covers BSG, SLC2A1 and TXNIP. The M04 covers HK2, PKM and LDHA. [All anchors](anchors.csv) · [96 genes in both cuts](distances.csv)

| Network cut | Atlas Genes in the Main Component | Groups with initial ERG | Groups with fall rate | Correlation with lower initial ERG for M04 |
|---|---:|---:|---:|---:|
| 400 | 74 of 96 | 12 of 14 | 4 out of 5 | +0.579 |
| 700 | 52 of 96 | 9 of 14 | 4 out of 5 | +0.004 |

**A sign that didn't hold up.** For M04 in the 400 cut, the crude p was 0.053 and q = 0.863. The 95% range by resample of the 12 genes was −0.12 to +0.94. By restricting both cuts to the same nine genes, the correlation still increased from +0.699 to +0.004. The change of the bonds influences the result even while maintaining the genes fixed.

The positive control, proximity of GNAT1, CNGA3, GRK1 and GNGT1 in genes noted as “light signal”, gave correlations of +0.486 e +0.593 in both cuts (e.g., empirical p close to 0.00001). Retrieving this known grouping does not demonstrate prognostic capacity.

**Statistical specification.** We tested Spearman between proximity and initial amplitude with inverted signal, annual decline and historical decline, using higher values for greater loss. The permutations were bilateral, accurate for up to eight genes and with 100,000 draws for the others, applying the correction of a count in Monte Carlo. The 24 clinical trials form a family of Benjamini–Hochberg. None of them hit q below 0.05. With four genes, there are only 24 possible ordinations left. The two controls are reported separately. In a later analysis, we re-sampled the gene lines with replacement. 10.000 times and recorded the percentiles between correlation samples defined. Sharing mechanisms between genes limits the interpretation of all these measures. [Tests](associations.csv) · [Robust and re-sample](robustness.csv)

### Internal validation by gene omitted

For the initial amplitude, at cut 400, we adjusted a ridge regression with mean age and logarithm of one plus the number of protein connections. We add separately the proximity to each module. Standardization uses only training genes and quadratic penalty is fixed at 1 with free intercept. We've retained an entire gene every round. Every mean per gene has equal weight.

| Template | Mean absolute error in μV |
|---|---:|
| Age and number of connections | 2.590 |
| Add H01 | 2.574 |
| Add H03 | 2.774 |
| Add H06 | 2.381 |
| Add M04 | 2.026 |

The apparent error reduction with M04 is exploratory in 12 genes of one publication. The most demanding cut was below the minimum of 10 genes defined for prediction. The gene identity could not serve as a comparable predictor with only one observation per gene. The results do not establish that the network is beyond a clinical genetic model. [Individual group forecasts](prediction.csv)

## Search decision

For M04, the highest value test would be to re-analyze data combining energy flow and cone function measured repeatedly in the same biological units, with other comparable lineages and stages. Para M05, the most informative test would require an independent cohort, several people per genotype, basal and repeated measurement, stage adjustment and comparison with the genotype information and the initial implicit time of the ERG. None of the current signs justify changing a treatment option.

## Reproduction

With Python 3.12, NumPy and SciPy in [versions of the analysis](../../scripts/requirements.txt), run in this folder. The first command checks the tables without network. The others re-analyze from public sources.

```sh
python3 verify.py
python3 m04.py
python3 m05.py
python3 sensitivity.py
python3 figure.py
python3 verify.py --matrizes
```

The base seed is 20261224. The URLs and SHA-256 values are in [sources.py](sources.py) and on the manifesto [organoids](../../gene-expression/geo.csv) and [RDH12](../../gene-expression/rdh12_sources.csv). The additional source is the [GSE141531 count matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE141nnn/GSE141531/suppl/GSE141531_PDE6B_retinal_organoid_ref_trans_full_table.txt.gz). The clinical entry table is manual, with the two tables of origin indicated above. The raw data downloaded is outside the repository in the sister folder `redescache`. The programs reuse identical phase 2 matrices when available. No individual patient files are required.
