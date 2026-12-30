# Report · Müller Glia Signature and Computational Drug Repurposing v1.0

- **Protocol:** `PREREG-MULLER-REPOSICIONAMENTO-v1.0` (`docs/muller_repurposing/PROTOCOL-v1.0.md`)
- **Protocol SHA-256:** `e9e4d7a7961c806c26b1b0c55ee55cb6bfc37ab8b08735f20bc6a7cb4f553b97`
- **Pre-analysis timestamp:** commit `29c07a029a56cbe640cdbb5e921da47d881cc3eb` on branch `prereg/muller-repurposing-v1`, 2026-12-30 19:39:46 BRT (UTC-3); Draft PR #22 opened 2026-12-30 19:39:48 BRT.
- **Evidence class:** `F2 exploratory / hypothesis-generating`
- **Clinical observations:** `clinical_n = 0`
- **Use:** `RESEARCH USE ONLY` · non-commercial use only
- **Global verdict:** `INDETERMINATE` / `INDETERMINADO`
- **Independent audit:** G8 by the Scientific Reviewer, `PASS` with 4 non-blocking remarks, all resolved in this report (Section 7).
- **Gate impact:** none. G4 and G6 remain `BLOCKED`; D01 remains `REFUTED`; D02, Chen S02 and OCT-980 remain `BLOCKED`; D03 remains exploratory F2; the previous PRJNA707351 cone hypotheses H1–H3 remain `INDETERMINATE`. Nothing here is evidence of treatment, efficacy or cure.

This report contains only aggregated results and control metrics. It contains no matrices, no cell-level data and no barcodes.

## 1. Verdict

The closed decision rules (protocol Section 10) give **`INDETERMINATE`**. Four independent barriers each prevent a positive result:

1. **Depth veto (Section 3.1).** The residual Spearman correlation between the per-animal primary signature score and `log2(L_i)`, within litter × genotype, was **`rho_resid = +0.7857`** (`|rho_resid| ≥ 0.70`). Müller pseudobulk depth varies **10.51×** across the 8 animals.
2. **No primary candidate.** The primary method (SigCom LINCS, `R_c`) produced **0 supported candidates** after controls C1–C4. The top observed compound scored `R_c = 0.22036`, below the C1 95th percentile (`0.25120`) and the C2 95th percentile (`0.25075`).
3. **Method divergence and lower stability.** The simple reference (Fisher exact test) supported 5 compounds, so the two methods diverge. In leave-one-animal-out runs, the primary method was less stable than the simple reference: mean top-10 Jaccard **`0.0557`** versus **`0.1090`**.
4. **No approved compound.** **0 of 5** Fisher-supported compounds have an approved registration with FDA, EMA or ANVISA. All 5 are experimental: 4 Broad Institute `BRD-K` codes and `U-74389F`. All 5 returned HTTP 404 from the official Drugs@FDA API on 2026-12-30.

Even without the depth veto, barriers 2–4 would leave zero viable approved candidates.

## 2. Aggregated Signature Summary

| Item | Aggregated result |
|---|---|
| Primary Müller cells (`comb_cluster` ∩ `MCA_annotation(1)` + QC) | 608 cells; minimum 32 per animal; all 8 animals above the floors of 20 and 30 |
| Broader sensitivity (`comb_cluster` + QC) | 777 cells; minimum 41 per animal |
| Photoreceptor block | 50/50 listed genes present and excluded from the clean signature and clean background |
| Clean universe (expressed, mapped 1:1 by MGI + HGNC, present in SigCom LINCS) | 9,242 genes |
| Clean primary signature (`\|Δ_strat\| ≥ 0.50`, strict concordance across both litters) | 50 up / 50 down |
| Sensitivity threshold (`\|Δ_strat\| ≥ 0.25`) | 50 up / 50 down |
| Mandatory sensitivities: `cell30`, `broader`, `TMM`, `DESeq2`, `equal_weight` | 100% directional concordance in all 5 |
| Ambient-RNA vetoes A1–A4 | all PASS (A1: 3/100 = 3.0% < 50%) |
| Empty-droplet ambient audit (analogous to G4) | `BLOCKED` (no empty droplets in the objects) |
| Depth check | `rho_raw = +0.2619`; `rho_resid = +0.7857` → depth veto triggered |
| Secondary cohort | `GSE183206 not evaluated` |

**Normalization note.** TMM (Robinson & Oshlack 2010) and DESeq2 (median-of-ratios) were implemented manually in base R, because the Bioconductor packages `edgeR` and `DESeq2` were not installed in the execution environment.

## 3. Drug Scoring and Negative Controls C1–C4

Resource: SigCom LINCS `l1000_mean_cp` (primary resource; fallback not needed). 33,609 compound rows scored over 12,327 genes.

| Control / metric | Primary method (SigCom `R_c`) | Simple reference (Fisher `−log10(p)`) |
|---|---|---|
| Compounds with BH `q ≤ 0.10` | n/a | 268 |
| C1 (29 litter-stratified permutations, 95th percentile at position 28/29) | threshold `0.25120` → 0 pass | threshold `5.3652` → 5 pass |
| C2 (100 decile-matched random signatures, 95th percentile at position 95/100) | threshold `0.25075` → 0 pass | threshold `4.7510` → 18 pass |
| C3 (pure photoreceptor signature, 34 genes: 32 up, 2 down) | before → after C3: 0 → 0 | before → after C3: 5 → 5 |
| C4 (inverted signature) | max sign-flip error `0.000e+00` ≤ `1e-10` (PASS) | PASS |
| Supported candidates (C1–C4, plus BH `q ≤ 0.10` for Fisher) | **0** | **5** |
| Leave-one-animal-out mean Jaccard (8 runs, top 10) | `0.0557` | `0.1090` |

C3 background after the G8 correction: `bg_c3 = 9,283` genes (clean universe of 9,242 plus all 41 expressed, 1:1-mapped photoreceptor genes present in SigCom LINCS). Compound names were normalized with Unicode NFKC, as required by Section 6.2; NFKC changed none of the 33,609 names.

## 4. Post-Score Filters (Section 9)

The 5 compounds supported only by the simple reference were `brd-k15801082`, `brd-k47033137`, `brd-k50733069`, `u-74389f` and `brd-k07485506`. None passed the regulatory filter in Section 9.1 (approved drug status in FDA, EMA or ANVISA). **Viable approved candidates: 0.** These compounds are recorded here only as rejected results; they are not therapeutic suggestions.

## 5. Limits

- Exploratory F2 analysis on previously examined data; not a prospective test on untouched data.
- One cohort, all male mice, `Rho P23H/+` at PW7. P23H ≠ rd10.
- RNA abundance in Müller glia is not Müller glial function, protein, or vision.
- `INDETERMINATE` is not a refutation of a Müller signature and not evidence for any compound.

## 6. Attribution, Terms of Use and Privacy

- Data source: PRJNA707351, original study **PMID 34799683**. We thank **Dr. Zhongjie Fu** and **Dr. Chenxi Qiu** for sharing the data and confirming the litter structure.
- Use is strictly non-commercial.
- The original PRJNA707351 files remain private. No Seurat object, matrix, barcode or cell-level count is included in this repository.

## 7. G8 Remarks and Their Resolution

The independent G8 audit returned `PASS` with 4 non-blocking remarks. All were resolved locally before this report:

1. The C3 background now includes all expressed, 1:1-mapped photoreceptor genes present in the drug resource: `bg_c3` changed from 9,276 to **9,283**. After rerunning with seed `20261230`, the verdict stayed `INDETERMINATE` with 0 approved surviving compounds. The only numerical change was in the Fisher C3 score column, in 277 of 33,609 rows (maximum absolute difference 0.000249), with no change to any C3 pass flag.
2. Compound-name normalization now applies Unicode NFKC.
3. The manual base-R implementation of TMM and DESeq2 is documented (Section 2).
4. The exact timestamp of the pre-registration commit and of the Draft PR opening, the line `GSE183206 not evaluated`, and EMA and ANVISA besides Drugs@FDA are recorded.

## Resumo executivo em pt-BR

- Resultado global: **`INDETERMINADO`**. É uma análise `F2 exploratory / hypothesis-generating`, com `clinical_n = 0` e `RESEARCH USE ONLY`, de uso não comercial.
- Quatro barreiras independentes: veto de profundidade (`rho_resid = +0,7857`, variação de 10,51×), 0 candidatos no SigCom LINCS após C1–C4, estabilidade LOAO menor que a do Fisher (`0,0557` contra `0,1090`) e 0 de 5 compostos do Fisher aprovados por FDA, EMA ou ANVISA.
- Assinatura: 608 células de Müller na definição primária e 777 na mais ampla; 50 genes de fotorreceptor excluídos; universo limpo de 9.242 genes; 50 genes para cima e 50 para baixo; 100% de concordância nas 5 sensibilidades; vetos A1–A4 passaram. `GSE183206 not evaluated`.
- O protocolo foi carimbado antes da análise no commit `29c07a02` (19:39:46 BRT; Draft PR #22 aberta às 19:39:48 BRT). A auditoria G8 deu `PASS` com 4 ressalvas, todas resolvidas.
- Citação: PMID 34799683, com agradecimento à Dra. Zhongjie Fu e ao Dr. Chenxi Qiu. Os arquivos originais do PRJNA707351 permanecem privados.
- Nada aqui é recomendação terapêutica nem prova de tratamento.
