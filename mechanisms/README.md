# From gene to outcome

The [initial atlas](../data/atlas.csv) It brings together 98 entries from Orphanet to ORPHA 791, including two candidates. The [13 groups](../docs/mechanisms.md) distinguish phototransduction, visual cycle, ciliary transport, RNA processing, metabolism and other functions. The [expanded catalog](genes.csv) solves the 98 symbols and adds 86 [context genes](genes_additional.txt), totaling 184. The “Complementary” classification may include cellular markers, comparators of other diseases, pathway components and experimental targets.

| Chain point | Example | Measure discriminating explanations |
|---|---|---|
| Primary defect | RPE65 and chromophore recycling | Mobility with low light and sensitivity in eyes with viable retina |
| Outer segment | RHO and stability, RPGR and ciliary transport | Durable function beyond protein location |
| Excitability | PDE6B, cyclic GMP, CNG and PARP channel | Loss speed in phenotypes with distinct channel activity |
| RNA Processing | PRPF31, USH2A and small nuclear RNAs | Transcrite, functional protein and visual effect by variant |
| Fabric support | MERTK in epithelium, CLRN1 in Müller glia | Phagocytosis and glial integrity in parallel to photoreceptor function |
| Secondary loss | NXNL1, availability of substrates, NAD and SARM1 | Longitudinal central function conditioned to the initial reserve |
| Remaining circuit | Noise associated with retinoic acid | Location, temporal resolution and navigation under comparable conditions |

The sources of each connection are in [Questions](../hypotheses/README.md) and [comparisons](../other-diseases/README.md). The sequence varies according to the subtype. Similar symptoms can have distinct cellular causes.

**Reading the columns.** Ensembl symbols, aliases and identifiers were mapped by [HGNC](https://www.genenames.org/). ClinVar fields come from [summary by gene](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/gene_specific_summary.txt) date 20/12/2026. They count total alleles, alleles reported as pathogenic or probably pathogenic and alleles with conflicts **under all conditions**. Missing values were left blank. These counts do not measure prevalence, penetrance, strength of evidence of RP or personal eligibility.
