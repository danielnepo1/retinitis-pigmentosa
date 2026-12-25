# RNA · Phase 4

**The data examined do not support a universal response of CLRN1 and STAT3 in RP.** Reproduction of previous data confirms divergence in RDH12. The extension to four PRPF31 libraries shows time-dependent signals, filter and putative cell group. The recoverable information does not allow inference between patients: there is a single pool by condition and time. Most cells were not classed in conservative annotation.

The [protocol](PROTOCOLS/RNA.md) was frozen before the new contrasts, after auditing the sources. The historical results were already known. Previous files have been preserved; new products are in [results/phase4/rna](../../results/phase4/rna/).

## Sources, rights and units

| Source | Access and recoverable unit | Decision of this implementation |
|---|---|---|
| Bellapianta et al., PMID 41595581; GSE307923; PRJNA1327834 | Four pools, WT/MUT × D85/D285. Six organoids of three differentiations were collected in each pool; cell lines WTSIi004-A and UNEWi004-A; lot GEO 202404. | Four sparse matrices and files of processed genes. Article CC BY 4.0; Public GEO without specific data license in the registration. |
| Li et al., PMID 39592612; SRP535874; Figshare 10.6084/m9.figshare.26240633.v5 | Eight libraries, D40/90/150/200, just two BioSamples. One affected cell line and control DYR0100. The study describes 2–3 organoids collected by time. | Confirmed metadata, no re-analysis of the RDS of 1,480,039,867 bytes or FASTQ. DataCite declares CC BY 4.0 for deposit; API Figshare returns null license. The article has a different license, CC BY-NC-ND 4.0. |
| Lane et al., PMID 32531192; GSE148300 | RP2, D150, 3 controls, 2 KO and 3 R120X. Cultures do not equal eight donors; KO is isogenic of control. | Reproduced from counts, CPM by entire library. Article CC BY 4.0. |
| Rodrigues et al., PMID 35974011; GSE206529 | PRPF31, D100/D130; cultures, clones and shared controls; separate RPE. | Descriptive re-analyzed counts. Article CC BY 4.0. |
| Méjécase et al., PMIDs 40365019 and 42884126; GSE271751/GSE283720 | Same 20 columns WT/AD; second series adds four AR. A1/A2 codes do not guarantee independent donors. | SHA-256 and values conferred; VST maintained, without conversion to CPM. Articles CC BY 4.0. |
| Kim et al., PMID 42183349; GSE327431 | CEP290, 5 HAL cultures and 5 vehicle of the same strain PEN1B; PEN8E is distinct control. | Separate pharmacological contrast of etiology. CPM published. Preprint CC BY 4.0; does not show clinical efficacy. |
| Menon et al., PMID 31653841, GSE137537; Yan et al., PMID 32555229, GSE148077 | Healthy Atlas, 3 and 7 donors, 105,073 input cells; historical summaries by donor×class. | Re-used aggregate summaries and CELLxGENE versions. No new download of the seven H5AD (842.7 MB). Articles CC BY 4.0; the article license was not automatically assigned to the service. |

URLs, versions, transformations and SHA-256 are in [rna_sources.csv](../../manifests/phase4/rna_sources.csv). The raw metadata are in the external cache. [GEO samples](../../manifests/phase4/rna_samples_geo.csv), [ScRNA units](../../manifests/phase4/rna_units_sc.csv), [bulk units](../../manifests/phase4/rna_units_bulk.csv), [RDH12 deduplicated](../../manifests/phase4/rna_units_rdh12.csv) and [RPGR](../../manifests/phase4/rna_units_rpgr.csv) They expose the unsolved fields.

Of 109 recovered GSM records, some repeat RDH12 records across series. Matching titles and descriptions identified 88 of 89 columns. The column `4137c9p31.D130_new.bam` remains unresolved. BioSample, clone, passage or library name cannot automatically stand in for a donor. The three pooled PRPF31 differentiations cannot be recovered as separate replicates.

## Reproduction of the history and RDH12

The 20 columns shared between GSE271751 and GSE283720 have identical headers and identical values in **21,862 genes**. They were counted once, with four additional AR columns. Audit is in [rdh12_duplicates.csv](../../results/phase4/rna/rdh12_duplicates.csv).

The 144 gene effects of the panel that also exist in historical contrasts RP2/PRPF31 were reproduced with a maximum difference of 0.000004985, compatible with the historical rounding of five decimal places. [Numerical check](../../results/phase4/rna/reproduction_historical.csv).

CLRN1 remains increased in the RP2/PRPF31 bulk eligible contrasts with 1 CPM floor, and reduced in RDH12 (AD −0.650 VST; A1 −0.814; A2 −0.508; AR −0.585). STAT3 has different signals between A1 and A2. In the diagnostic analysis [leave-one-dataset-out](../../results/phase4/rna/leave_one_dataset_out.csv), removing RDH12 recovers positive agreement between RP2/PRPF31; removing any of these two does not remove the divergence. This identifies dependence on the set, without independent external validation or pooling across scales.

## PRPF31 extension by class and time

The seven H5AD files total 842,685,743 bytes. This corrects the ~943 MB estimate in the audit and protocol without changing the access decision.

The WT D85 pilot read 41,157 genes × 1,107,949 barcodes. The 6,381,059 nonzero values occupied 76.7 MB in CSR format. Scaling up used approximately 131 MB of compressed gene and matrix files without downloading barcodes, the full tar archive or FASTQ files. The cache stores pilot timing separately from deterministic results.

| Pool | Main QC Cells | Not classified | Strict QC cells |
|---|---:|---:|---:|
| WT D85 | 3,036 | 2,814 (92.7%) | 1,219 |
| MUT D85 | 8,372 | 7,076 (84.5%) | 3,857 |
| WT D285 | 4,963 | 3,031 (61.1%) | 2,830 |
| MUT D285 | 2,182 | 1,542 (70.7%) | 938 |

Primary QC required ≥200 genes and ≤10% mitochondrial UMIs. Sensitivity thresholds were ≥500 genes and ≤5%. Assigning a class requires two markers and a score margin. CLRN1 and STAT3 never enter annotation. Fewer than 20 cells per class in either pool precludes the contrast. The marker panel does not reproduce the authors’ Azimuth/UCSC integration, correct for ambient RNA or remove doublets using tools such as SoupX and DoubletFinder. High unclassified fractions and quality differences preclude estimating true culture composition.

![Composition recovered, including the unclassified fraction](../../results/phase4/rna/composition.png)

The putative rods represent 31.3% of the QC cells in WT D285 and 25.0% in MUT D285; cones represent 2.5% and 1.0%. These fractions are captured by the panel after QC, not percentages of surviving cells or evidence of degeneration. The [composition table](../../results/phase4/rna/composition.csv) preserves numerators, denominators, filters and abstention.

![Target expression in eligible groups, separated from composition](../../results/phase4/rna/expression.png)

Examples use `log2[(CPM MUT + 1)/(CPM WT + 1)]` with a 1 CPM floor.

| Cell class and time | CLRN1 | STAT3 | Sensitivity |
|---|---:|---:|---|
| Ganglion cells D85 | +1.726 | +0.615 | Direction maintained at strict QC. |
| Müller glia D85 | Insufficient | +0.427 | CLRN1 has zero WT count; ratio with pseudocounting does not exceed floor 1 CPM. |
| Rods D285 | +0.254 | −0.004 | STAT3 passes +0.009 at strict QC: close to zero and unstable signal. |
| Müller glia D285 | −0.329 | −0.254 | Direction maintained in strict QC; CLRN1 does not increase universally in this class. |
| Cones D285 | Insufficient | −1.225 | CLRN1 absent in both pools; MUT group falls below 20 cells in strict QC. |

The [target map](../../results/phase4/rna/map_targets.csv) includes combinations without a contrast and the reasons for exclusion. In [sensitivity_targets.csv](../../results/phase4/rna/sensitivity_targets.csv), 65 of 108 combinations gene × type × time × floor are insufficient, 40 maintain direction and 3 differ. The three differences are the same case STAT3/rods/D285 on the three floors, not three replications. Unclassified groups remain separate. The presence of signal in ganglion cells may involve ambient RNA; it does not establish functional location of CLRN1.

## Modules, multiplicity and range

The five panels were fixed in the protocol: metabolism, oxidative stress, glia, phototransduction and inflammation. The [coverage table](../../results/phase4/rna/coverage_modules.csv) records symbols and Ensembl effectively present. The mapping first uses the historical source and, when absent, the identifier in the PRPF31 gene file. This does not equal complete harmonisation of notes. A [module table](../../results/phase4/rna/modules.csv) contains 440 stratified abstracts; 22 do not have three eligible genes. The median contrast is descriptive and preserves VST separate from CPM.

There were no calculated p or q of DE: there are not enough independent replicates recoverable for this family. Applying BH to p of cells treated as patients would not correct pseudoreplication. The p/q fields remain empty and accompanied by motive, according to protocol. Multiple filters, types and times are not independent confirmation. The glia/phototransduction sets share annotation markers and do not constitute independent validation of these labels. No RNA or module directly represents glucose/lactate flow, STAT3 activity, CLRN1 protein, visual function or treatment.

In healthy atlases, only the abstracts published by a donor×class are used. Macroglia from GSE137537 was not equated with Müller glia from GSE148077; periphery was not added to the set. The six H5AD of GSE148077 are partitions by disjoint classes, confirmed by the CELLxGENE API. The [Target extract](../../results/phase4/rna/atlas_targets.csv) preserves donor count and detection, without claiming new reproduction of H5AD.

## Commands and operational limits

Libraries: Python, NumPy, SciPy and Matplotlib; effective versions in [execution.csv](../../results/phase4/rna/execution.csv). No API paid, restricted data, cell inference or FASTQ reprocessing was used. `RNA_CACHE` sets the RNA cache and `RP_CACHE_ROOT` the root of historical caches; patterns are sister folders of the repository. The hashes of the manifests are checked even for existing files. Hash failure causes another attempt to obtain the expected source or interruption, never silent acceptance.

```sh
python3 scripts/phase4/rna.py --pilot
python3 scripts/phase4/rna.py --run
python3 scripts/phase4/rna_manifest.py
python3 scripts/phase4/rna_report.py
python3 -m unittest discover -s tests/phase4 -p 'test_rna*.py' -v
```

The tests verify the CPM denominator, invalid values, abstention, exclusion of annotation targets, minimum coverage, omission of entire series, RDH12 identity, sum of composition, units, filters and separation of scales. Copying uses the same cache with hashes and compares products; `python3 scripts/phase4/rna_report.py --compare-root COPY_PATH` records the comparison in [reproducibility.csv](../../results/phase4/rna/reproducibility.csv), now including the fixed list of hashes; duration logs stay out of the results. The RPGR study is still only audited by metadata in this execution. Minor recorded data, preserving pool/lineage and raw counts, would be the next useful entry; new inferences between patients would require new independent lines.
