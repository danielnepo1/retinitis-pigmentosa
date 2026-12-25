# RHO v1 · 24/12/2026 UTC

Local specification written before obtaining new estimates. We knew the aggregates, articles and rows from Manian and Roushar. We reran Phase 3 and consulted Chen’s methods and notebook filenames without opening the numerical signaling table. This retrospective analysis has no external blinding or preregistration. Changes require a new version, justification and an exploratory label.

## Questions

**Primary biological question.** At new positions, does adding Manian trafficking to topology and chemistry reduce MAE for Chen’s light-evoked activity? Use the final Light score, with synonymous variants anchored at 1 and stops at 0. Higher scores indicate greater signaling. Do not substitute Light/Dark. Dark and total abundance are secondary. Analyze Scott separately if reference and direction can be verified. Without a verified table and scale, mark the test blocked. EL2–TM6 covers only part of the protein.

**Separate, executable question.** Does splitting trafficking into background and deviation improve prediction of Roushar Apo surface intensity (log10 fluorescence, higher means more expression)? Test each component given the other. Manian measured the substitution itself experimentally and used Roushar as a reference. Results cannot establish performance on unassayed substitutions. Secondary outcomes are Manian ER stress (log2, higher means more stress) and McKee surface ratio (with versus without the study condition, higher means relative increase). Neither measures stability or signaling.

An observation for missense substitution, P08100 v250 sequence 1, 348 aa, MANE NM_000539.3. Accept protein in one or three letters, p. with or without parentheses. Require valid 1-based position, identical original residue and standard alphabet. No inferring isoform or ambiguous DNA. Delete deletions, stop, synonyms and complex. Collapse identical duplicates, conflicts interrupt. Delete missing without imputation. Minimum 20 positions. In Light omit C264F as on the notebook and declare conflicts with final edition.

## Comparisons

Use ridge regression with an unpenalized intercept, penalty 1, training-only standardization and no hyperparameter tuning. M0 uses the training mean. M1 uses the original residue, topology and fractional position. M2 uses amino acid identities, Grantham distance and absolute differences in hydropathy and simplified charge. B combines M1 and M2 without duplicate columns. M3 adds Manian’s composite trafficking score T to B. M4 adds Phase 3 contacts within 10 Å from 5W0P only in the valid subset, refitting M3 on the same rows. Omit conservation unless harmonized. Clinical information is descriptive only.

In Roushar, define F as the Manian mean after excluding **all** target-table substitutions at the position, including training substitutions and those removed in sensitivity analyses. Define D = T − F. Compare B+F, B+D and B+F+D (S) against B and M3. Report missing F. Skip decomposition at saturated positions without an independent background. No mean may include held-out labels. Also predict Manian T using only M0, M1, M2 and B, excluding T, F and D as predictors.

Leave out one entire position at a time. In sensitivity analyses, leave out one of the 15 UniProt segments at a time if at least two are available. For T, use five folds based on position modulo 5 and the same segments for sensitivity analyses. Use identical partitions within each analysis. Refit Apo surface models separately after excluding the [45%, 55%) window by residue midpoint, requiring both trafficking methods, and excluding all positions in `findings/rho_pairs.csv`. Abstain if coverage is insufficient.

## Decision

Weight positions equally for MAE. Gain equals comparator MAE minus expanded-model MAE. Secondary metrics are RMSE with the same weighting and substitution-level Spearman correlation. Compute 95% percentile intervals with 10,000 paired position resamples of fixed predictions using PCG64 seed 4701. These exclude retraining uncertainty. For the primary signaling comparison B versus M3, require a strictly positive interval and consistent direction by segment. An upper bound ≤0 contradicts gain in that assay. Crossing zero is inconclusive. For the three surface contrasts (M3, B+F and B+D versus S), also use simultaneous Bonferroni intervals at 1−0.05/3. Each gain requires a positive adjusted lower bound and preserved direction in all estimable sensitivity analyses. Other nominal intervals are exploratory. Include a constant-target synthetic control and perturb held-out labels. No clinical classification.

Describe profiles only with confirmed signaling measurements on the specified scale. Compare low T (<0.70) with relatively preserved Light (≥0.70), the reverse, both low and both at or above threshold. Mark profiles inconclusive when signaling is missing. Examine continuous discrepancies using held-out errors. Disagreement between surface assays cannot establish preserved function.
