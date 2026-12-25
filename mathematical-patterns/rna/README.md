# M02 · Does the translation leave a signature?

The ribosome reads the messenger RNA in cracks called codons. An inherited variant is already present in DNA before this reading. What we can investigate here is whether the location of the variants follows certain combinations of codons. The bases available do not show the movement of ribosomes.

## Comparison

For each coding gene, we estimate the relative use of each codon among the synonyms in the other 90 atlas genes. We add one unit per codon and calculate **−log2 relative use**. A positive number represents a lower use than the mean of synonyms in this specific set. We used the reference transcript, no expression weights.

For a position i, we compared the mean of i+30 to i+50 with the mean of i−50 to i−30, including. Both windows need to be complete. The column `pausa` in [pairs.csv](../dna/pairs.csv) represents that difference. `codon` measures the change of use in the mutated codon itself. `juncao` records the three most exonical bases near an internal border and `terceira` indicates the third base of the codon.

| Measure | Pairs | Difference between RP and reference | q |
|---|---:|---:|---:|
| Asymmetries of windows | 385 | +0.00087 | 0.978 |
| Local change of use | 480 | +0.01536 | 0.857 |
| Junction proximity | 480 | +2.08 percentage points | 0.261 |
| Third base of the codon | 480 | − 2.29 percentage points | 0.261 |

The junction proximity showed a difference of 5.49 percentage points in the three initial genes, q = 0.0366, and zero in the remaining 43. The asymmetry has changed signal. **No reproducible pattern of codon use appeared.** There is no direct estimate of translation speed, local RNA structure or aberrant splicing. The five non-coding nuclear RNAs remain in the variant atlas and remain out of this analysis.

A direct verification would require ribosomal occupancy data in photoreceptors, expression and isoforms in the same material, as well as coverage and maturation controls. Rare codons in the studied gene set may be common in the retina.

[Complete table with alternative panels](translation.csv) · [Method and statistical adjustments](../README.md)
