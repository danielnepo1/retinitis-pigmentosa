# N4 adversarial review of the extension

**Opinion of 24/12/2026 UTC.** The results obtained support the descriptive conclusions, with caveats about selection and influential observations. The gain of adding trafficking to the context model remains inconclusive. The mean of the Arr3 prediction errors changes interpretation with the removal of an arm. In a subclone, the direction of CLRN1 depends jointly on the glial classification and the presence of an organoid.

Another computational agent reviewed the changes from `84d64f3` through `17c6deb` in this line of work. An [independent calculation](../../../scripts/phase5_ext/reviewer.py) uses a separate implementation, the same deposits and part of the same derived data. There was access to the results before the review. Independence is limited to implementation and critical reading. External human assessment and replication remain pending in independent data. The review does not cover the subsequent synthesis, panel or integrity of each citation.

## RHO · How could spurious evidence of prediction arise?

**Transcription or mixing of scales.** I visually checked the 41 entries of the [Colonies manifest](../../../manifests/phase5_ext/rho_colonies.csv) with the four pages rendered from Scott's thesis, PDF 236–239, S5.2–S5.5. I confirmed 12 explicit controls, two entries excluded by possible or indicated mixture and 27 usable signals. Vector controls are lines identified as *Empty*, excluding colonies from the selection noted as empty vector. Only plasmid WT controls were eligible. The median of the four G188E readings is 5.6975. Its ratio goes from 0.739 to 0.669 after subtracting the vector. M216T appears in two tables. Counting these readings as independent substitutions would inflate coverage.

I re-opened the Genetics S2 spreadsheet and checked position, substitution, dark, light, activation and interval of 34 missense substitutions. Column G corresponds to the normalized signal under light. In L125R the raw mean under light is smaller than in the dark, although G is positive. Using G as a gain over the dark would change the meaning of the assay. I also checked trafficking, standard error and difference with YC-001 in the 57 Manian entries. I confirmed the quadrant counts and the five discrepancies that persisted beyond the uncertainty margins. The margins are diagnostic, without simultaneous coverage guaranteed.

**Leakage and weak comparators.** I recreated segments, identity encodings, partitions and ridge fits by dual form, using only training to standardize. I reused the three chemical variables of the Phase 4 matrix. I retained the two replacements of position 164 together. I recalculated the [800 forecasts](../../../results/phase5_ext/rho/predictions.csv), 32 performance lines and 32 contrasts with 10,000 paired resamples. I repeated 2,000 fits of the targeted panel using multiplicity weights. I found no divergence above the absolute tolerance of 5.1 × 10⁻⁹. The strongly negative correlations of M0 have arithmetic explanation. With one substitution per position, the mean of the others falls when the omitted value rises.

| MAE by position | Mean | Training median, post hoc | T | B | M3 |
|---|---:|---:|---:|---:|---:|
| Directed | 0.488 | 0.469 | 0.307 | 0.499 | 0.428 |
| Colonies | 0.266 | 0.272 | 0.281 | 0.399 | 0.421 |
| Directed → Colonies | 0.269 | 0.386 | 0.277 | 0.492 | 0.449 |
| Same transfer discounting vector | 0.288 | 0.375 | 0.327 | 0.521 | 0.496 |

The median training responses provide a simple reference for absolute loss. T surpasses both constants in the targeted panel. On transfer, T beats the median but loses to the mean. The interval for gain over the mean includes both signs. B−M3 also admits both signs. Positions 15, 164 and 299 were left out of the transfer test. **Only G188E among the 20 test substitutions has T <0.70**, against 11 out of 34 in training. There is little information about the transferability of responses at low trafficking. Selection, background, common laboratory and shared denominators limit the interpretation of intervals by position. Measuring T for the substitution itself is a requirement of the model. [Scott's data](RHO.md) do not resolve Chen's primary question.

## Other axes · what resists objections?

- **[Energy](ENERGY.md).** I re-opened the two P4 spreadsheets. The proportional gain of NAD+ in the ATP prediction is +0.132, range of −0.301 to +0.450, and changes to −0.044 in the published relative scale. I also recalculated the Arr3 contrast with the aggregates. In the four arms, the gain from predicting Arr3 by ATP against 1 is −0.038. Omitting each arm at a time, it goes from −0.118 to +0.050, with inversion when removing FCCP. This post hoc sensitivity analysis restricts the conclusion to the panel observed. Common control and lack of individual link between histology and NMR prevent treating errors as four independent replications. I did not re-implement the M0–M4 dynamics.
- **[RNA](RNA.md).** I recalculated glial classification, denominators and CLRN1 of the 21 organoids from RNA matrices, including label assignment in USH2A. The eight main and strict contrasts and their leave-one-out results agree. By combining, after the results, the SOX9/VIM selection and the omission of one unit at a time, G8 varies from **−0.326 to +0.347** in log2, although the full estimate is +0.106. B7, E11 and USH1C remain positive in this diagnostic analysis. This weakens G8 stability and maintains the objection to the uniform fall. The same parental control serves three comparisons. The two lines of USH1C confound condition with lineage. I checked the 42 state contrasts from file counts. I did not re-examine the ASCL1 and YAP matrices or the depth sub-sample. Grouped retina files do not identify variation between animals.
- **[Lysosomes](LYSOSOMES.md).** I re-opened the eight RNA matrices of the RPE and confirmed the 48 paired contrasts. For IDUA, 2/4 donors with detection in both regions and a sign reversal when changing the minimum nucleus count leave the regional bias undetermined. The 1,707 nuclei do not increase the number of pairs. RNA in healthy tissue does not locate the origin of the lesion in IDUA deficiency.
- **[Clinic](CLINICAL.md).** The sponsor's statement confirms 4/8 with favorable changes in tasks. Using the 6/10 margin in the retrospective FST cut, I enumerated contingency tables compatible with each possible total of 4 to 6 responses in tasks. All allow both positive and negative associations. I also checked excerpts from Hirami's protocols and plans, including the correction of the FST's meaning in amendment 2.2 → 2.3, the ambiguous limit of exactly 3 dB and the descriptive evaluation of two people. Anatomy at 52 weeks can't locate the functional signal. No readjudication of patients or access to the full PIONEER appendix.

## Chronology and reproduction

The protocols of [RHO and clinical](PROTOCOLS/CLINICAL_RHO.md), [energy](PROTOCOLS/ENERGY.md), [RNA](PROTOCOLS/RNA.md) and [RPE](PROTOCOLS/LYSOSOMES.md) precede the respective tables in the Git history. A [scale amendment](PROTOCOLS/RHO_SCALES.md) came after partial inspection. The [RHO sensitivity plan](PROTOCOLS/RHO_SENSITIVITY.md) already cites the results, although its commit precedes that of the CSV. The RNA, relative scale P4 and Arr3 diagnoses are also post-inspection. The commit order documents the version sequence and does not establish blinding.

At the root, run with the Phase 5 environment. The first call uses only versioned files. The second adds the local files in `../rhocache` and `../scratch/{rho,energy,liso,rna_ext}`, RHO refits and organoid matrices. For these, reserve 6 GB of RAM. Neither command downloads files or overwrites results. [Execution output complete](../../../manifests/phase5_ext/reviewer.txt).

```sh
export OPENBLAS_NUM_THREADS=1
../rp5-env/bin/python scripts/phase5_ext/reviewer.py
../rp5-env/bin/python scripts/phase5_ext/reviewer.py --sources --rna
```
