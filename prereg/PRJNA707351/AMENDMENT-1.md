# Amendment 1 · PRJNA707351 Pre-Registration (Blind Structural Check)

- **Amendment ID:** `PREREG-PRJNA707351-P23H-E1`
- **Amends:** `PREREG-PRJNA707351-P23H-v1`, locked at commit `2c41bdbe7f0883729691d175d7d2ce1492f38d90` (branch `prereg/prjna707351-p23h`, draft PR #17)
- **Written at:** `2026-12-29 23:02 BRT (UTC-3)`
- **Timing declaration:** This amendment was written **after** the blind structural check of the private Seurat objects and **before** any reading of an outcome. It is additive. The two original protocol files are not edited. Where this amendment and the original protocol differ, this amendment governs only the clauses named below.
- **Evidence class:** unchanged. `F2` exploratory cross-model generalization (`Rho P23H/+` vs `rd10`). Not eligible for `G6`. Does not change `G4` (`BLOCKED`), `G6` (`BLOCKED`), `D01` (`REFUTED`), `D02` (`BLOCKED`), `0 CALIBRADO`, `clinical_n = 0`, or any `F3`/`F4` status.
- **No loosening:** Every original hypothesis, the `0.10` log₂ band, the `≥ 3/4` animal rule, the 20/50 cell floors, the opposing-marker veto, and every prohibition remain in force. This amendment only adds constraints or replaces a step that the structural check showed cannot be performed as written.

---

## 1. What the Amendment Author Read

The amendment author (independent Gate G8 auditor) read only the structural check report `conferencia/relatorio.md` (dated 2026-12-29 22:57 BRT), plus the already-known structural inventory used at the original lock. No `.Robj` or `.rds` was opened. No gene expression was computed.

Fields read from the structural report:

- archive and object SHA-256 values, and zip listing sizes;
- R / Seurat / SeuratObject versions, object class and version, and the technical `UpdateSeuratObject` notes;
- dimensions, assay name, `counts` class, stored-entry counts, global minimum and maximum of stored counts, integer and non-negativity flags, and the number of genes with prefix `mt-`;
- metadata column names and the number of levels, including the eight animal labels and their cell counts;
- barcode format described generically, and the statement that library identity is absent;
- cluster and `comb_cluster` label counts, and the descriptive note that `MCA_annotation(2)` and its smoothed versions swap photoreceptor labels relative to `comb_cluster` and `MCA_annotation(1)`;
- per-animal tables of cell counts and QC medians (`nUMI`, `nGene`, mitochondrial fraction), which are technical QC, not target-gene expression;
- the 8,827 → 8,638 difference (189 cells, cluster 12);
- public SRA/BioProject metadata comparison of animal labels;
- the executor's compliance statement.

The report contains **no** expression value for `Gnat1`, `Gnat2`, `Cnga1`, `Cnga3`, `Pde6a`, `Pde6c`, or any opsin, and **no** expression comparison by genotype. The per-animal QC tables are cell counts and technical medians only. The report states that `Gnat2` was not sought, printed, or calculated, and that no marker of cones or rods was queried.

---

## 2. Structural Findings Checked Against the Engineer's Account

| # | Engineer's account | What the report shows | Status |
|---|---|---|---|
| 1 | Raw integer counts exist (RNA assay, `counts` dgCMatrix). Objects are at animal level, with 8 labels `Het_1`, `Het_3`, `Het_4`, `Het_5` and `WT_1`–`WT_4`. The 2 libraries of each animal are not separated. | Confirmed. `counts` is integer, non-negative, no NA, in both objects. Eight animal labels as listed. No library column or library suffix. The report marks "libraries already aggregated" as **INFERIDO**. Additional structural detail: `Seurat.Robj` has no `sample_names` or `sample_type` column; the animal label is the barcode suffix, which matches `sample_names` 1:1 in the final object. | Confirmed, with that detail |
| 2 | Objects have `Het_5`, SRA has `Het_2`. Authors will be asked whether they are the same animal. | Confirmed. `Het_2` is absent from the objects and `Het_5` is absent from the public SRA labels. The report calls identity of `Het_5` with `Het_2` **INFERIDO** and not verifiable from these files. | Confirmed |
| 3 | `MCA_annotation(2)` and the smoothed versions swap photoreceptor labels relative to `comb_cluster` and `MCA_annotation(1)`. | Confirmed as a descriptive label observation, without expression. | Confirmed |
| 4 | 189 cells of cluster 12 were removed between `Seurat.Robj` (8,827) and `seurat_mat_final.Robj` (8,638). | Confirmed that 189 cells left and all of them came from cluster 12. **Divergence of detail:** cluster 12 goes from 190 to 1, not to 0. One cluster-12 cell remains, and its `comb_cluster` is NA. | Confirmed, with that detail |
| 5 | `percent.mito` is stored as a fraction from 0 to 1. | Confirmed. The report also states that stored `percent.mito` equals mitochondrial UMI divided by `nUMI`. | Confirmed |

No finding contradicts the decisions below. The details above are recorded and do not change them.

---

## 3. Locked Decisions

### E1-1 · Statistical unit

Pseudobulk sums raw counts by **animal label**. The step "sum the 2 libraries of each animal" is withdrawn, because the libraries are not available separately. The library effect cannot be estimated. That is a declared limitation, not a correctable step.

The original rule "ambiguous library-to-animal mapping → `BLOCKED`" now applies to the eight animal labels `Het_1`, `Het_3`, `Het_4`, `Het_5`, `WT_1`, `WT_2`, `WT_3`, `WT_4`. A label that is missing, duplicated as an animal identity, or outside these eight → **`BLOCKED`**. On `Seurat.Robj`, the animal label is the barcode suffix. A cell whose suffix does not yield exactly one of the eight labels is excluded; if that prevents an unambiguous assignment of the eight animals, the analysis is `BLOCKED`. No expression is used to assign an animal.

### E1-2 · `Het_5` versus `Het_2`

- The primary analysis uses the four Het animals as labeled, with `Het_5` marked **"unverified label"**.
- A sensitivity analysis without `Het_5` (3 Het vs 4 WT) is mandatory, using the exact permutation of `C(7, 3) = 35` label assignments. The minimum achievable two-sided exact permutation p-value is `2/35 ≈ 0.057`. One-sided minimum is `1/35 ≈ 0.029`. These p-values are descriptive only.
- `CONSISTENT` or `INCONSISTENT` requires the **same direction** in the sensitivity without `Het_5`. If that sensitivity diverges in direction, the verdict is **`INDETERMINATE`**.
- In the 3-Het sensitivity, the original `≥ 3/4` concordance rule becomes **`≥ 3/3`**. The rule "fewer than 3 valid animals in an arm → `INDETERMINATE`" is unchanged. If dropping `Het_5` leaves fewer than 3 valid Het animals, that sensitivity cannot support `CONSISTENT` or `INCONSISTENT`, and the verdict is `INDETERMINATE`.
- If the authors answer that `Het_5` is not `Het_2`, or that `Het_5` does not belong to the cohort, the sensitivity without `Het_5` **becomes the primary analysis**, whatever the result.
- If the authors confirm that `Het_5` is the same animal as `Het_2`, the "unverified" mark is removed.
- If there is no answer, the primary analysis with the "unverified" mark stands.
- This rule applies **before and after** any look at the outcome. It is not chosen by the result.

### E1-3 · Author annotation

- The primary classification remains the protocol's own outcome-blind vote on non-target markers.
- **Variant A** (author annotation) is now `comb_cluster`, and `MCA_annotation(1)` must agree with it. A cell on which the two disagree about cone versus rod is excluded from Variant A. The disagreement count is logged as a cell count, not as expression.
- `MCA_annotation(2)` and all smoothed annotation columns are excluded from every classification criterion. They may appear only in a descriptive table of label concordance, counting cells by class, and never using expression of the six target genes.
- The `CONSISTENT` requirement "direction maintained in the author annotation" now refers **only** to this redefined Variant A.
- Variant C, where it intersects the primary calls with author labels, uses this redefined Variant A.

### E1-4 · Primary object

- The primary object is **`Seurat.Robj`** (8,827 cells), which does not contain the later author removal of cluster-12 cells. The protocol's pre-specified QC is applied to it.
- SHA-256 `Seurat.Robj`: `4c264c15063143ce12a7770cc945ec2d090ff4651b0a0c01fad780a37d7ff686`
- **`seurat_mat_final.Robj`** (8,638 cells) is a mandatory sensitivity.
- SHA-256 `seurat_mat_final.Robj`: `84c77cc4f0eb5ad22084c179b9c7fc4fa4a448ad55207cb991ef011516a7af6d`
- If the direction differs between the two objects, the verdict is **`INDETERMINATE`**.
- This replaces the original sentence that named `seurat_mat_final.Robj` as the primary input. The replacement is locked here, before any outcome is read, and cannot be reversed after an outcome is seen.
- Archive pin unchanged: `7526ca2f21991fb61740879f80e77d4405a26f846f426d661f9fabc95ec0d5fc`.

### E1-5 · Mitochondrial fraction

The mitochondrial fraction is **recomputed from raw counts**, using genes whose symbol starts with `mt-`. The stored `percent.mito` column is not used.

The numerator is the sum of raw counts of `mt-` genes. The denominator remains the protocol's non-target UMI (total UMI after excluding the six target genes), because section 6 already requires every QC metric to be computed after those genes are excluded. Using the stored column, or switching the denominator after seeing an outcome, is not allowed.

Every mitochondrial threshold in the locked protocol, converted to a fraction:

| Protocol clause | Original wording | Locked fraction |
|---|---|---|
| Section 6, standard cell QC (primary) | `percent.mito ≤ 10%` (`0.10`) | `≤ 0.10` |
| Section 6, named inDrop depth sensitivity (exact D03 QC) | `percent.mito ≤ 10%` | `≤ 0.10` |
| Section 6, strict cell QC (sensitivity) | `percent.mito ≤ 5%` (`0.05`) | `≤ 0.05` |

The protocol contains no 20% mitochondrial threshold. No other mitochondrial cutoff is introduced. The numeric cutoffs are unchanged; only the unit and the source of the fraction are fixed.

---

## 4. Unchanged Rules

Unchanged, and still binding:

- H1, H2 and H3, their predicted directions, and their falsifiers;
- the `0.10` log₂ margin;
- `≥ 3/4` P23H/+ animals in the 4 vs 4 primary analysis, and `≥ 3/3` when an arm has 3 animals;
- cell floors of 20 (standard) and 50 (strict), and "fewer than 3 valid animals in an arm → `INDETERMINATE`";
- the opposing-marker veto and the prohibition on a selective `Gnat2` reading if the veto falls below the floor;
- equal animal weights, `log₂(CPM + 1)`, and the exact `C(8, 4) = 70` permutation for the 4 vs 4 analysis (minimum two-sided p `2/70 ≈ 0.0286`);
- cage rules, including "cage block unverified" if cage is absent;
- all prohibitions in section 9 of the original protocol;
- publication symmetry of null and opposite results;
- private data stay outside Git. While terms of use are pending, only qualitative verdicts may be released.

A verdict of `CONSISTENT` or `INCONSISTENT` must also satisfy the new requirements in E1-2 (same direction without `Het_5`) and E1-4 (same direction in both objects). These are additional conditions. They cannot turn an `INDETERMINATE` result into `CONSISTENT`.

---

## 5. Execution

The analysis executor remains Retina Lab · Engenheiro, running against the original protocol commit `2c41bdbe7f0883729691d175d7d2ce1492f38d90` **and** the commit that adds this amendment. Gate G8 audits the result against both, using the SHA-256 values in `PRJNA707351-P23H.sha256`.
