# G8 · Independent review of computational validity

**PASS with caveats for the increase of the software examined.** Technical review performed by a separate agent, without participation in the adjustment or implementation. Scope restricted to retrospective re-analyses, the operation of synthetic scenarios and local traceability. External biological confirmation remains **BLOCKED**. No medical advice or integration authorization has been issued.

## Material conferred

The base was `ccc61e0bb7a6009564d788b64571cff892784b5e`. I compared the 59 inherited files listed in the examined version of [inputs.json](../../manifests/lab/inputs.json) directly with the base objects by `git show` and SHA-256. They all coincided. The three other entries are the new protocols. The identifier of the copy of the work that was audited prior to the commit was `7011c5624f1f54627c0f461640e08c5785e4512537db8d9a3b5699f49a1b1c51` (SHA-256 of the concatenation of the 15 Python files in `sorted(Path('retina_lab').rglob('*.py'))`). Later changes require a new conference.

I re-executed the verifiers of the three historical editions (78, 82 and 97 files) and the 29 tests then present in `python -m unittest discover -s tests/lab -v`. Everyone's passed. In a separate temporary directory, I started the three simulations at τ = 0, confirmed the absence of analysis at this stage, resumed up to τ = 4 and confronted the result with integral replay. There were 240, 160 and 240 virtual readings, respectively. The three ZIPs inspected contained code, protocols, synthetic status and provenance information, without participants' CSV files. For reproduction, the indicated basis is still required.

## Independent recalculation

I read directly the CSVs with the default library without calling the adapters to get the table values.

| Question | Conference | Consequence |
|---|---|---|
| Does high trafficking imply high signal? | I put it together. [Scott.](../../manifests/phase5_ext/rho_s2.csv) and [Manian](../../manifests/phase5_ext/rho_manian.csv) for exchange. Of the 34 substitutions, 23 had T ≥ 0.70. Nine had a signal < 0.70 and five persisted with the margins. | Counterexamples on the directed panel. Selection prevents inferring prevalence. |
| A · Transfer | In [predictions.csv](../../results/phase5_ext/rho/predictions.csv), filtrei colonies **and** transfer partition. The 20 positions held do not overlap at 33 of the training. Recalculating absolute error by position and taking the mean obtained 0.268599 for M0 and 0.449454 for M3. | M3 lost to simple control. Also including the internal partitions of the colonies would violate this separation. |
| B · NAD+ anticipates ATP? | Divided [averages of each RCS assay](../../results/phase5/metabolism/feng_groups.csv) the respective basal mean. ATP 1.487739 and NAD+ 2.225461. Error of constant ratio 0.487739 and proportionality 0.737722. | Proportionality failed in this contrast. The averages do not form pairs of animals. |
| C · Two glial panels converge? | In [Lee profiles](../../results/phase5/glia/prox1_profiles.csv)I used SMART, lineage, main filter, and equal weight per file. Difference between contrasts in d4 and d0 of −0.354369 pp for cycle and +4.036569 pp for progenitor. | There's a disagreement between the panels. You can't deduce integration. |
| C · Glyl uniformity | I recalculated CPM and eligibility in [pseudobulk](../../results/phase5/glia/organoids_pseudobulk.csv). Of the 24 comparisons, 21 passed the floors. CLRN1 in RPGR with published annotation ranged from +1.395678 in D150 to −3.044705 in D200 in log2 scale with pseudocounting. | You don't stand for uniform driving. Repeating notes from the same pool does not create independent units. |

In the B parity test, I also compared the [historical integrator](../../scripts/phase4/metabolism.py) with [new](../../retina_lab/adapters/energy.py) using 256 vectors of `sample(256)`, M0–M4, null scenario except capacity folded in M4, 4 τ and step 0.02. Maximum absolute difference zero in the final eight states in 1.280 comparisons. This agreement tests the size of the algorithm.

## Leakage and reserves

- Local prediction routine of A excludes the entire position or segment before M0 and T adjustment. B and M3 on this panel use archived predictions. I did not refit or resample intervals. In energy, Feng's prediction function receives the references and the predictor without the ATP target of the test group. The slope that uses whole Feng is applied later in another study. Wögenstein and Xue have separate exits.
- There is no autonomous adjustment with access to new responses reserved in the revised scope. Historical aggregates are public and well known. Separation by function and partition does not guarantee confidentiality of future entries. Before enabling adjustment with unpublished, separate storage and access from the evaluator and adjuster. Chen Light is still blocked. Scott doesn't replace him.
- It keeps the signal constant by construction. In C rivals have the same trajectory as the marker and the maximum error per pair, including rounding, is 0.021 a.u., below the 0.04 threshold. Therefore, the inability to distinguish them is programmed. With zero increase, rivals themselves coincide. These exits serve to verify the reasoning of the simulator. Empirical intervals describe virtual replicas.
- In the first version inspected, ask `until=0` after the completion of the same identity returned the execution previously completed. There was also a risk of incorrect identification if the disk code changed with the server in memory. Both problems were corrected and re-referred below.
- The audit focused on the local code and derivatives. There was no new collection of primary sources, prospective blind test or validation in humans. Ranking uses judgment weights and does not estimate therapeutic benefit.


## Check after corrections

**G8 · PASS with the scientific limitations above.** In the final edition examined, the SHA-256 by the same method for the 16 Python files was `a684531b1284ee085cbfeff401229239226d0f4d2cdd2c5542851b890f895ae4`. I've re-executed `python -m retina_lab verify` and `python -m unittest discover -s tests/lab -v`. Hashes A/B/C were identical to the references. The 30 tests have passed, including `test_no_future_readout_or_stale_code`. The browser assay at Chromium also passed in 1440 and 390 pixels.

- **Virtual stop fixed.** In all three protocols, I confirmed in temporary storage that a new stop at τ = 0 after τ = 4 is refused. The initial pause, resumption and replay kept the expected results.
- **Provenence corrected.** The engine compares the hashes on disk to the loaded edition. The regression test simulates the mismatch and confirms the freezing block of a simulation and the reanalysis until the process is restarted.
