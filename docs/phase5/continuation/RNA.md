# Extension 5E and 5F · where the glial signal changes direction

**The prediction of a decline in CLRN1 in putative glia failed in two new studies.** In the three USH2A subclones and in USH1C, the contrast was positive. The direction persisted with stricter filters and with the removal of an organoid at a time. Shared controls, a single differentiation in USH2A and the classification uncertainty limit the conclusion to the observed cultures.

**Adversarial review.** By combining the alternative selection SOX9/VIM with the omission of an organoid at a time, the contrast of G8 ranges from −0.326 to +0.347 log2. The other three remain positive. This post hoc analysis distinguishes the main sign from its stability and limits the conclusion on G8. [Opinion and counter-analysis](ASSESSMENT.md)

In both human ASCL1 systems, there were more profiles with neuronal markers. The magnitude varied strongly with the reading depth. Simultaneous detection of support markers was rare even in controls. **The glial support conservation test was inconclusive.**

[Protocol and addendum](PROTOCOLS/RNA.md) · [Sources and rights](../../../manifests/phase5_ext/rna_sources.csv) · [Units](../../../manifests/phase5_ext/rna_units.csv) · [Tables](../../../results/phase5_ext/rna/) · [Previous studies](../GLIA_RNA.md)

![CLRN1 in 21 organoids and depth test in human cultures](../../../results/phase5_ext/rna/glia.png)

## 5F · a forecast derived from RPGR and PRPF31

At the latest available time points, the contrast of CLRN1 in Müller glia by the same eight-class panel was −1.639 in RPGR D200 and −0.329 in PRPF31 D285. RPGR had already shown a reversal between D150 and D200. We tested whether the late decrease was repeated in two other etiologies. The comparison is of **direction** between studies. Culture duration, protocol, differentiation sequence and platform do not ensure comparable maturity. We kept the [deduplication of 20 columns RDH12](../../../results/phase4/rna/rdh12_duplicates.csv). Mixed tissue RNA in VST did not enter class ratios.

The analysis was specified in `aa2e810` after reading the articles and before the values of the matrices. For each organoid, we summed the counts of each gene in the cells assigned to a class and divided by total RNA UMIs in this class in millions. Each organoid with ≥20 cells of the class had the same weight in calculating the median of its group. The contrast is log2[(median in altered group + 1)/(median control + 1)], with ≥2 organoids and median ≥1 CPM on each side. The extremes below measure the influence of the omission of an organoid, and are not confidence limits. The SOX9/VIM diagnostic was recorded in `08ce139` after initial results of `94efa8c`.

| Study and group | Main organoids, altered / control | CLRN1 median, CPM | CLRN1 log2 | Leave-one-out range | CLRN1 strict | CLRN1 SOX9/VIM | STAT3 log2 main |
|---|---:|---:|---:|---:|---:|---:|---:|
| USH2A B7 | 3 / 4 | 24.49 / 4.38 | +2.245 | +1.991 to +2.554 | +2.273 | +1.862 | +0.198 |
| USH2A E11 | 4 / 4 | 11.95 / 4.38 | +1.268 | +1.014 to +1.577 | +1.076 | +0.966 | +0.159 |
| USH2A G8 | 3 / 4 | 7.22 / 4.38 | +0.613 | +0.301 to +1.006 | +0.759 | +0.106 | +0.130 |
| USH1C-1 | 3 / 4 | 80.65 / 56.62 | +0.503 | +0.305 to +0.718 | +0.467 | +0.460 | +1.167 |

[Contrasts](../../../results/phase5_ext/rna/contrasts.csv) · [Counts and denominators](../../../results/phase5_ext/rna/pseudobulk.csv) · [Alternative selection](../../../results/phase5_ext/rna/sox9_vim_contrasts.csv)

**USH2A.** [Valenzano et al.](https://pubmed.ncbi.nlm.nih.gov/41751772/), [GSE290344](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290344), D225. The 14 organoids belong to **one parental background, one differentiation and one sequencing run**. The three 13KO subclones share the four controls. Table S1 identifies the parental line LUMC0004iCTRL10 and subclones E11, G8 and B7. We attributed the four remaining codes 4.10 to the control by matching this nomenclature and the study design. Immunohistochemistry in more batches does not multiply the batches of RNA. The authors also report a candidate region for an off-target change without complete confirmation.

GEO provides RNA counts and 14 source tags per barcode. The GSM records capture complementary reads from the same run. The RNA filter retained 57,329 profiles from 3,595,323 input barcodes. Our tag-dominance rule assigned 14,103 profiles under the primary filter and 10,318 under the strict filter. **The primary tagging rule excluded 43,226 profiles with adequate RNA quality.** This conservative local selection risks differential retention and may differ from the authors' assignments. E11 contributed 1,379 primary profiles versus 4,904 for B7. Under the strict filter, one E11 organoid fell below the glial minimum. Of the primary profiles, 2,584 received the glial label and 3,915 remained unclassified. Glial controls had four to 29 CLRN1 UMIs per organoid. Low counts make ratios less stable.

**USH1C.** [Wenck et al.](https://pubmed.ncbi.nlm.nih.gov/42426189/), [GSE337805](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE337805), week 35. The seven organoids came from two cell lines, with four controls and three USH1C-1 organoids according to Figure 2 and the GEO files. The second family line described in the paper's assays was excluded from this contrast. Links to independent differentiations were insufficient. Condition and cell line remain confounded. This technology uses probes. Our filters for absolute gene count and mitochondrial fraction retained 16,385 profiles in the primary analysis and 8,682 in the strict analysis, versus 19,173 under the published filter. Of the primary profiles, 2,309 were classified as glia and 5,335 remained unclassified. We did not reproduce the authors' clustering.

**Potential explanations.** In G8, the median fraction of UMI attributed to the glia fell from 30.6% to 16.8%. The contrast of CLRN1 was +0.613 in the class and −0.103 in the set, with omission extremes including zero in the set. In USH1C, the glial contribution increased from 15.3% to 35.0%, with global contrast +1.408. The decomposition using organoid medians is not additive. In the alternative selection of profiles with SOX9 and VIM, without using the original panel, the four glial directions persisted. The median of the Jaccard index between classifications was only 0.373 in USH2A and 0.445 in USH1C. The alternative includes possible progenitors. Glial separation remains uncertain and classification can be affected by the disease itself.

[Composition](../../../results/phase5_ext/rna/composition.csv) · [Label overlap](../../../results/phase5_ext/rna/sox9_vim.csv) · [Coverage](../../../results/phase5_ext/rna/coverage.csv)

**Mixed identities.** In USH1C, the contrast of CLRN1 in putative rods was +2.312, but the reference had median of only 1.197 CPM. In the reverse direction, the glial control group included RHO with a median of 78.33 CPM and GNAT1 with 32.96. These crossed signals require considering ambient RNA, doublets, immature states and imperfect classification before assigning expression to a specific cell. In USH2A, only one control reached 20 cones in the main filter, preventing contrasts in this class. In putative rods G8, STAT3 was negative (−0.046), while in glia it was positive (+0.130). Signals close to zero are fragile.

**Other targets.** STAT3 in G8 reverses the direction by removing an organoid, with extremes of −0.037 to +0.205. In glia, LDHB and TXNIP have positive signs in the three subclones and negative signs in USH1C. LDHA was below the floor in USH1C glia, where a symbol present in the probe matrix does not guarantee an informative measurement. LDHA in USH2A also did not agree across subclones. IFITM3 was positive in the four main contrasts, with omissions that cross zero in E11 and B7. These exploratory findings coexist with unequal maturation and stress responses. RNA does not measure STAT3 phosphorylation, mitochondrial metabolism or flux. Of the 352 contrasts of genes, classes and filters, 66 failed due to lack of units and 19 due to low expression. Repetition of filters and controls does not count as new replications.

**Mechanistic limit.** [Zhang et al.](https://pubmed.ncbi.nlm.nih.gov/42545893/) describe mitochondrial dysfunction associated with variants of CLRN1 itself in USH3A in cellular and organoid models. The full text states privacy or ethics restrictions on the availability of the matrix. We did not request or access that data. The study provides the basis for measuring glial function in parallel to RNA. We cannot attribute the effects of pathogenic CLRN1 variants to increased CLRN1 transcript levels in USH2A or USH1C. Resolving that distinction requires replicated differentiations across more than one isogenic background, cell identification independent of support markers, protein quantification and a glial functional readout in the same unit. The analysis does not use RUSH2A participants.

## 5E · distinguishing state, fate and functional readouts

Instead of repeating Lee's contrasts, we verified the coexistence of markers in two different studies. We require at least two genes detected by a panel, without selecting previously by glial expression. The neuronal panel uses DCX, STMN2, ELAVL3 and TUBB3. The support panel uses GLUL, RLBP1 and SLC1A3. We excluded ASCL1 as a marker of its own successful induction.

| Source and reading | Neuronal Positives, ASCL1 / GFP | Contrast, pp | Strict filter, pp | Neuronal and support, ASCL1 / GFP | Cycle Contrast, pp |
|---|---:|---:|---:|---:|---:|
| Organoid glia, nuclear RNA | 21/994 and 4/2,758 | +1.968 | +1.789 | 0 and 0 | +15.723 |
| Retinosphere glia, cellular RNA | 1,033/4,517 and 222/4,322 | +17.733 | +16.877 | 4 and 3 | +10.697 |

[Wohlschlegel et al.](https://pubmed.ncbi.nlm.nih.gov/38039971/) · [GSE246169](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246169) · [Profiles](../../../results/phase5_ext/rna/states.csv) · [Contrasts](../../../results/phase5_ext/rna/states_contrasts.csv)

There is one library per condition and source. The text describes approximately five days after exposure in the organoid and eight in the fetal retinosphere. The six-day image and electrophysiology are separate readouts. Dissociated cultures, maturation, method and time differ. The double signal did not increase in both systems and the support fraction in the controls was only 0.544% and 1.226%. Thus, the absence of double signal does not identify loss of functional support. Even neuronal profiles expressing cell-cycle markers may include doublets. The article documents electrical properties in other readings. Individual profiles could not be matched to electrical activity or circuit integration.

**Depth, post hoc analysis.** Median UMIs in ASCL1 cultures exceeded their respective references. In profiles with ≥2,000 UMIs, the neuronal contrast observed was +2.083 pp in the first system and +18.028 pp on the second. After subsampling without replacement to 2,000 UMIs, the expected contrasts were +0.481 and +7.458 pp. The direction persists, but the magnitude depends on the capture. The calculation uses the complementary hypergeometric probability of observing zero or only one gene of the panel per profile. It does not treat this expectation as measurement of another sample.

[Depth and denominators](../../../results/phase5_ext/rna/depth.csv) · [Sensitivity to capture](../../../results/phase5_ext/rna/depth_contrasts.csv)

**YAP in lineage-traced mouse glia.** [Laserna et al.](https://pubmed.ncbi.nlm.nih.gov/42318179/), [GSE322628](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE322628). At 56 days, 21 YAP5SA retinas and 16 controls were grouped by arm. Three exposed and two control files provided 11,737 profiles after the main filter. The mean fraction positive for support per file was 71.52% and 68.44%, respectively. The corresponding values for bipolar markers were 0.955% and 3.473%. **All 359 bipolar positives from the control came from one file.** By omitting one file at a time, bipolar contrast ranged from −5.992 to +0.955 pp. This [influence analysis](../../../results/phase5_ext/rna/yap_omissions.csv) does not support the negative direction. The sample of RNA of tdTomato+ cells includes cells that may not have divided. The EdU+ population used in other readings of the article is different. There is no direct contradiction with the observation of a small population of bipolar-like daughter cells.

Removal of a barrier, entry into the cycle, detection of markers, maintenance of support and production of a functional output are distinct questions. These sets do not directly test the PROX1 block or the intercellular protein transfer. Without data connected to initial state, lineage, fate and function, it is not possible to estimate transition probabilities or determine whether the permissive state is necessary. External evidence restricts the interpretation of RNA and does not establish regeneration in human RP.

## Reproduction

Search directed at PubMed by `("retinal organoids" OR "retinal organoid") AND ("retinitis pigmentosa" OR "rod-cone dystrophy") AND ("scRNA-seq" OR "single-cell" OR "isogenic" OR "RNA-seq")` and consultation of ASCL1 and YAP PMIDs in Phase 5. Selection by availability of compact matrices, controls, time and units. Query the primary text via PubMed and XML of the PMC, the USH2A supplement and the records and files of the GEO. The five publications consulted are open access. The terms of the articles were not automatically attributed to the matrices. Only code, aggregates and metadata are published.

At the project root, with Python 3.12 and [Phase 5 requirements](../../../scripts/phase5/requirements.txt), use the external environment `../rp5-env`. The default cache is `../scratch/rna_ext` and can be configured via `RNA_EXT_CACHE`. Option `--fetch` recovers only missing numerical entries. Omit it to repeat with cache checked. In local execution with cache, the analysis and the figure took about 17 s and the peak was 4.53 GiB. Access without acquisition cost, 879,616,156 bytes of matrices, tags and numerical support files, without FASTQ. The 11 CSVs, the figure and the unit manifest were reproduced byte for byte.

```sh
export OPENBLAS_NUM_THREADS=1
../rp5-env/bin/python scripts/phase5_ext/rna_ext.py --fetch
../rp5-env/bin/python scripts/phase5_ext/rna_figure.py
../rp5-env/bin/python -m unittest discover -s tests/phase5_ext -p 'test_rna*.py' -v
```

Offline tests check QC limits and tags, duplication and absence of symbols, denominators, omissions, conservation of the number of profiles, state partition, the depth formula by exact enumeration in a small example and the eight glial contrasts of CLRN1 from pseudobulks. Reproduction of aggregates does not validate the biological identity of each cell.
