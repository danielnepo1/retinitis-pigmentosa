# D01 · independent numerical review

**The transfer forecast lost to the zero reference.** The direction at P18 matched the training contrast, but the forecast was too negative by 2.0154 log2 units. The [protocol](PROTOCOL.md) rejects a gain from transferring the full rd10 contrast in this comparison. Whether the two models share upstream or downstream mechanisms remains unresolved.

## Scope and sequence

A second computational reviewer identified the target series during the metadata search. After the forecast was frozen and outcomes opened, that reviewer started with the protocol, public counts, GEO metadata and Ensembl annotation. The reviewer calculated the results in a separate script without importing the project, then read the project code and results and ran `python -m retina_discovery verify` (PASS, REFUTED). This checks extraction, arithmetic and interpretation. The reviewer shared the workspace, contributed to study selection and did not serve as an independent custodian or biological replicator.

Protocol commit `9c9d22021c56897726daa1abf165d04d10c345b4` precedes freeze `e2b5f9481741220b06f2dc33ca4bd5cd1ea6b1b7`. The freeze includes the training panel and [forecast](../../manifests/discovery/prediction.json). The target panel and result were absent. The protocol and transfer code matched the recorded SHA-256 values. After opening, the extractor gained source hash checks and a rule to read the library identifier before the first underscore in target column names. All 22 prefixes match unique GEO sample titles. These observations support local version ordering only. Git cannot certify first access to a public file.

## Source and unit checks

| Input | Audit |
|---|---|
| [GSE169527](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE169527), [GEO series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE169nnn/GSE169527/matrix/GSE169527_series_matrix.txt.gz) | Confirmed P24 saline groups GSM5208753–54 and GSM5208758–60 by title, genotype and treatment. Excluded all six GSK libraries. The extraction protocol identifies the right retina from each animal. Only two WT and three rd10 libraries contribute. No litter or batch adjustment is possible from those fields. |
| [GSE334684](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE334684), [GEO series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE334nnn/GSE334684/matrix/GSE334684_series_matrix.txt.gz) | Confirmed GSM9793198–9793219, A2–6 and B1–6 at P12, C1,2,3,5,6 and D1–6 at P18. The counts agree with the group sizes in [Table 1, RNA-seq](https://pmc.ncbi.nlm.nih.gov/articles/PMC13587835/). The series gives library replicates without an animal, eye or litter key. |
| Annotation | In Ensembl release 67, NCBIM37, each chosen gene name maps to a unique gene ID across its GTF records. The other matrix uses exact mouse symbols. All 162 included marker counts are positive integers. Rho and Pde6b contribute no counts to the score. |

The two studies use distinct BioProjects and 27 distinct, retained GSM identifiers. The P24 data use HISAT2/mm9 and HTSeq. The P12/P18 study uses STAR/mm10 and HTSeq with GENCODE M25 per [section 2.7](https://pmc.ncbi.nlm.nih.gov/articles/PMC13587835/). Genotype, age, facility and analysis pipeline change together **between** studies. The cross-study miss cannot be assigned uniquely to any one of them.

SHA-256 of the compressed originals used for review

| Source | SHA-256 |
|---|---|
| [GSE169527 counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE169nnn/GSE169527/suppl/GSE169527_G764_merged.HTSeq.out.csv.gz) | `c23b941a43cbafd45c6b7bddffb7b06adfae18d7d4826c47f6238b6b9e33a030` |
| [GSE334684 counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE334nnn/GSE334684/suppl/GSE334684_readcounts.txt.gz) | `34a179c6410fa449e28acb3ca55f82d6d0f81b00a5f6a0dfdcc7eae7287af26f` |
| GSE169527 series matrix | `80909cdb1b3f9400b4f3f8d9fb7915181a450a8d956b206c5eb2fa51c48e4602` |
| GSE334684 series matrix | `78db19b807a5873e0e011c76665c66b050ac9d50a4b3963dbf6816c81fd1cd58` |
| Ensembl 67 mouse GTF | `db26bfb1e4d487149759d1590e836d7a08152785418b25ee32c0ffc5e28d135f` |

## Independent calculation

For each library, form the integer product of the three rod counts and the integer product of the three cone counts. Take log2 of their ratio and divide by three. With equal scaling of all markers the change is zero. Halving just the rod counts gives −1. These synthetic controls test arithmetic. No independent biological positive control was available.

| Contrast | Mean WT | Mean mutant | Mutant minus WT | Nominal 95% resampling interval |
|---|---:|---:|---:|---:|
| rd10 P24 training | 5.296320 | 3.004987 | −2.291332 | [−2.457233, −2.070837] |
| P23H P18 primary | 5.033490 | 4.757578 | −0.275911 | [−0.356395, −0.194148] |
| P23H P12 secondary | 4.570607 | 4.684595 | +0.113987 | [−0.037859, +0.281821] |

The independent calculation used 10,000 within-arm resamples of libraries with replacement in the row order above, WT then mutant, with NumPy PCG64 seed 4701. The intervals use linear percentiles. With five training libraries, the empirical distribution cannot represent all biological variation. The training interval is a review diagnostic. Intervals assume independent library draws and omit dependence from shared animals, litters or batches.

- Absolute errors for full transfer, no shift and half transfer were 2.015421, 0.275911 and 0.869755 log2 units. Gain was −1.739510 [−1.903036, −1.578542]. Including training resampling gave [−1.979965, −1.485475].
- The secondary P18 minus P12 contrast was −0.389899 [−0.577790, −0.215165]. These are cross-sectional groups. The age comparison cannot establish temporal order in an individual.
- Omitting the Gnat, Cnga and Pde6 pairs in turn gave gains of −1.525801, −1.804616 and −1.888112. Deleting one library at a time gave gains from −1.849757 to −1.662014. Deleting P12 libraries leaves the primary contrast unchanged.
- All 81 derived pair scores agreed within 3 × 10⁻¹⁵, and the recomputed contrasts, gains and interval endpoints agreed with the [result](../../manifests/discovery/result.json) within 10⁻¹². These tolerances describe numerical agreement.

## Post hoc checks on the decision

The verdict also follows from the observed ranges. With a negative forecast D, the forecast beats zero only when Y < D/2. Here D/2 = −1.145666. Even the smallest mutant score minus the largest WT score at P18 is −0.454951. The least negative possible resampled training contrast is −2.030099. Consequently, **every** within-arm resample from the observed libraries gives negative gain, even with training resampling. This finite-sample check says nothing about unseen libraries.

Target columns have apparent run/lane suffixes. The counts alone do not establish the laboratory meaning of each suffix. At P18 the suffix `23CT7NLT4_L4` occurs only in D2 and D3. Excluding those two libraries for a sensitivity check gives Y = −0.264308 and gain = −1.762717. The other P18 suffixes contain both genotypes.

| Suffix | WT | P23H | P23H minus WT |
|---|---:|---:|---:|
| 235L7WLT4_L4 | 3 | 1 | −0.323164 |
| 235L7WLT4_L5 | 1 | 2 | −0.236842 |
| 235L7WLT4_L6 | 1 | 1 | −0.332262 |

All P12 headers end in `235L7WLT4_L4`. These small strata cannot rule out batch effects. No exclusions or adjustments from this check enter the registered result.

The observed RNA balance can change through cell proportions, maturation or transcription within cell types. The two terms in the protocol's log-additive model have identical sensitivities. An independent test would need new, stage-matched cohorts with balanced processing, stable animal identifiers and paired measurements of cell numbers and cell-resolved RNA. Electrical response requires its own measurement. The comparison remains retrospective F2 with one primary target contrast and no clinical validation.
