# Cycle 5 stress battery: development runs

Grade F1. Seeded simulation, `clinical_n = 0`. These are **development** runs of `C5-STRESS/1` on seeds 11 and 12,
five replicates per scenario and seed. The sealed seed 20261231 was **not** run and no sealed specification was written.
A reading on simulated libraries tests the design of a method. It is not a measure of its performance on real retinas.

Source records: `manifests/cycle5/stress/development/seed_11/` and `seed_12/` (`spec.json`, `results.json`).
Every count below is the sum of `scenarios.<name>.summary.<family>.readings` over the two result files.

| Seed | Specification sha256 | M1 code | Sealed |
|---|---|---|---|
| 11 | `d8e010c93efe424d654944ae89724520032f2704345c8fc0252e0530101e563f` | PR #21 head `ecb75d876bb203de792184f12d3e5ede2722ebdc` | False |
| 12 | `185a9e4b0823ddb92fb08ac40e0266957fc27c64d74df6372f8072b01b82022a` | PR #21 head `ecb75d876bb203de792184f12d3e5ede2722ebdc` | False |

Code hashed in both specifications (`code_sha256`):

- `controls.py` `d314a0f6f83d3476efec8162c4aba5614cae9a83631d9953c847a5528749a558`
- `methods.py` `191c215267e6dfd0254c74cf1c5ff22576f70ea71e538ec89f65c8ac23fc0a85`
- `permutation.py` `8c4fbc78f92d38298ca512198fba4544ed823f876c3e292dda5f1bd29ec0ad62`
- `simulate.py` `a4374aaa10d53e813dfdd0ee69e60d93ce4f8eb8c77c47dca0a63725b329b994`
- `states.py` `2943ec32104c7d93e77bbd68763bd2a0e4243089623559c1ba5fcf4349ddb7ed`

## Readings by method family, 10 replicates per cell

`oracle` uses the true cone labels. `votes` and `veto` call cones from identity markers. `g6` is the registered
evaluator `retina_discovery/c4_g6_external.py` given clean counts, which is its best case. `m1` is the method of PR #21.

| Scenario | Ideal | oracle | votes | veto | g6 | m1 |
|---|---|---|---|---|---|---|
| `S00_null` | NO_DEFICIT | none 10 | none 10 | abstain 10 | none 8, indet 2 | none 10 |
| `S01_uniform_deficit` | INTRINSIC | most 7, bounded 3 | most 7, bounded 3 | abstain 10 | pass 8, indet 2 | pass 10 |
| `S02_latent_mixture` | COMPOSITION | bounded 10 | bounded 9, most 1 | abstain 10 | pass 8, indet 2 | pass 10 |
| `S03_new_state` | INTRINSIC | most 10 | most 10 | abstain 10 | pass 6, indet 4 | pass 10 |
| `S04_marker_repression` | NO_DEFICIT | none 10 | none 10 | abstain 10 | abstain 10 | indet 10 |
| `S05_hidden_deficit` | INTRINSIC | most 10 | indet 10 | abstain 10 | indet 10 | none 10 |
| `S06_opsin_subtypes` | COMPOSITION | bounded 6, indet 4 | indet 6, bounded 4 | abstain 10 | indet 10 | pass 6, indet 4 |
| `S07_fragile_cones` | NO_DEFICIT | none 10 | none 10 | abstain 10 | none 8, indet 2 | none 10 |
| `S08_fragile_state` | INTRINSIC | indet 9, bounded 1 | indet 7, bounded 3 | abstain 10 | indet 8, pass 2 | indet 8, pass 2 |
| `S09_loss_hidden` | NO_DEFICIT | none 10 | none 10 | abstain 10 | none 7, indet 3 | none 10 |
| `S10_ambient_depth` | NO_DEFICIT | none 10 | none 10 | abstain 10 | none 7, indet 3 | none 10 |
| `S11_global_suppression` | GLOBAL | none 10 | none 10 | abstain 10 | none 8, indet 2 | none 10 |
| `S12_few_cones` | ABSTAIN | abstain 10 | abstain 10 | abstain 10 | abstain 10 | indet 10 |
| `S13_two_animals` | ABSTAIN | abstain 10 | abstain 10 | abstain 10 | abstain 10 | abstain 10 |
| `S14_no_empties` | INTRINSIC | bounded 6, most 4 | bounded 6, most 4 | abstain 10 | pass 6, indet 4 | abstain 10 |
| `S15_doublets` | NO_DEFICIT | none 10 | none 10 | abstain 10 | none 8, indet 2 | none 10 |

Legend: **abstain** = `ABSTAIN`; **bounded** = `DEFICIT_SELECTION_BOUNDED`; **most** = `DEFICIT_SELECTION_NEEDS_MOST_CONES`; **pass** = `DEFICIT_UNATTRIBUTED_BY_DESIGN`; **indet** = `INDETERMINATE`; **none** = `NO_DEFICIT`.
For `g6` and `m1`, **pass** means the method returned its own passing token (`REPLICATED_SELECTIVITY`, `PASS`), which says a pooled deficit was found and does not say where it comes from.

## Selection bound against the simulated truth

The bound is the smallest share of control-like cones that must be missing for selection alone to reproduce the diseased arm (`retina_cycle5/states.py`). Truth is `truth.selection_loss`.

| Scenario | True cost | Family | Mean bound, seed 11 | Mean bound, seed 12 | Replicates above truth |
|---|---:|---|---:|---:|---:|
| `S00_null` | 0.000 | oracle | 0.000 | 0.005 | 1 |
| `S00_null` | 0.000 | votes | 0.000 | 0.000 | 0 |
| `S01_uniform_deficit` | 1.000 | oracle | 0.810 | 0.836 | 0 |
| `S01_uniform_deficit` | 1.000 | votes | 0.817 | 0.890 | 0 |
| `S02_latent_mixture` | 0.750 | oracle | 0.619 | 0.632 | 0 |
| `S02_latent_mixture` | 0.750 | votes | 0.603 | 0.636 | 1 |
| `S03_new_state` | 1.000 | oracle | 0.955 | 0.944 | 0 |
| `S03_new_state` | 1.000 | votes | 0.952 | 0.941 | 0 |
| `S04_marker_repression` | 0.000 | oracle | 0.004 | 0.006 | 1 |
| `S04_marker_repression` | 0.000 | votes | 0.000 | 0.007 | 0 |
| `S05_hidden_deficit` | 1.000 | oracle | 0.933 | 0.904 | 0 |
| `S05_hidden_deficit` | 1.000 | votes | 0.442 | 0.379 | 0 |
| `S06_opsin_subtypes` | 0.571 | oracle | 0.335 | 0.350 | 0 |
| `S06_opsin_subtypes` | 0.571 | votes | 0.296 | 0.317 | 0 |
| `S07_fragile_cones` | 0.000 | oracle | 0.013 | 0.000 | 1 |
| `S07_fragile_cones` | 0.000 | votes | 0.000 | 0.000 | 0 |
| `S08_fragile_state` | 1.000 | oracle | 0.639 | 0.590 | 0 |
| `S08_fragile_state` | 1.000 | votes | 0.614 | 0.490 | 0 |
| `S09_loss_hidden` | 0.000 | oracle | 0.000 | 0.000 | 0 |
| `S09_loss_hidden` | 0.000 | votes | 0.000 | 0.000 | 0 |
| `S10_ambient_depth` | 0.000 | oracle | 0.000 | 0.000 | 0 |
| `S10_ambient_depth` | 0.000 | votes | 0.000 | 0.000 | 0 |
| `S11_global_suppression` | 0.000 | oracle | 0.000 | 0.004 | 1 |
| `S11_global_suppression` | 0.000 | votes | 0.000 | 0.000 | 0 |
| `S14_no_empties` | 1.000 | oracle | 0.804 | 0.836 | 0 |
| `S14_no_empties` | 1.000 | votes | 0.776 | 0.819 | 0 |
| `S15_doublets` | 0.000 | oracle | 0.000 | 0.000 | 0 |
| `S15_doublets` | 0.000 | votes | 0.000 | 0.000 | 0 |

## Predictions written before the runs

| Id | Seed 11 | Seed 12 | Prediction |
|---|---|---|---|
| HB1 | HELD | HELD | On the hidden mixture (S02) the registered G6 evaluator never raises its composition rival and returns its pass token in at least 3 of 5 replicates. |
| HB2 | HELD | HELD | On the hidden mixture (S02) the cone method returns PASS in at least 3 of 5 replicates. |
| HB3 | FAILED | FAILED | The selection bound never exceeds the true cost of selection by more than 0.02 in the hidden mixture (S02) or the opsin shift (S06), with true cones or with marker votes, and never reads either as needing most cones missing. It reads the uniform deficit (S01) and the new state (S03) that way in at least 4 of 5 replicates with true cones. |
| HB4 | HELD | HELD | On the shift between opsin subtypes (S06) the G6 evaluator raises its composition rival in at least 4 of 5 replicates and never returns its pass token. |
| HB5 | HELD | HELD | When the low-Gnat2 state also loses its identity markers (S05), marker votes give a pooled shift at least 0.4 log2 units closer to zero than the true tissue shift, in at least 4 of 5 replicates. |
| HB6 | HELD | HELD | A coordinated halving of the three cone genes (S11) is reported as a deficit by no pooled estimate, while the Gnat2 share of all UMIs falls by at least 0.5 log2 units with true cones in every replicate. |
| HB7 | HELD | HELD | With about eight cones per animal (S12) or two animals per arm (S13), no family returns a deficit or a refutation. |
| HB8 | HELD | HELD | The rod-vote veto keeps fewer than a quarter of the wild-type cones in every replicate of every scenario whose wild-type ambient load is the base one. |
| HB9 | HELD | HELD | Neither fragile cones (S07) nor an equal loss of every class (S09) is reported as a deficit by any family, and the pooled estimate of S09 with true cones stays within 0.15 of that of S00. |
| HB10 | HELD | HELD | With shallower diseased libraries and more ambient RNA (S10), the pooled ratio with marker votes stays within 0.25 of zero and the Gnat2 share of all UMIs falls by at least 0.25 log2 units, each in at least 4 of 5 replicates. |
| HB11 | HELD | HELD | Without empty droplets (S14) the cone method never returns PASS or REFUTED. |
| HB12 | HELD | HELD | Repressed identity markers with unchanged outcomes (S04) raise the marker flag and the cone-to-other flag with marker votes in every replicate, and no family reports a deficit. |
