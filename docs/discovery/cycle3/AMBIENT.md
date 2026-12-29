# C3-A2 v1 · What the filtered matrix cannot tell us

**Correction BLOCKED.** No adjusted estimate. [Unadjusted checks](SINGLECELL.md) and
[discordance](DISCORDANCE.md) address labels. No SRA reads were requested.

## Record linkage · 28 December 2026 UTC

[Series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183206), [directory](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE183nnn/GSE183206/suppl/),
[original hashes](../../../manifests/discovery/d03_sources.json#L9) and
[ENA, SRA and supplement receipts](../../../manifests/discovery/cycle3/ambient.json#L1).
Join GSM, BioSample, SRX and SRR keys. GSM5553304–5553307 map in GEO order to
SRX11985218, SRX11985219, SRX11985216, SRX11985217 and respectively to SRR15689044–45,
46–47, 48–49, 50–51 (common SRR156890 prefix). Public file identifiers only.
Each pair of runs belongs to one library from one animal with both retinas pooled.
Two P21 mice per genotype, one of each sex. Tags 1–4 agree across GEO descriptions and H5 attributes.
Neither run count nor sex balance establishes independence of litters.

The only listed series supplement was the filtered aggregate. Sample supplements were NONE.
The H5 provides aggregate called barcodes. We found no unfiltered per-library matrix,
original call lists with a pre-aggregation key, ambient controls or barcoded author labels there.
GEO records 10x 3′ v3, Cell Ranger 3.0.1 mkfastq/count/aggr with sequencing-depth normalization,
GRCm38.p5 release 91 (2018-02-26). Exact flags, call overrides, subsampling and reference digest
remain unverified. ENA listed 48,704,444,185 FASTQ bytes and SRA RunInfo 40,035 size_MB units.
Before considering reprocessing, verify preservation of barcode and UMI bases.

[Karademir et al., Methods and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/)
describe co-expression doublet exclusion and 25,484 final cells. Methods specify Seurat 3.1, GEO 3.2.
We inspected 16 supplement descriptions and opened workbooks 3 and 11 from PMC Open Data
after an archive timeout and HTML download pages. Workbook 3 has cluster markers, 11 has C04
differential genes. Gnat2 avg_logFC (natural log) is −0.66869, consistent in direction only. The two comparators
are absent from that list. Do not substitute zeros or equate the authors' coefficient with D03.
They report opsin changes too. OCT S1 used other littermates. EGR1 staining and qPCR cannot supply
the missing droplet or regional counts. Data availability points to GEO. A Zenodo API query for
GSE183206 returned HTTP 403. The search cannot establish global absence.

## Decision and unsent technical request

SoupX needs a credible background profile, negative markers and matched called droplets.
DecontX can operate without empties but needs informative clusters and contamination assumptions.
Mixed signatures and disease-dependent marker selection make a background fitted from those labels
a weak discriminator. Glial-marker captures are no blank. Neither method ran. If data arrive,
lock within-library estimates and controls before comparing paired uncorrected and adjusted outputs.
Check doublets, independent labels, false removal in positive controls, blank residuals, retention and
coverage for each animal. Keep uncalibrated disagreement unresolved.

> For GSE183206, could you make available the four pre-aggr raw_feature_bc_matrix and matched
> filtered_feature_bc_matrix files including features and called barcode lists, original to combined
> barcode mapping, aggr CSV, web summaries, exact Cell Ranger count/aggr flags and reference checksums?
> Could you share the Seurat version, QC and doublet criteria, final cluster and cell-type mapping
> with exclusion flags, and whether blanks, negative controls, independent labels, or matched regional
> counts and function exist? Please specify animal, litter, region, lane and batch linkage without
> personal identifiers, public deposition, permissible use and citation terms.
> Aggregate-only reporting is intended.

Draft only. No contact or upload. [Local audit](../VERIFY.md).
