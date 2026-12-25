# Standards in 96 gene variants

**The clearest signal was the combination of location and amino acid substitution type.** The distribution of the classified variants differs from that of the rare reference variants. The analysis did not identify a reliable periodicity, a mutation clock or a general signature of the translation rhythm. The records describe different people and families. Sorting the positions in the protein does not reveal the order in which the mutations arose.

[Protocol prior to comparisons](protocol.md) · [Atlas and filters](../mutation-atlas/README.md) · [Cross-checks with experiments](../findings/README.md) · [Main tests](dna/tests.csv) · [Pairs](dna/pairs.csv)

## 1. What changes are repeated?

We compared 480 pairs to 46 genes. Each pair contains a variant of RP the strict cutout and a rare exchange of the same gene in gnomAD. A larger Grantham distance indicates greater chemical difference between the two amino acids of substitution.

| Measure | RP | Reference | Difference with 95% interval per gene | q |
|---|---:|---:|---:|---:|
| Distance from Grantham | 101.81 | 79.84 | +21.97 [16.96 to 26.97] | 0.000085 |
| Change of load class | 50.0% | 36.0% | +13.96 percentage points [6.46 to 22.25] | 0.000085 |
| Absolute difference in hydropathy | 3.29 | 2.67 | +0.62 [0.45 to 0.85] | 0.000085 |
| It involves cysteine | 18.33% | 8.96% | +9.38 percentage points [3.91 to 13.82] | 0.000146 |

Grantham's difference was +24.17 in 182 pairs of **RHO, USH2A and EYS** and +20.63 in the 298 pairs of **43 genes reserved**. The load and hydropathy also underwent adjustment in both groups. For cysteine, q was 0.05077 in the first group and 0.000714 in the second. A same laboratory or interpretation criterion may be present in both groups. This separation is an internal check.

**Control independence.** The direction of the four effects remained positive in [500 new pairings](dna/rematching.md). Grantham's difference was +18.05, +15.33 and +16.76 when demanding the same context of 3, 5 and 7 bases, respectively. With seven bases left only 50 pairs and q was 0.122. With 199 benign controls of the ClinVar, the difference was +33.35. When also fixing the original amino acid and base position on the codon, it was at −0.91, q = 0.690. This last control practically determines the chemical exchange in many codons. The signal depends on the composition of the positions reached and does not allow inferring a property independent of the sequence. [All panels](dna/sensitivity.csv)

There's a risk of circularity. The clinical classification itself may incorporate knowledge about conservation and severity of substitution. GnomAD includes carriers and may contain pathogenic variants that are not yet classified. We do not infer that chemically drastic mutations appear more frequently, that are specific to the RP or that an individual has a diagnosis.

## 2. Do positions group or obey cycles?

Eight genes had at least ten pairs. We tested separately the distance between consecutive positions, the largest difference in windows and the greatest difference in spectral power. The table shows q values already adjusted. The window column indicates where the difference was maximum, including when inconclusive.

| Gene | Pairs | q spacing | Window | q of window | Frequency |
|---|---:|---:|---:|---:|---:|
| USH2A | 101 | 0.00208 | 0–10% | 0.204 | 0.616 |
| RHO | 59 | 0.00023 | 45–55% | 0.011 | 0.05077 |
| CRB1 | 54 | 0.258 | 80–100% | 0.248 | 0.261 |
| ABCA4 | 52 | 0.271 | 0–20% | 0.616 | 0.336 |
| EYS | 22 | 0.00506 | 85–95% | 0.114 | 0.401 |
| PRPH2 | 22 | 0.00023 | 40–60% | 0.019 | 0.267 |
| NR2E3 | 11 | 0.602 | 75–85% | 0.720 | 0.588 |
| PDE6B | 10 | 0.230 | 60–80% | 0.220 | 0.380 |

**Spacing.** EYS, USH2A, RHO and PRPH2 had smaller logarithmic gaps than their peers. In RHO, 59 alleles reached 40 positions. Empaths increase concentration. By using uniform positions or drawing among all possible missense substitutions, the eight genes appear grouped. These simple references ignore selection and coverage. Paired comparison restricted the result to four genes. [Statistics per gene](dna/space.csv) · [Simple references](dna/nulls.csv)

**Appearing cycle in RHO.** The 2-40 residue scan found its highest peak in the upper limit, q = 0.05077. By zooming up to 80, the maximum has changed to 55. Counting each position once, the p of the search until 80 was 0.343. In a trafficking assay with 348 positions, the p was 0.065. After excluding the positions of the two groups, there were 256 positions to confront the expected phase of the cycle with the assay. Correlations were 0.093 and 0.120 for 40 and 55, respectively, both with q above 0.32. The forecast failed. A test directed only to the peak chosen with the data itself would be optimistic. [Sweeping](dna/rho_spectrum.csv) · [Forecast in separate positions](dna/rho_phase.csv)

Additional RHO checks are exploratory. For unique positions, we kept the shared ones and redistributed the others preserving the totals. For the functional map, we swap the average trafficking after removing the mean by topological class. For the phase, we project the positions on the difference of the phase vectors of the groups and test the correlation with trafficking loss, with circular rotations within each segment and 100 A thousand repetitions. The review of the [exon edges](../mutation-atlas/boundaries.csv) changed the controls, so all the estimates here use the corrected pairs.

## 3. What happened to the five mathematical hypotheses?

| Question | Test performed | Readout |
|---|---|---|
| M01 · Domain limits | 181 pairs with annotation valid in both members | 38.1% against 37.0% at extremes, q = 0.969. No convincing enrichment. |
| M02 · [Sequence and translation](rna/README.md) | 385 pairs with full windows | Difference of +0.00087 in the asymmetry of codon use, q = 0.978. No direct pause measure. |
| M03 · [Chemistry and structure](proteins/README.md) | Substitutions in 46 genes and 6,612 The Commission has decided to initiate the procedure. RHO | Chemistry separates groups. The gain in forecasting with the 3D structure was inconclusive in another case. |
| M04 · [Metabolic threshold](networks/README.md) | PDE6B training and RP2 and PRPF31 test | Average absolute error 0.609 versus simple mean 0.564. The rule didn't transfer. |
| M05 · [Network neighborhood](networks/README.md) | Physical network and aggregate data from 14 genetic groups | None of the 24 associations have been adjusted. The apparent relationship depended on the cut of the calls. |

## 4. How to repeat and interpret the tests

- We selected missense SNVs of gnomAD v4 exomas in GCh38, approved filters, positive count, at least 100,000 alleles evaluated and frequency below 0.01%. We excluded P/LP and P/LP RP contributors submissions from the catalogue. Unreplaced draw within each panel and gene, same guided substitution in the transcript and same presence of CpG around the altered base. Seeds by gene and panel. The panels with exact context require bases in the same exon.
- Distances use [AAindex](https://www.genome.jp/aaindex/) GRAR740104 and the scale of Kyte and Doolittle. K/R have charge +1, D/AND −1 and the remaining 0. A trade involving cysteine counts in any direction. For M01, we demand identity of the MANE sequence with UniProt, available in 80 genes. We use the first and last fifth of the domain, repetition or transmembrane propeller of smaller extent that covers the position.
- Each contrast with at least 20 pairs use 100 A thousand bilateral exchanges exchanging labels within pairs. The mean gives equal weight to the pair. For five or more genes, percentile intervals use 10 A thousand re-samples of entire genes. Repeated positions and shared criteria limit independence. The ranges do not include classification uncertainty.
- The spacing statistic is the mean of ln(1 + distance) after sorting positions and retaining ties. Windows cover 5%, 10% or 20% of the length, with a half-window step. For each whole period T, the power is |Σ exp(2πi × posição / T)|2 divided by the number of alleles. We recalculate in each permutation the absolute maximum difference between groups in all search for windows or periods.
- Empirical p incorporates an extra count in the numerator and denominator. Benjamini–Hochberg controls the rate of false discoveries under the method's assumptions. The main family brings together 27 contrasts and 24 spatial tests. The alternative, simple null panels, structural, metabolic and network tests have separate adjustments. The screening threshold is q below 0.05. The results overlap and are not independent replicas.

With Python 3.12 and [dependencies](../scripts/requirements.txt), the first command recalculates the networkless statistical core from published pairs. The rest demand the [atlas cache](../mutation-atlas/README.md) or [rhodopsin fonts](proteins/README.md). Turn it at the root. The subdirectories of proteins and networks have their own commands.

```sh
python3 mathematical-patterns/dna/test.py
python3 mathematical-patterns/dna/rematch.py
python3 mathematical-patterns/dna/controls.py
python3 mathematical-patterns/dna/spectrum.py
```

[Classes in all genes](dna/classes.csv) · [Shannon replacement and entropy in bits](dna/substitutions.csv) · [Contexts in the sense of the transcript](dna/contexts.csv). The 12 substitutions in the substitution table follow the genomic sense. Entropies vary with sample size and are not randomness tests.
