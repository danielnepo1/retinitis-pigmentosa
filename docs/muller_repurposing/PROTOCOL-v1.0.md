# Pre-Registered Analysis Protocol · Müller Glia and Computational Drug Repurposing

- **Protocol ID:** `PREREG-MULLER-REPOSICIONAMENTO-v1.0`
- **Version:** `v1.0 (FROZEN FOR PRE-EXECUTION TIMESTAMP)`
- **Date:** 2026-12-30 (BRT, UTC-3)
- **Evidence class:** `F2 exploratory / hypothesis-generating`
- **Clinical observations:** `clinical_n = 0`
- **Use:** `RESEARCH USE ONLY`
- **Status:** Frozen, self-contained protocol. Zero Müller differential-expression analyses were run to prepare or freeze this version. It supersedes all earlier drafts of this protocol.
- **Gate impact:** G4 and G6 remain `BLOCKED`; 0 parameters are calibrated. D01 remains `REFUTED`; D02, Chen S02 and OCT-980 remain `BLOCKED`; D03 remains exploratory F2. Previous PRJNA707351 cone hypotheses H1–H3 remain `INDETERMINATE`. Nothing in this protocol promotes any result to F3, F4 or G6.

**Prior exposure.** Both cohorts, PRJNA707351 and GSE183206, have been examined previously in this project. The original PRJNA707351 study (PMID 34799683) itself investigated Müller glial responses in retinitis pigmentosa. This is therefore **not** a prospective registration on untouched data. The structural inventory used to set the cell floors was based on cell labels, cell counts, QC and library depth, without inspecting genotype-dependent Müller gene-expression outcomes.

## 1. Hypotheses

- **M-H1:** Müller glia from `Rho P23H/+` mice show a gene-expression signature, excluding photoreceptor genes, that changes in the same direction relative to wild type (WT) in both litters.
- **M-H2:** At least one approved chemical compound has a public perturbation profile opposite to that signature, beyond negative controls, and is not explained by the photoreceptor gene block.

## 2. Data and Cell Selection

### 2.1 Primary cohort

PRJNA707351: whole-retina inDrop single-cell RNA-seq, `Rho P23H/+` (Het) versus WT, postnatal week 7 (PW7), all male, 4 versus 4 animals.

- **Primary object:** the authors' final Seurat object, `seurat_mat_final.Robj` (SHA-256 `84c77cc4f0eb5ad22084c179b9c7fc4fa4a448ad55207cb991ef011516a7af6d`), which contains both author annotation columns. Technically converted copies are permitted only if raw counts and metadata remain identical to the original. This choice differs from the earlier cone protocol because the blind Müller inventory was performed on this object.
- **Archive:** SHA-256 `7526ca2f21991fb61740879f80e77d4405a26f846f426d661f9fabc95ec0d5fc`.
- The animal label is `sample_names`, which must agree with the barcode suffix. Eight unique animal labels are required. Hash mismatch, missing or conflicting animal labels, duplicate barcodes, or non-integer or negative raw counts → `BLOCKED`.

Litter assignment confirmed by Dr. Zhongjie Fu on 2026-12-30:

| Litter | Animals | WT | Het | Müller cells, `comb_cluster` | Müller cells, primary definition |
|---|---|---:|---:|---:|---:|
| Litter 1 (N1) | `WT_1`, `WT_2`, `Het_1` | 2 | 1 | 464 | 356 |
| Litter 2 (N2) | `WT_3`, `WT_4`, `Het_3`, `Het_4`, `Het_5` | 2 | 3 | 377 | 252 |
| **Total** | 8 animals | 4 | 4 | 841 | 608 |

`Het_5` is confirmed as a valid animal from N2 and is included. The earlier `Het-2` sample was a reserve that was not included in the library because inDrop accommodated eight samples per run. The formal correspondence between object and SRA labels remains a documentary limitation; it does not change the animal labels used here.

### 2.2 Locked Müller glial definitions

1. **Primary:** `comb_cluster = "Muller_glia"` **and** `MCA_annotation(1) = "Muller glia(Retina)"`, plus QC.
2. **QC:** mitochondrial fraction recomputed from raw counts as the sum of UMIs for genes starting with `mt-`, divided by all UMIs in that cell; retain cells with fraction ≤ 0.10 and `nFeature_RNA` ≥ 200, where `nFeature_RNA` is the number of genes with at least one raw UMI. Missing labels are excluded.
3. **Floor:** every one of the 8 animals must have **≥ 20 retained cells**. If any animal fails → `INDETERMINADO`. No animal is dropped and the floor is not lowered.
4. **Sensitivity analyses, both mandatory:**
   - primary definition, requiring **≥ 30 retained cells** in every animal;
   - broader definition: `comb_cluster = "Muller_glia"` plus the same QC, requiring ≥ 20 retained cells per animal.
5. `MCA_annotation(2)` and all smoothed annotation columns are not used.

Blind structural inventory: 841 cells under `comb_cluster`; 640 (76.1%) under the intersection of the two annotations; 777 under `comb_cluster` plus QC; 608 under the intersection plus QC. Under every definition, all 8 animals had at least 20 cells. The smallest primary count was 32 cells, so the 30-cell sensitivity is structurally available. Cells are not removed because they contain individual photoreceptor transcripts; contamination is handled at the gene level (Section 4).

### 2.3 Secondary cohort: GSE183206

GSE183206: `Pde6b rd10` versus WT, postnatal day 21 (P21), 10x, 2 versus 2 animals (one male and one female per arm), litter unknown. The deposited H5 is aggregated and depth-normalized. There are no author cell labels and no Müller pseudobulk for this cohort in the repository. The existing repository aggregate contains 98 WT and 297 `rd10` cells identified with `Glul`, `Rlbp1` and `Slc1a3`; of these, 43/98 WT and 140/297 `rd10` overlap with rods.

GSE183206 is **exclusively an optional secondary descriptive arm**. It is never confirmatory and is never required for `PASS`. Its absence or disagreement cannot change the primary verdict.

If the external H5 is accessible, record its SHA-256 and define cells as follows, using only the four P21 libraries (GSM5553304–GSM5553307):
- retain barcodes with at least 200 detected genes and mitochondrial fraction ≤ 0.10;
- assign Müller glia when all three genes `Glul`, `Rlbp1` and `Slc1a3` are detected;
- report separately the full selected set and the subset in which none of `Nrl`, `Nr2e3`, `Gngt1` and `Rho` is detected;
- aggregate the deposited values per animal (both retinas are already pooled per animal);
- for each gene of the frozen PRJNA707351 signature, report the descriptive `rd10 − WT` difference in mean per-animal log2(CPM + 1), and the fraction of genes with the same direction;
- if any animal has fewer than 20 cells in a set, report that set as unavailable.

If the H5 is inaccessible, report "GSE183206 not evaluated" and continue. Only 2 versus 2 animals exist: C(4,2) = 6, minimum two-sided permutation p = 2/6 = 0.333. No inferential claim is made.

**P23H ≠ rd10; PW7 ≠ P21; inDrop ≠ 10x.** Directional agreement is only an F2 hypothesis of a shared glial response. Disagreement does not refute either model.

## 3. Statistical Unit, Normalization and Litter-Stratified Contrast

- **Unit = animal.** Sum raw Müller-cell counts per animal before normalization. Cell-level or library-level statistical inference is prohibited. Library identity is not retained in the objects.
- **Primary normalization:** `CPM_gi = 10^6 × X_gi / L_i`, where `L_i` is the sum of raw UMIs over all genes in animal `i`; `Y_gi = log2(CPM_gi + 1)`.
- Müller pseudobulk depth varies approximately **9.5-fold** across animals (about 41.9 thousand to 398 thousand UMIs). Equal-weight animal normalization is therefore mandatory.
- **Normalization sensitivity:** recompute the signature with both:
  1. **TMM:** `edgeR::calcNormFactors(method = "TMM")` on all genes, after excluding rows with zero counts in every animal from the factor estimation; `Y = log2(10^6 × X_gi / (L_i × TMM_i) + 1)`.
  2. **DESeq2 size factors:** median-of-ratios factors estimated with `DESeq2::estimateSizeFactors(type = "ratio")` on genes with positive counts in all 8 animals; use `log2(10^6 × X_gi / s_i × median(s)/median(L) + 1)`.
  If one sensitivity normalization fails numerically, record the failure; failure of a sensitivity normalization alone does not block the primary analysis unless both fail, in which case the result is `INDETERMINADO`.
- **Litter-stratified contrast**, with equal animal weights within each litter and genotype:

  `Δ_N1 = mean(Het_N1) − mean(WT_N1)`

  `Δ_N2 = mean(Het_N2) − mean(WT_N2)`

  `Δ_strat = (3/8)·Δ_N1 + (5/8)·Δ_N2`

- **Weighting sensitivity:** `Δ_equal = 0.5·(Δ_N1 + Δ_N2)`.
- N1 contains only one Het animal, so within-group variability cannot be estimated for that cell. With only two litters and males only, results do not generalize across litters or sexes.
- **Exact permutation:** enumerate all C(3,1) × C(5,3) = **30** genotype assignments that preserve the number of Het and WT animals within each litter, including the observed assignment.
  - One-sided upper tail: fraction of assignments with statistic ≥ observed. Lower tail: fraction ≤ observed.
  - Two-sided p = `min(1, 2 × min(p_upper, p_lower))`.
  - **Minimum two-sided p = 2/30 = 0.0667.** Under the locked exact stratified test, **p < 0.05 is mathematically impossible**. All p-values from this cohort are descriptive. It is prohibited to drop litter stratification, change the p-value convention, use parametric animal-model p-values, or treat cells as independent replicates to obtain significance.

### 3.1 Depth-correlation check

For each animal, compute the signature score as the mean of `Y_gi` over the selected up genes minus the mean over the selected down genes. If only one direction exists, use that direction with its sign.

- Report the Spearman correlation across the 8 animals between this score and `log2(L_i)`.
- Also compute residuals of both variables by subtracting the mean of each litter × genotype group, and compute the Spearman correlation between residuals.
- **Depth veto:** if the absolute residual Spearman correlation is **≥ 0.70** → `INDETERMINADO` (depth-dependent signal). If either residual vector is constant, report the residual correlation as undefined; this alone does not trigger the veto.
- The fixed thresholds in this protocol are operational analysis conventions, not biologically calibrated parameters.

## 4. Locked Photoreceptor Exclusion and Ambient-RNA Veto

Whole retina contains abundant ambient photoreceptor RNA. **Before constructing any clean signature and before querying any drug resource**, remove the following closed list of **50 genes**. Official mouse symbols were checked against the MGI marker list on 2026-12-30.

| Category | MGI mouse symbols | Count |
|---|---|---:|
| Rod-associated phototransduction and recovery | `Rho`, `Gnat1`, `Gngt1`, `Pde6a`, `Pde6b`, `Pde6g`, `Cnga1`, `Cngb1`, `Sag`, `Grk1`, `Rgs9bp`, `Slc24a1`, `Gucy2e`, `Gucy2f`, `Guca1a`, `Guca1b` | 16 |
| Cone phototransduction | `Opn1sw`, `Opn1mw`, `Gnat2`, `Gngt2`, `Pde6c`, `Pde6h`, `Cnga3`, `Cngb3`, `Arr3` | 9 |
| Outer segment, disc and photoreceptor-associated proteins | `Prph2`, `Rom1`, `Abca4`, `Rpgr`, `Rp1`, `Rp1l1`, `Rpgrip1`, `Rs1`, `Impg1`, `Impg2`, `Fscn2`, `Rcvrn`, `Aipl1`, `Tulp1`, `Pdc`, `Ush2a`, `Reep6`, `Cdhr1` | 18 |
| Transcription factors associated with photoreceptors | `Nrl`, `Nr2e3`, `Crx`, `Rxrg`, `Samd7`, `Rorb`, `Esrrb` | 7 |

- If the archived data contain the historical symbol `Pcdh21`, treat it as `Cdhr1` only for exclusion purposes.
- Exclude every listed gene and every human ortholog recorded for it in the frozen MGI/HGNC table, including ambiguous orthologs, from the clean signature, from drug-response gene sets, and from the background universe of every clean drug query. The photoreceptor block is retained only for the diagnostic calculations and control C3.
- A listed gene absent from an input dataset is recorded as absent. **No gene may be added to or removed from this list after execution starts.**
- Some listed genes are also expressed in other retinal cell types. Removal is a conservative exclusion rule and does not imply that every transcript of these genes in Müller cells is ambient.

### 4.1 Quantitative ambient-RNA veto

1. For each animal, calculate the photoreceptor fraction `F_i`: UMIs of the 50 excluded genes divided by all UMIs in that animal's Müller pseudobulk. Separately report the 16-gene rod-associated fraction and the 9-gene cone fraction. Report litter-stratified Het − WT differences.
2. Construct a **diagnostic unrestricted signature** with exactly the same rules as Section 5, except that photoreceptor genes remain eligible and are scored together with other genes.
3. Apply the ambient veto, giving **`INDETERMINADO`**, if any of the following holds:
   - **A1 — Dominant photoreceptor content:** photoreceptor genes constitute **≥ 50%** of the diagnostic unrestricted signature.
   - **A2 — Differential ambient load with unstable clean signal:** the absolute litter-stratified difference in `F_i` is **≥ 0.05** (5 percentage points), and fewer than 50% of the clean primary signature genes retain the same nonzero sign of `Δ_strat` when CPM is recalculated with all photoreceptor-block UMIs removed from the denominator.
   - **A3 — Reversal depends on photoreceptor genes:** the diagnostic unrestricted signature produces at least one compound that passes the drug-scoring and C2 criteria, but the clean signature produces none; or at least one clean compound passes before C3 and none remains after C3.
   - **A4 — Clean signature exists only with photoreceptor genes:** the diagnostic unrestricted signature meets the minimum size in Section 5, but the clean signature does not.

The diagnostic unrestricted analysis is used only for this veto and cannot produce a candidate. Removing a finite gene list does not eliminate residual ambient RNA or doublets. Without empty droplets, the G4-analog ambient-RNA audit remains `BLOCKED` and must be reported as such.

## 5. Clean Signature and Orthology

Execute in this order:

1. Remove the photoreceptor block from the eligible gene set. CPM itself is still computed with the full-library denominator defined in Section 3.
2. **Expression filter:** retain a gene only if its CPM is **≥ 1 in at least 4 of the 8 animals (50%)** and its mean CPM across all 8 animals is ≥ 1.
3. **Orthology before ranking:** use the MGI report `HOM_MouseHumanSequence.rpt`. Retain only homology classes containing exactly **one mouse gene** and **one human gene**, where the human record has an HGNC identifier and matches the official symbol in the HGNC complete set. Match exact symbols. Discard unmapped, one-to-many, many-to-one and many-to-many mappings, and record their counts. Download and hash both mapping tables before computing outcomes.
4. Retain only genes whose human ortholog is present in the selected drug resource.
5. Require strict directional concordance: `sign(Δ_N1) == sign(Δ_N2)`, with both nonzero, **and** `|Δ_strat| ≥ 0.50`.
6. Order each direction by descending `|Δ_strat|`. Resolve exact ties by ascending mouse symbol in byte order.
7. Select the **top 50 up-regulated genes and top 50 down-regulated genes**. If a direction has 15–50 eligible genes, use all of them. If a direction has fewer than 15, omit that direction from the drug query and record the omission.
8. If **both directions have fewer than 15 genes** → **`REFUTADO`**, absence of a consistent Müller signature, unless an ambient veto or earlier stop condition applies.
9. Save the mapped signature and its SHA-256 before drug scoring.

**Sensitivity threshold:** repeat selection with `|Δ_strat| ≥ 0.25`. Report this as a sensitivity analysis only; it cannot rescue a primary `REFUTADO` or create a `PASS`.

**Mandatory sensitivity concordance:** for the 30-cell check, the broader cell definition, TMM, DESeq2 (when numerically available) and equal litter weighting, recompute effects for the frozen primary signature genes. At least **50%** of those genes must retain the same nonzero direction of the stratified effect in each sensitivity. Otherwise a primary `PASS` becomes `INDETERMINADO`.

## 6. Public Drug-Repurposing Resources

### 6.1 Primary resource and fallback

1. **Primary: SigCom LINCS, LINCS L1000 Chemical Perturbations Consensus Signatures**, library ID `42cd56da-0ad8-5dad-b27c-fe1d135401b2`, dataset `l1000_mean_cp`, metadata date 2022-03-30.
   - Retrieve library metadata from `https://maayanlab.cloud/sigcom-lincs/metadata-api/libraries/find` and the complete chemical-perturbation matrix from the `file_url` given in that record (expected: `https://lincs-dcic.s3.amazonaws.com/LINCS-sigs-2021/means/cp_mean_rank_mat.tsv.gz`).
   - The matrix contains one row per chemical-perturbation consensus signature and one rank column per human gene. If multiple rows map to the same normalized compound name, aggregate their scores by the median. Rank 1 is the most down-regulated gene; the highest rank is the most up-regulated gene.
   - Save the library metadata, version information, UTC retrieval timestamp, request and response payloads where applicable, complete downloaded data, row and column counts, and SHA-256 digests. All subsequent scoring and controls run locally on this saved snapshot.
2. **Fallback, used only if the primary resource is unavailable:** **Enrichr** libraries `LINCS_L1000_Chem_Pert_up`, `LINCS_L1000_Chem_Pert_down` and `DrugMatrix`, downloaded in full from `https://maayanlab.cloud/Enrichr/geneSetLibrary?mode=text&libraryName=<library>`. Save all three complete libraries and their metadata, timestamps and SHA-256 digests. Score locally.
   - The two Enrichr LINCS libraries determine the fallback screening result. `DrugMatrix` is analyzed separately with the same directional rules and reported as an additional descriptive library; it cannot by itself produce a `PASS`.
3. If neither resource is available → **`BLOCKED`**. No other database, manual substitution or improvised analysis is permitted.

**Availability procedure:** before computing any Müller expression outcome, attempt to retrieve the primary resource up to 3 times, with a 120-second connection timeout and, for the complete file, a maximum transfer time of 60 minutes per attempt. Wait 30 seconds between attempts. Switch to fallback only after network failure, an HTTP error, or an incomplete or unparseable snapshot. Give the fallback the same 3 attempts. A successful primary snapshot cannot be replaced because its results are unfavorable. If a library's identifiers, structure or rank direction differ from this specification, treat that library as unavailable unless the discrepancy is resolved solely by retrieving the same specified resource again within the allowed attempts. After a complete snapshot has been saved, replay that snapshot.

Do not submit private expression matrices or animal-level data to external services.

### 6.2 Drug signatures and scoring

**Primary score, SigCom.** For compound `c`, convert each gene rank `r` to a signed value:

`z_cg = 2 × (r_cg − 1) / (M_c − 1) − 1`

where `M_c` is the number of ranked genes for that compound. Higher `z` means up-regulation by the compound.

For disease up set `U` and disease down set `D`, the reversal score is:

`R_c = average of −mean(z_cg over U) and +mean(z_cg over D)`

Give the two directions equal weight. If only one direction is present, use that direction alone.

**Fallback primary score, Enrichr.** Pair LINCS up and down terms by identical term identifiers. Pair DrugMatrix terms by removing the terminal `-up` or `-dn`; skip unpaired terms and record them. If a gene occurs in both directions of a pair, remove it from both.
- For each direction, score = fraction of disease genes reversed by the compound minus fraction changed in the same direction.
- Average the available directions equally.
- Aggregate Enrichr terms to compounds by the **median** of term-level scores. Extract compound names as follows:
  - **LINCS:** match the entire term with the regular expression `^([^- ]+) ([^ ]+) ([^ -]+)-(.+)-([^-]+)$`. The fourth captured group is the compound name.
  - **DrugMatrix:** remove the terminal `-up` or `-dn`, then remove the suffix beginning at the last occurrence of `-Rat-`. In the remaining text, find the last occurrence of ` in `. Search the text before that occurrence, or the entire remaining text if it is absent, for the **last hyphen immediately followed by a digit**. The text before this hyphen is the compound name.
  - If a term cannot be parsed, retain the full term as a separate label and mark its identity unresolved.
- Normalize compound names by Unicode NFKC, lowercase conversion and whitespace trimming; collapse repeated whitespace to one space. Match exact active-ingredient names from FDA, EMA or ANVISA records. Accept a salt or synonym only through a saved, sourced crosswalk. Unresolved names remain unresolved.

### 6.3 Mandatory simple reference

Apply the simple reference to the **same signatures, compounds and background**.

- **SigCom binary sets:** for each compound, define drug-up as its 250 highest-ranked genes and drug-down as its 250 lowest-ranked genes before removing photoreceptor genes; then remove photoreceptor genes. If ranks tie at a boundary, break ties by ascending gene symbol.
- **Enrichr binary sets:** use the paired up and down sets after removing photoreceptor genes.
- **Background `B`:** human genes that are present in both the mapped, expression-filtered, clean mouse gene universe and the selected drug resource. Intersect all test sets with `B`.
- **Fisher exact test:** for disease up genes, test enrichment against drug-down genes; for disease down genes, test enrichment against drug-up genes. Use the one-sided Fisher exact test for positive association (equivalent to the upper-tail hypergeometric test), with the 2 × 2 table constructed over `B`.
- Combine the available directional p-values with Fisher's method: `X = −2 Σ ln(p_j)`, compared with chi-square distribution with `2 × j` degrees of freedom. Apply Benjamini–Hochberg correction across all compounds.
- Report Jaccard index and overlap count for each direction. Aggregate fallback terms to compounds by the median Fisher-combined p-value.
- **Normalized simple score:** `S_c = −log10(max(p_c, 10^−300)) / max_over_compounds(−log10(max(p, 10^−300)))`. If the denominator is zero, all simple scores are zero.
- A simple-reference statistical candidate requires **BH q ≤ 0.10**. This is an enrichment screen within the drug database, not a biological p-value for the mouse cohort.

Both methods and both complete rankings must be reported.

## 7. Negative Controls

Numerical tolerance: compare scores after rounding to 12 decimal places. Define the 95th percentile as the value in position `ceil(0.95 × n)` of the ascending list (nearest-rank). Use R `set.seed(20261230, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")`; no other random stream is used. Sort genes, animals and compounds in byte order before random draws.

### C1 — Exact litter-stratified genotype permutation

- Enumerate all 30 assignments.
- For each of the 29 alternative assignments, recompute `Δ_N1`, `Δ_N2` and `Δ_strat`, rebuild the clean signature with Section 5, and score every compound with both methods.
- If an alternative assignment yields no qualifying signature, set its maximum drug score to 0 and record that no signature was obtained.
- Normalize simple-reference scores for null runs using the same −log10 transformation. For consistency, define the C1 simple statistic as `−log10(p)` and compare C1 observed and null values on that raw scale.
- A compound passes C1 for a method only if its observed reversal score is **greater than the 95th percentile of the maximum scores across all compounds** in the 29 alternative assignments.

### C2 — Matched random signatures

- Generate **100** random signatures with fixed seed **`20261230`**.
- Partition the eligible clean, mapped, expressed gene universe into expression deciles using the mean of `Y_gi` across the 8 animals, ignoring genotype. Define deciles by rank, breaking ties by gene symbol.
- Each random signature has the same number of up and down genes as the observed signature. For each observed gene, sample without replacement within the random signature another gene from the same decile. Do not sample any gene belonging to the observed signature.
- If a decile has insufficient genes, add adjacent deciles in the order lower adjacent decile first, then higher adjacent decile, expanding distance by one until enough genes exist.
- A compound passes C2 for a method only if its observed score is greater than the 95th percentile of the **maximum scores across all compounds** in the 100 random signatures.

### C3 — Pure excluded-photoreceptor signature

- Build C3 only from the 50 genes in Section 4. Select genes passing the same expression filter and showing concordant nonzero signs in N1 and N2, without applying the 0.50 magnitude threshold. Map one-to-one orthologs as in Section 5 and retain those present in the drug resource. Take up to 50 genes per direction, ordered by descending absolute `Δ_strat`.
- Score C3 with both methods, allowing photoreceptor genes into the C3 background only for this control. For this control only, restore the mapped photoreceptor genes to the drug-response sets and add to the background all mapped, expression-filtered photoreceptor genes present in the drug resource.
- **Discard every compound whose C3 score is greater than or equal to its clean-signature score**, separately requiring the clean score to exceed the C3 score for the method under consideration. Compare primary scores with primary scores, and simple-reference scores with simple-reference scores. For the simple reference, compare `−log10(p)` values.
- If C3 contains fewer than 3 mapped genes → C3 is not evaluable → `INDETERMINADO`.

### C4 — Inverted signature

- Swap the up and down sets of the clean signature and rescore all compounds.
- The primary score must change sign within a tolerance of `10^−10`. A violation is an implementation failure → `BLOCKED`.
- For each method, a compound passes C4 only if its reversal score is **> 0** and strictly greater than the corresponding score for the inverted signature. For the simple reference, compare `−log10(p)` with the inverted `−log10(p)`.

### Control outcome

A compound is a **supported candidate** for a method if it passes C1, C2, C3 and C4 for that method and, for the simple reference, has BH q ≤ 0.10. Apply this to all compounds before regulatory filtering. Record every rejected compound and the reason.

## 8. Method Comparison and Ties

1. Normalize the primary score as `P_c = max(0, R_c)`, bounded by 1. Use `S_c` for the simple reference.
2. **Ties:** for each method, take the highest normalized score among its viable supported candidates after Section 9 filtering. Every viable supported candidate whose normalized score is **within 0.05 (5 percentage points of the normalized [0, 1] scale)** of that highest score is tied with it. Compare each candidate directly with the top candidate, without chaining. **List all tied candidates; do not choose a single winner.** If such a tie exists, report `INDETERMINADO` for selection of a single compound, and retain the complete tied set for future experimental work.
3. **Method superiority:** run eight leave-one-animal-out analyses.
   - Remove one animal at a time. If both genotypes remain in its litter, recompute that litter's contrast and weight the two litters by the number of remaining animals.
   - If removing the animal removes an entire litter–genotype group (the single Het animal in N1), use only the remaining litter for that run.
   - Rebuild the clean signature and both drug rankings using the frozen gene-expression filter and mapping.
   - Compare the top 10 compounds of each run with the top 10 of the full analysis, including all compounds exactly tied at the tenth position. Include all compounds in these rankings, before viability filtering.
   - If a run yields no signature, set its Jaccard index to 0.
   - Stability = mean Jaccard index over the eight runs.
   - The primary method is superior only if its stability is **strictly greater** than that of the simple reference. If both stabilities are zero, it is not superior.
4. If the **primary method does not outperform the simple reference**, or if **only the simple reference finds a supported candidate**, the outcome is **`INDETERMINADO` (methodological ambiguity)**, never `PASS`. This preserves the ambiguity and gives no credit to complexity.

## 9. Viability Filters After Scoring

Apply filters after scoring. Preserve the original rankings and record every exclusion with a verifiable source, URL and access date.

1. **Regulatory status:** retain only active ingredients approved by **FDA, EMA or ANVISA**, verified against an official agency record. Compounds without verified approval are not prioritized.
2. **Ocular access:** require documented evidence in peer-reviewed literature or an official drug label of retinal penetration, blood–retinal barrier penetration, blood–brain barrier penetration, or ocular administration reaching the posterior segment. Record the type of evidence separately; CNS evidence alone is not evidence of retinal penetration but satisfies this screening filter as `CNS_evidence_only`. Compounds without evidence are marked **`penetration_unknown`**. Penetration is never assumed. Such compounds are retained in the record but are not viable candidates for `PASS`.
3. **Retinotoxicity:** exclude compounds with documented human retinotoxicity. At minimum, check **chloroquine/hydroxychloroquine, thioridazine, vigabatrin, ethambutol, pentosan polysulfate, tamoxifen and deferoxamine**. Exclude these compounds regardless of score, and record the official label or literature source at execution. For every other supported candidate, check its official regulatory label for retinal or ocular toxicity. Documented retinotoxicity → exclusion. If the safety check cannot be completed → mark `safety_unverified` and do not prioritize.

## 10. Closed Decision Rules

Apply the following rules in order; the first applicable rule determines the global verdict.

| Order | Verdict | Rule |
|---|---|---|
| 1 | `BLOCKED` | Protocol timestamp not established; input integrity failure; ambiguous or unavailable animal mapping; orthology table unavailable or unauditable; no complete drug-resource snapshot from either permitted resource; C4 implementation failure. |
| 2 | `INDETERMINADO` | Any animal below the primary cell floor; ambient veto A1–A4; depth veto; C3 not evaluable; both normalization sensitivity methods fail. |
| 3 | `REFUTADO` | Clean signature has fewer than 15 genes in both directions; **or** a clean signature exists but neither method yields any supported candidate after C1–C4, without an ambient veto; **or** supported candidates exist but all are explicitly excluded by regulatory status or documented retinotoxicity. |
| 4 | `INDETERMINADO` | Only the simple reference finds supported candidates; the primary method finds supported candidates but does not outperform the simple reference; supported candidates remain unprioritized because of unknown penetration or unverified safety with no viable candidate remaining; a mandatory sensitivity fails concordance; or the top viable candidates are tied under Section 8. |
| 5 | `PASS` | All integrity, cell-floor, ambient and depth checks pass; a clean Müller signature is concordant in N1 and N2 and robust to mandatory sensitivities; the primary method outperforms the simple reference; and exactly one primary-method candidate passes C1–C4 and all viability filters and is uniquely ranked under the tie rule. |

A `PASS` means only that an **F2 hypothesis is prioritized for independent experimental testing**. It is not biological validation or clinical efficacy. The uniquely ranked primary candidate must also be a supported candidate of the simple reference. If it is not, classify the result as `INDETERMINADO` (methodological divergence). Apply this check before assigning a `PASS` at order 5.

## 11. Execution, Reproducibility and Amendments

- Execution starts only after this exact file has been committed to a Draft PR and the commit timestamp and SHA-256 have been recorded. The executor records the protocol SHA-256, input hashes, mapping and drug-resource snapshots, package versions, seed, signature hashes and both rankings.
- Run one primary analysis. Sort all outputs deterministically.
- Any later change requires a new version or a dated amendment. If made after outcome inspection, label it post hoc. Previous versions and results remain preserved.
- The Engineer executes the analysis; the independent Scientific Reviewer audits compliance under G8.

## 12. Attribution, Terms of Use and Privacy

- PRJNA707351 data are used **strictly for non-commercial purposes**.
- Only **aggregated results and figures** may be published. Every such publication must cite **PMID 34799683** and acknowledge **Dr. Zhongjie Fu** and **Dr. Chenxi Qiu**.
- The original PRJNA707351 files, processed copies of the Seurat objects, expression matrices, cell-level data and barcodes **remain private and must never be placed in the public repository** or redistributed.
- Before public release of results, the project owner must approve the release, taking into account the prior offer to share the analysis plan and results with the original authors.

## 13. Prohibitions and Preservation of Negative Results

- Müller RNA abundance ≠ Müller glial function ≠ metabolic flux.
- Transcriptomic reversal ≠ neuroprotection ≠ preservation or restoration of vision.
- No extrapolation from rods to cones, from P23H to rd10, or from mouse or cultured cell lines to human patients is permitted as a conclusion.
- No human dose, prescription or therapeutic recommendation.
- Passing software tests ≠ biological validation.
- Preserve and report all negative, refuted, indeterminate and blocked results, all rejected compounds with reasons, and all negative controls. No selective removal of unfavorable results.
- Previous blocked dependencies and negative findings remain unchanged.

---

## Resumo executivo em pt-BR

Este pré-registro v1.0 está congelado para receber carimbo de data antes da execução. A análise é **F2 exploratória / geradora de hipótese**, com `clinical_n = 0`, **somente para pesquisa**. As coortes já foram usadas anteriormente, e o estudo original do `PRJNA707351` já investigava a glia de Müller.

- A análise primária usa as células anotadas como Müller por `comb_cluster` e `MCA_annotation(1)`, após controle de qualidade, com pelo menos 20 células por animal no `PRJNA707351`. A unidade estatística é o animal.
- O contraste é estratificado pelas duas ninhadas e usa 30 permutações exatas. O menor p bilateral é 0,0667; portanto, p < 0,05 é impossível nesse teste.
- O `GSE183206` é apenas um braço descritivo secundário e opcional. P23H, rd10, idades e tecnologias são diferentes.
- Cinquenta genes associados a fotorreceptores são excluídos antes da assinatura e da consulta de fármacos. A assinatura exige concordância entre as ninhadas e `|Δ_strat| ≥ 0,50`, com até 50 genes aumentados e 50 diminuídos.
- O reposicionamento usa SigCom LINCS, com Enrichr como alternativa fixa. Há comparação obrigatória com uma referência simples, quatro controles negativos e filtros de aprovação regulatória, acesso ocular e retinotoxicidade. Empates ou divergências entre métodos resultam em `INDETERMINADO`.
- Os dados privados permanecem privados. Só podem ser publicados agregados e figuras, em uso não comercial, citando o PMID 34799683 e agradecendo à Dra. Zhongjie Fu e ao Dr. Chenxi Qiu. Todos os resultados negativos serão preservados.
