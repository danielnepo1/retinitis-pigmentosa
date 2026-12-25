# What do the retinas and organoids say about the hypotheses?

**The combined signal of CLRN1 and STAT3 was not generalized.** It deserves to be investigated as a possible response from some models of RP. The most important result of the external test was to delimit this idea. We use exclusively public expression matrices. The analyses are descriptive, without estimating therapeutic efficacy.

## 1. Where do genes appear in healthy human retina?

We added cell class counts to each donor before calculating the median between donors. So each qualified donor weighs once. In [GSE137537](https://pubmed.ncbi.nlm.nih.gov/31653841/) there 20,091 cells and three donors. In [GSE148077](https://pubmed.ncbi.nlm.nih.gov/32555229/) there 84,982 And seven, respectively. As **105,073 cells** match the entry of the analysis. Filters reduce the total usable in each class. The numbers below are median counts per million (CPM). Columns A and B correspond to the studies in the order cited.

| Gene | Rods A | Cones A | Rods B | Cones B | Interpretation |
|---|---:|---:|---:|---:|---|
| TXNIP | 4.32 | 63.05 | 5.34 | 12.90 | Higher value in cones in both studies. Low cell fraction with signal. |
| NXNL1 | 209.37 | 105.08 | 57.48 | 120.58 | The order of the classes is reversed. Do not separate RdCVF from RdCVFL by total RNA. |
| SARM1 | 29.31 | 63.05 | 8.72 | 11.09 | In cones, 3 of 3 and 4 of 6 donor with signal. Activity of the enzyme remains unknown. |

Atlases cover 174 and 179 of 184 genes. In 174 common genes, Spearman's rank correlation between atlases was 0.899 for rod, 0.815 for cones, 0.829 for bipolar and 0.404 for ganglions. Removing genes with both medians zero, the values of rod and cones increased to 0.890 and 0.733. On the outskirts, Rods maintained 0.860 and ganglions fell to 0.218. A second qualified donor of peripheral cones was missing in study B. Do not add the periphery to the set.

In GSE148077, the median **CLRN1** in Müller glia was 204.16 CPM, with detection in seven of seven donors. In GSE137537 the broader macroglia category had 271.19 CPM. We don't match both classes. Pigment epithelium class is absent from these atlases. Signs of environment RNA, capture efficiency and regional dissection limit comparisons. Presence of RNA does not prove protein location or activity.

[Groups and exclusions](groups.csv) · [Estimates and quartiles](expression.csv) · [Full agreement](agreement.csv) · [Matrixes and identifiers](matrices.csv)

## 2. What changes are repeated in human organoids?

We cross-referenced the 183 genes mapped in two studies. In [RP2](https://pubmed.ncbi.nlm.nih.gov/32531192/) we compared the groups KO and R120X with the control day 150. In [PRPF31](https://pubmed.ncbi.nlm.nih.gov/35974011/) we compared the symptomatic group Cys247X with the isogenic reference at days 100 and 130. Each contrast compares replicas of cultures. Maturation stages, lineages and causes are different. There are groups that share controls. Four comparisons do not represent four independent cohorts.

Screening retained genes with at least 1 CPM in both medians, common direction and preserved signal by omitting one replica at a time. The values are log2 of the ratio between medians after adding 1 CPM Each. Positive values indicate greater abundance in the affected group.

| Gene | RP2 KO | RP2 R120X | PRPF31 D100 | PRPF31 D130 | Did you keep it with the other controls? |
|---|---:|---:|---:|---:|---|
| AGBL5 | +0.07 | +0.11 | +0.06 | +0.06 | No |
| CLRN1 | +0.53 | +0.61 | +0.44 | +0.33 | Yes |
| CLU | +0.52 | +0.52 | +0.37 | +0.39 | No |
| HIF1A | −0.42 | −0.36 | −0.29 | −0.21 | No |
| HKDC1 | +0.63 | +0.45 | +0.48 | +0.94 | No |
| STAT3 | +0.50 | +0.61 | +0.35 | +0.20 | Yes |

With the two additional comparators of PRPF31, asymptomatic and control at each time, there were left **CLRN1 and STAT3** in eight contrasts. At a threshold of 5 CPM, only **STAT3**. The larger floor excludes CLRN1 by low expression in the RP2 model. Filters were chosen during exploratory analysis. They're not tests of significance and they don't eliminate false positives.

**Competing explanation.** The increase in CLRN1 may reflect more glia in culture. We calculated by log2 sample[(CLRN1 + 1)/(marker + 1)) and we compared medians. The difference was positive in seven out of eight contrasts with GLUL and five out of eight with RLBP1. With RLBP1, the two isogenic contrasts of PRPF31 reversed the signal. Both markers may vary with maturation or disease. This test does not precisely discount the cellular ratio.

[Results by gene and contrast](models.csv) · [Screening without hiding faults](../cross-study-analysis/screening.csv) · [Marker test](sensitivity_clrn1.csv) · [GEO provenance](geo.csv)

## 3. The forecast is sustained in RDH12?

We consulted the public data of [RP dominant](https://pubmed.ncbi.nlm.nih.gov/40365019/) and [Congenital amaurosis of Leber recessive](https://pubmed.ncbi.nlm.nih.gov/42884126/) After triage. We found the same ones. 20 columns and identical values in 21,862 shared lines between GSE271751 and GSE283720. We counted once the eight reference samples and the twelve dominant ones. The second series adds four recessives. The table uses median differences in the stabilized variance scale (STV) provided by the authors. Do not add these magnitudes to the CPM ratios.

| Gene | Dominant vs reference | Subgroup A1 | Subgroup A2 | Recessive vs reference |
|---|---:|---:|---:|---:|
| CLRN1 | −0.650 | −0.814 | −0.508 | −0.585 |
| STAT3 | +0.041 | +0.105 | −0.047 | −0.197 |

The reduction of CLRN1 contradicts the forecast of universal increase. The small aggregate contrast of STAT3 covers opposite signals in the subgroups defined by the headers. This divergence may result from maturation, composition or genetic background. It does not allow to attribute causality to RDH12. [Table of 175 genes](rdh12.csv) · [Sources and signatures of the archives](rdh12_sources.csv)

## 4. A Pharmacological Lead That Requires Caution

The [preprint on halofantrine](https://pubmed.ncbi.nlm.nih.gov/42183349/) It provides GSE327431. In the same strain affected by variants in CEP290, five replicas with the substance and five with vehicle showed log2 ratios of +0.80 in BSG, +0.63 in SLC2A1 and −0.27 in NXNL1. These genes were inspected for their role in question H01. Mixed direction and lack of other lineages prevent inferring metabolic rescue. We do not measure glucose transport, protein or visual improvement. There was no independent confirmation of safety or clinical efficacy.

## 5. Search decision

A [Question H02](../hypotheses/README.md#h02) it becomes specific to RP2 and PRPF31. The priority is to verify the direction within the same cell type in data from other strains, controlling maturation and loss of rods. Interpretation weakens if the signal disappears within these classes. Studies of [Usher 3A](https://pubmed.ncbi.nlm.nih.gov/42545893/) and [STAT3 signaling in rods](https://pubmed.ncbi.nlm.nih.gov/41992230/) support the relevance of compartments. None of them demonstrate a causal link CLRN1–STAT3 in these two genotypes.
