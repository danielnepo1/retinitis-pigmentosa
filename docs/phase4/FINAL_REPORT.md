# Phase 4 · Testing hypotheses about retinitis pigmentosa

**December 24, 2026 · Executive summary**

In 119 RHO substitutions at 86 positions, **splitting the trafficking score into a position-specific background and a substitution-specific deviation did not improve prediction of surface expression**. Mean absolute error (MAE) was 0.1081 with the composite score and 0.1096 with separate components, in log10 fluorescence units. Refitting the models in 2,000 position resamples gave a 95% interval for the gain from −0.00784 to +0.00589. This does not establish equivalence.

This retrospective comparison of cell assays leaves the primary question of **light-evoked signaling unanswered**. We could not obtain Chen’s final scores or individual RUSH2A data. These results cannot establish clinical efficacy or safety or guide an individual’s care.

[Audit](BASELINE_AUDIT.md) · [Work log](PLAN.md) · [Sources](SOURCES.csv) · [Reproduction](REPRODUCE.md) · [Independent review](REVIEW.md) · [Negative](NEGATIVE_RESULTS.md) · [Access](PENDING_ACCESS.md)

## Five lines of research

| Topic and status | Available evidence | Interpretation |
|---|---|---|
| [1. RHO](RHO.md) · partially completed | Manian contributed 6,612 missense variants, Roushar 119 substitutions, McKee 660 and the stress assay 38 unique measurements. In Roushar, chemistry and context alone gave MAE 0.4373. Including measured trafficking reduced this to 0.1081. | Each component adds information to the other, with no reliable improvement over their sum. This cannot predict function for an unassayed substitution. Holding out entire McKee segments gave MAE 1.465 with trafficking versus 0.197 for the simple mean. |
| [2. USH2A](RUSH2A_ACCESS.md) · **ACCESS BLOCKED** | Policy, form and literature checked. [Protocol](PROTOCOLS/RUSH2A.md) and synthetic data contract with 10 tests. No individual observations analyzed. | Predict study-eye EZ area at 48 months from baseline alone. Compare persistence, EZ plus mean sensitivity, and the same model with the transition measure. Prior work examined overlap between assessments. We have no prediction results yet. |
| [3. Transcriptomics](RNA.md) · exploratory | Verified that 20 RDH12 columns match across 21,862 genes. Four PRPF31 libraries yielded 18,553 cells after primary filtering, **one pool per condition and time point**. At D285 the CLRN1 log2 ratio with a pseudocount was −0.329 in putative Müller glia and +0.254 in putative rods. | No stable shared signal emerged. Unclassified cells accounted for 61–93% of each library. Cell line and condition were confounded. No cell-level p or q values. RPGR metadata only. |
| [4. H01](METABOLISM.md) · exploratory simulation | Five models, five scenarios and 256 paired draws. In the combined scenario, the 2.5th and 97.5th percentiles of the substrate–NAD interaction were −0.00670 and +0.04550. Outside the synthetic training range the linear rule gave MAE 0.1128 versus 0.0642 for the mean. | The magnitude depends on model formulation and parameters. The M4 capacity perturbation is equivalent to changing two rates in M3. Energy and function lack joint calibration. RNA does not measure metabolic flux. |
| [5. Functional recovery](RECOVERY.md) · targeted review | Eight studies. H08 has preclinical support limited by follow-up. In H09, grafts persisted for two years in two people. In H10, PIONEER assessed device-assisted perception and safety. Argus II showed favorable device-on versus device-off comparisons on specific tasks. | Functional graft integration, broad visual recovery and comparability across strategies remain unproven. Keep perception, task performance, independent mobility, adverse events and durability separate. We did not pool the PIONEER case report and series. |

![Position-weighted MAE and sensitivity analyses for RHO](../../results/phase4/rho/performance.png)

## Revisiting earlier hypotheses

| Claim assessed | Status | What has changed or been preserved |
|---|---|---|
| 96 genes, 73 strict, 480 pairs, four clusters per spacing | Reproduced | EYS, PRPH2, RHO and USH2A. Only PRPH2 and RHO also passed the window-based search |
| Robust periodicity or general enrichment in edges and pauses | Not reproduced | No positive adjusted spectrum test. M01 and M02 without support |
| M03 and context independent chemical difference | Partially reproduced | Association in the main panel attenuated by codon control. Inconclusive 5W0P Gain |
| Historical RHO decomposition | Reproduced | 19/59 and 54/59 met or exceeded 0.70. K296N and F9L recur. Keep separate from the historical 40/115 in a different subset. |
| Better surface prediction when separating components | Not reproduced | Unfavourable contrast with fixed predictions. The uncertainty with readjustment is also compatible with small gain |
| H04 and improvements in signaling or measured stability | Not tested | Harmonized signaling scores and comparable experimental stability measurements are missing. Predicted ΔΔG cannot fill this gap. |
| H02, consistent direction of CLRN1 and STAT3 across etiologies | Contradicted in this subset | Including RDH12 reveals divergence. In PRPF31 the direction depends on cell class and time. The glial mechanism remains unresolved. |
| M04 outperforms the mean on held-out data | Contradicted in this test | MAE 0.609 versus 0.564. This leaves other energy mechanisms open. |
| M05, general association of the network with outcomes | Not reproduced | 0 of 24 q associations below 0.05 |
| H01, H03, H05–H10 and five simulated combinations | Inconclusive or untested biologically | The historical simulator has been reproduced. No combination has been validated. Longitudinal protocol does not test molecular correction H05 |

The [initial inventory](HYPOTHESIS_REGISTRY.csv) preserves the state prior to the analysis. The [updated inventory](FINAL_STATUS.csv) separates biological questions from the results of each test. The simulations and historical priority classifications were maintained.

## Quality control

The states indicate the verification made in each scope. A calculation that reproduces numbers does not convert evidence into clinical validation.

| Gate | Status | Justification and evidence |
|---|---|---|
| G0 | PASS | [SHA and audit](BASELINE_AUDIT.md), main at 2329406, isolated branch without AGENTS.md or PR open in consultation |
| G1 | PASS | [30 commands](../../manifests/phase4/logs/base.txt) in the reproducible scope. Binary differences in PDFs with identical text. No reconstruction of bulky genomic caches |
| G2 | PASS | [Manifest](../../manifests/phase4/integrity.csv), protein reference, duplicates, scales and exclusions. One of 89 bulk columns lacked a unique match and was excluded as an independent replicate. |
| G3 | PASS | Positions, segments, comparators and paired intervals for RHO. Correction across three contrasts. One pool per condition precludes between-donor inference. |
| G4 | PASS | [33 tests](../../manifests/phase4/logs/clean.txt), including null, absences, duplicates, incompatibilities, leakage and invariants |
| G5 · real data accessible | PASS | Surface assays, stress, expression ratio and RNA performed with public sources. Segregated simulations |
| G5 · signaling and RUSH2A | BLOCKED | Missing final scores and authorized clinical data. No results reported. |
| G5 · biological test of H01 | BLOCKED | No comparable joint measurements for fitting and independent evaluation. |
| G5 · clinical inference H08–H10 | Not applicable | Documentary extraction, no individual clinical analysis |
| G6 | PASS | [Computational review by another agent](REVIEW.md), second implementation of surface contrast in five subsets and verification of 12 resamples. There was no specialized human review or independent reproduction of the entire literature. |
| G7 | PASS | [Run in a clean virtual environment](../../manifests/phase4/logs/integrated.txt), checked caches, exit 0 and empty git diff, including retraining, tables and graphics |
| G8 | PASS | Summary, sources, limitations, preserved history and access by the README. No merge, article publication or external submission |

## Editorial decision

**RHO** may support a methodological note once we have the functional data and assess prior work on the specific question. Earlier studies examined surface agreement. We did not write a multidimensional paper based on this proxy. **USH2A** has a local protocol and [draft request](RUSH2A_ACCESS.md). No results manuscript, ethics approval or external submission is claimed.

## Next three tasks by impact and feasibility

1. **Obtain and verify Chen’s Dataset S2.** Check the scale, reference and exclusions for Light, Dark and abundance. Apply the frozen comparison and quantify disagreement with trafficking. This is the smallest dataset that could address the primary RHO question.
2. **Clarify RUSH2A eligibility and access.** After explicit authorization to make contact, confirm the signatory, ethics requirements, grid and inventory with the custodian. Reproduce published denominators in the approved environment before comparing predictions.
3. **Replicate the contrast in new cell lines.** Prioritize annotated counts with donor and differentiation identifiers, isogenic controls and comparable developmental stages. Assess CLRN1 and STAT3 within cell classes separately from composition. More cells from the same pool cannot resolve confounding.
