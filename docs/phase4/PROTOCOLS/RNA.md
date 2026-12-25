# RNA · Phase 4 protocol

Registered on 12/24/2026, after auditing the sources and before performing the new contrasts. The historical signs CLRN1/STAT3 were already known; this specification does not make retrospective analysis a blind validation.

## Unit and questions

1. Revalidate identity of 20 RDH12 columns in GSE271751/GSE283720. Count controls/AD only once; keep VST separate from CPM.
2. Describe CLRN1 and STAT3 by etiology, time, class and floor expression (0, 1 and 5 CPM), without combining magnitudes between scales.
3. In PRPF31 GSE307923, there are four pools (WT/MUT × D85/D285), each pool gathering six organoids of three differentiations. The recoverable unit is pool; a donor/lined by genotype and n=1 by condition/time. No cell or differentiation lost in the pool will be inferential replica.
4. Separate recovered composition changes and expression within the class; do not call RNA metabolic flux, protein activity, survival or efficacy.

## Pilot and access

Reuse caches with SHA-256 checked. Pilot: genes and matrix WT D85 (~23.3 MB); inspect dimensions, integrate counts, cells with detected genes and memory. Expand to four matrices only if the compressed total continues below 160 MB and local execution/memory is moderate. Do not download FASTQ, complete healthy atlases (~943 MB) or RPGR RDS of 1.48 GB. Atlas: reuse public donor×class summaries with your manifestos. RPGR: metadata and access/cost limits, without claiming re-analysis of expression.

## Preprocessing PRPF31 exploratory

Whole non-negative counts. Main QC: at least 200 genes and at most 10% mitochondrial UMIs; sensitivity: 500 genes and 5%. Do not play SoupX/EmptyDrops/DoubletFinder; explicitly maintain this limitation. Sparse aggregation by pool×class, full library as denominator. Minimum 20 cells per class for expression. CPM = 10^6 × sum of gene counts / sum of all pool×class counts. Log2 Contrast[(MUT CPM+1)/(WT CPM+1)].

Conservative note by fixed panels independent of CLRN1/STAT3: NRL/GNAT1/GNGT1; ARR3/GNAT2/GUCA1C cones; Müller glia RLBP1/GLUL/SLC1A3; ganglionar SNCG/POU4F2/ISL1; bipolar VSX1/GRIK1/TRPM1; amacrines GAD1/GAD2/TFAP2A; horizontal ONECUT1/ONECUT2/LHX1; progenitors VSX2/SOX2/MKI67. Class requires >=2 markers detected, mean log1p score(CPM) >=1 and margin >=1 about second class. Other cells: not classified. Annotation is a hypothesis by markers, not equivalent to the authors' reference labels. RLBP1/GLUL also change with maturation; report sensitivity and abstention.

## Fixed modules and multiplicity

- Metabolism: BSG SLC2A1 TXNIP NXNL1 HK2 PKM LDHA LDHA LDHB SLC6A6.
- Oxidative stress: NFE2L2 KEAP1 SOD1 SOD2 CAT GPX1 HMOX1.
- Glia: GLUL RLBP1 GFAP AQP4 SOX9 CLRN1.
- Phototransduction: ARR3 GNAT2 CNGB3 PDE6C RHO GNAT1 PDE6B SAG.
- Inflammation: STAT3 IL6 TNF CCL2 NFKB1 RELATION.

Report coverage and median contrasts of the mapped genes; require at least three genes for summary. Modules are descriptive summaries, not unique sets or flows. Do not perform DE tests with cells as replicas. In sources without independent replication recoverable, p and q are absent with explicit reason; multiplicity is not resolved by manufacturing p. If sufficient independent replicates arise, any inferential analysis will require additional protocol and global BH in the gene-type×time family, including negative results. In this execution, there is no eligible inferential family.

## Robustez and classification

Leave-one-dataset-out directional: RP2 GSE148300, PRPF31 bulk GSE206529 and RDH12 deduplicated. Each series counts once; two shared times/controls are not replications. Consistency requires uniform direction in all eligible contrasts; divergence registers opposite signs; insufficiency registers absence, floor/QC or lack of units. CEP290 treated is separate pharmacological contrast. New scRNA is a descriptive extension, without mixing its composition/CPM scales to the VST or bulk.

Predicted artifacts: sources with hashes, recoverable unit manifests and explicit missing fields, audit RDH12, gene-type map×time×etiology, filters, modules, LODO, tables and graphs separated from composition and expression. Unit tests: invalid counts, CPM denominator, abstention, independence/deduplication, filters and scales. Do not alter historical products.
