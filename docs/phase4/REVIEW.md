# Independent Phase 4 review

Scope: reading in read-only mode of the frozen RHO protocol in 5df88c4, audit-base, four protocols, scripts and new tests; review of the RHO CSV and available documentation of metabolism, RUSH2A and recovery. No repository file has been edited. SVD check was adapted to scripts/phase4/rho_audit.py. The prototypes from the reviewer were left in the work cache. No download or external access in this review.

## Checks completed

- RHO protocol does not differ from 5df88c4.
- Nine historical hashes from RHO sources match the files in /workspace/rhocache.
- F was rebuilt directly from the Manian supplement, removing all 119 Roushar variants from each position. Agreement with matrix up to 5e-10. There are no labels in the background and sensitivities keep the original exclusion.
- Independent regression by increased system and least squares, without calling the repository predictor: M3 and S in the five subsets, predictions agree up to 5e-10. MAE aggregate by position and paired bootstrap PCG64 4701 with 10,000 samples reproduced.
- Full Roushar set: 119 variants/86 positions; MAE M3 0.108081620812; S 0.109621222800; win M3−S −0.001539601988. Nominal CI [-0.002227759101; −0.000887736024]; Bonferroni [−0.002389316132; −0.000749948940]. All the subsets have negative direction, but adjusted CIs by segments and both methods cross zero.
- Exploratory Retraining: Code keeps all copies of the position out of training when it is in the test. Independent weighted regression, without expansion of lines, checked 12 ridge/OLS draws up to 1.23e-15. I did not repeat the full 2,000 draws. CSV informs 95% CI for ridge [−0.007838717; +0.005891546] and OLS without B [−0.003072247; +0.001609993].
- 31 Unittest Phase 4 tests passed, including constant target RHO controls, retained label perturbation, scale, HGVS, duplicates and exclusion from the target set.

## Interpretation that must remain explicit

1. Absence of decomposition gain does not demonstrate universal biological superiority of the single score. The effect is small; T=F+D, decomposition changes parameterization and the ridge penalty; CI with retraining crosses zero. The extension is post-hoc and does not replace the frozen protocol.
2. Gain of M3 over B on surface does not answer the primary question of signaling. Manian measured trafficking of the same substitution and has used Roushar as a reference; it is not variant prediction without assay or independent blind validation.
3. McKee per segment has only three folds and absolute poor performance: MAE B 1.57287 and M3 1.46504 against M0 0.19730. Isolated incremental gain does not indicate predictive utility. M0 may have Spearman very negative in LOPO by construction of the mean that omits the position.
4. RNA: pools, lineages and times are not independent replicates; absent p/q are correct. Composition is recovered after QC and exploratory annotation, with large unclassified fraction (mainly 61.1% to 92.7%). Without EmptyDrops/SoupX/DoubletFinder, do not convert this into tissue abundance. CLRN1/STAT3 divergent in the complete set; excluding RDH12 changes the diagnostic analysis to consistent, revealing etiological dependence.
5. Metabolism: balance/convergence validate the simulator, not physiology. M3=M4 at baseline capacity and doubling capacity is equivalent to rescale vL/vO; already recognized in the text and tests. Quantities of assumed parameters are not clinical CIs, and holding out the generating equation is not biological validation.
6. RUSH2A remains synthetic contract, blocked by access; tests do not cover a complete clinical pipeline or perform 48m prediction. Recovery distinguishes response to light/selected tasks of comparative effectiveness and does not add PIONEER case to the series as replication.

## Limits of revision

I did not rerun the complete matrices of scRNA or the external bibliographic search, I did not independently verify each statement of the articles and did not rerun all RHO retraining. I checked local data/artefacts and logic. Final documents RHO/RNA were not yet present in the initial reading; I do not witness texts that are written after this opinion. I did not identify a blocking numerical error in the reconstituted RHO contrasts.

One potential robustness issue did not affect these CSV outputs. The original `lodo()` counted expected datasets even without eligible contrasts. With missing sources, `status_global` could indicate consistency despite an inflated `n_datasets`. All three current datasets had eligible contrasts.
