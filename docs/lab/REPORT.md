# Retina Lab · Scientific report and decisions

[Operate the engine](README.md) · [Results and identifiers](../../results/lab/reference.json) · [Audit](AUDIT.md)

**Conclusion.** Trafficking rhodopsin, metabolic indicators and glial markers alone are not enough to infer recovery of vision. The results below come from two different operations. The first checks known results from versioned files. The second test the behavior of the software with assumed parameters. There was no new collection, treatment or clinical confirmation.

## Exploratory re-analyses

| Axis | Positive signal | Contrary or inconclusive result |
|---|---|---|
| [A · RHO](rho.md) | In Scott's directed panel by position, trafficking reduced the error against the mean by 0.181, rated CI from 0.090 to 0.265. | 9 of 23 substitutions with trafficking ≥ 0.70 had a signal < 0.70. Five persisted with margins. Transferring to 20 positions, MAE from 0.449 to M3 from 0.269 of the mean. The YC-001 response also did not improve the surface test of Phase 5. |
| [B · Energy](energy.md) | In Wögenstein, the reference of WT rods was better in contrast P23H than the mean WT. | Feng showed error of 0.738 for the proportion of NAD+ and 0.488 for persistence. In Xue the reporter changed direction between means. The P4 gain included zero and changed signal with the scale. None of these systems calibrate the rest of them. |
| [C · Glia](glia.md) | In SMART the progenitor contrast was +4.037 percentage points. | Cycle was −0.354 percentage point and the double panel showed no increase. There are opposite signals in 10x. CLRN1 varied direction in RPGR. There's no independent biological replication in the pools. The acuity rd10 admits preservation and integration as rival explanations. |

The forms link protocols, hypotheses, denominators, sources of parameters, simple references and rules of abstention. [Previous negative results](../phase5/continuation/NEGATIVE_RESULTS.md) They're still valid. The 20 duplications in RDH12 and the limits of agreement of outcomes in PIONEER remain recorded. Atlas, H01–H10 and IDUA extension were not reinterpreted as ten calibrated biophysical models.

## Synthetic engine tests

The values are dimensionless. Virtual time τ from 0 to 4 has no physiological conversion. For the reference we used the protocol of each family, eight paired units, seed 42, increment u = 0.35, control u = 0 and four intervals. The initial entry of each replica adds a uniform deviation between −0.02 and 0.02 in the fields marked below. All the conditions of the replica share this starting point.

- **A.** Abundance 0.8, trafficking 0.25 and 0.3 signal vary initially. Only trafficking changes in time, by u × Δτ / 4. Unknown warp. In the end, Δ trafficking +0.35225 and Δ signal −0.000875. The scenario shows that the software represents disagreement. Constant signal is premise. No output matches a Chen score.
- **B.** G and L vary initially. In M3 the capacity k = 1 + u multiplies vL and vO. [Equations and conservation](energy.md). The final Δ ATP was +0.02075, below the criterion. There were no pairs valid for the NAD+ fraction at the end of the moment, by censorship in the reader. Neither the missing nor the censored values are zero. M0 and M1 do not represent redox. M3 and M4 coincide under the same capacity.
- **C.** Survival 0.65 and marker 0.2 vary initially. Gli 0.8, cycle 0.1 and functional reserve 0.35. Marker and cycle add u × Δτ / 4. In the rival, new cells and differentiation start from zero and add respectively u × Δτ / 4 and u × Δτ / 8 in separate indices. Integration and assistance remain in zero, function and survival remain constant. Unknown organization. The contrast between rivals in the marker was −0.0045. Indistinguishability was constructed to test for identification, without attributable benefit to proliferation.

The parameters of A and C are arbitrary test conditions. None of them represent rate, physical stimulation or therapeutic intervention. Synthetic observation channels use normal, white signal 0, standard 1, uniform independent error ±0.01 and resolution 0.001. A quantised reading in the resolution 0.001 equal to zero is registered as such. Non-zero value below 0.015 receives censorship, above 1 satura. Technical failure and absence have their own codes. The decision threshold 0.04 was chosen for the software test and exceeds the maximum difference of two errors with rounding, 0.021. It's not a clinical threshold. Quantiles of 2.5% and 97.5% describe replicates, not patient confidence intervals. Missing primary contrast prevents decision. File readers keep the scales published, without adding noise or taking on line independence.

## Next investigations

The sum assigns 0 to 3 notes for gap, discrimination, data, economy and reproduction, with weights 3, 3, 2, 1 and 1. The notes are re-examined trials. Empates are ordered by title. See [plots](../../retina_lab/analysis/planner.py) or execute `python -m retina_lab plan`.

| Priority / 30 | Decision |
|---|---|
| 24 | **Chen S02 · locked.** Validate the final spreadsheet, controls, filters, scale and version before evaluating Light in the reserved positions. Dark and secondary abundance. Not replacing Scott, YC-001 or OCT-980. |
| 21 | **ATP · executable.** Compare M0–M4 keeping seed, increment and schedule. Scan scale sensitivity in P4 files. Do not convert RNA into flow. |
| 21 | **Glia · locked for confirmation.** Search target and function paired per unit. C only demonstrates ambiguity. |
| 16 | **USH2A · locked.** Wait for authorized access to longitudinal RUSH2A to validate per person. |
| 15 | **IDUA · Next extension.** Expand the regional summary of the RPE while maintaining the four pairs and coverage controls. |

## Engineering Gates

| Gate | Status | Evidence |
|---|---|---|
| G0 | PASS | [Base, PRs, assignment and SHA](BASE.md) |
| G1 | PASS | [Clock, resume, competition and no future reading](../../tests/lab/test_engine.py) |
| G2 | PASS | Seven synthetic channels, three exploratory readers and eleven blocked entries. [Tests of readers](../../tests/lab/test_archive.py) |
| G3 | PASS | [Scott and position check](../../tests/lab/test_rho_lab.py) |
| G4 | PASS | [Numerical controls and limits](../../manifests/lab/tests.log), [transfer audit](AUDIT.md) |
| G5 | PASS | Three protocols and adapters. [Energy](../../tests/lab/test_energy.py) and [glia](../../tests/lab/test_glia_lab.py) |
| G6 | PASS | [Chromium, 1440 and 390 px](../../manifests/lab/browser.log), no assay on physical iOS device |
| G7 | PASS | [Clean copy without external dependencies](../../manifests/lab/clean.log), [90 historical regressions](../../manifests/lab/regression.log) |
| G8 | PASS | [Technical review by separate agent](AUDIT.md), without merge approval |
| Prospective biological confirmation | BLOCKED | There's no proper independent data. No instrument was classified as calibrated. |

The execution distributed the work by dependency. N0 covered scripts, hashes and comparisons. N1 and N2 covered assembly, benchmark and integration. Three N3 agents implemented the adapters in parallel. Coordination brought together the core, instruments and statistics. Another agent performed the N4 review, repeated after correcting the request for time prior to the checkpoint and the divergence between code loaded and disk. Levels indicate scope and not a model exchange claim.
