# Report M1: binary rod veto against a graded score with an ambient margin

Protocol `CONE-M1/1`, locked before this work in [PROTOCOL.md](PROTOCOL.md). Research use only. `clinical_n = 0`.

## Result in short

- **F1, synthetic.** All 11 locked criteria passed. In the `base` scenario the binary veto kept 11% of the clean cones in WT and 39% in RP. M1 kept 100% and 100%. Under the veto, no simulated cohort in any scenario kept 20 cones in every animal, so *Gnat2* could not be compared at all. The older vote rule kept 80% and 94% with full coverage, and it estimated $S$ equally well. In the `inner_cone` scenario M1 failed: 44% and 48% of its cones were false. The simulation contains the problem that M1 was built to solve. It tests the logic and the code, not the biology.
- **F2, recorded aggregates.** The D03 record is compatible with ambient RNA as the cause of the cone loss. It cannot prove it, and it shows the loss in both genotypes.
- **New public data.** BLOCKED for lack of an eligible cohort. The GEO design records of the four candidates were read, and none is eligible. No count was opened. No outcome was tested in a real animal. H1, H2 and H3 have no verdict on real data.

M1 was tested on synthetic data only (F1). It is not validated for real retina.

## 1. Comparison on the sealed benchmark (F1)

Synthetic retinas, 13 scenarios, 10 replicates, 5 animals in each arm. Sealed entropy 582917, first run after the lock commit was pushed. Values are means over replicates. Recall is the share of clean cones kept, among those that pass quality control. The count bias is $\log_2(\text{recall}_{RP}/\text{recall}_{WT})$, and 0 means no bias. The table shows the signed mean over the replicates in which both recalls are above zero. A cohort has coverage when every animal keeps 20 or more cones.

- `veto`: the binary veto of the D03-E1 stress test. One molecule of *Nrl*, *Nr2e3* or *Gngt1* rejects the cone.
- `votes`: the D03 vote rule. A barcode needs 2 cone votes and fewer than 2 rod votes.
- `M1`: this protocol, as it calls cones before any gate.

| Scenario | Method | Recall WT / RP | False cones WT / RP | Mixed doublets WT / RP | Count bias | Cohorts with coverage | Error of S |
|---|---|---:|---:|---:|---:|---:|---:|
| `base` | veto | 0.11 / 0.39 | 0.02 / 0.05 | 0.03 / 0.07 | +1.94 | 0 of 10 | none |
| `base` | votes | 0.80 / 0.94 | 0.04 / 0.05 | 0.05 / 0.08 | +0.24 | 10 of 10 | +0.01 |
| `base` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.07 | +0.00 | 10 of 10 | +0.02 |
| `null` | veto | 0.10 / 0.41 | 0.03 / 0.06 | 0.02 / 0.06 | +2.12 | 0 of 10 | none |
| `null` | votes | 0.80 / 0.94 | 0.03 / 0.06 | 0.05 / 0.08 | +0.24 | 10 of 10 | −0.03 |
| `null` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.07 | +0.00 | 10 of 10 | −0.02 |
| `acute` | veto | 0.30 / 0.07 | 0.01 / 0.15 | 0.03 / 0.05 | −2.24 | 0 of 10 | none |
| `acute` | votes | 0.91 / 0.74 | 0.02 / 0.21 | 0.05 / 0.06 | −0.31 | 10 of 10 | +0.01 |
| `acute` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.07 | −0.01 | 10 of 10 | +0.03 |
| `marker` | veto | 0.11 / 0.40 | 0.03 / 0.02 | 0.03 / 0.07 | +1.92 | 0 of 10 | none |
| `marker` | votes | 0.79 / 0.93 | 0.03 / 0.03 | 0.05 / 0.08 | +0.24 | 10 of 10 | −0.00 |
| `marker` | M1 | 1.00 / 0.99 | 0.00 / 0.00 | 0.04 / 0.05 | −0.00 | 10 of 10 | +0.00 |
| `opsin` | veto | 0.11 / 0.39 | 0.04 / 0.01 | 0.03 / 0.07 | +1.93 | 0 of 10 | none |
| `opsin` | votes | 0.80 / 0.92 | 0.04 / 0.02 | 0.05 / 0.08 | +0.20 | 10 of 10 | −0.03 |
| `opsin` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.06 | +0.00 | 10 of 10 | −0.01 |
| `depth_soup` | veto | 0.07 / 0.37 | 0.03 / 0.05 | 0.01 / 0.02 | +2.61 | 0 of 10 | none |
| `depth_soup` | votes | 0.70 / 0.92 | 0.06 / 0.07 | 0.04 / 0.07 | +0.41 | 10 of 10 | −0.02 |
| `depth_soup` | M1 | 0.99 / 1.00 | 0.00 / 0.00 | 0.03 / 0.07 | +0.01 | 10 of 10 | −0.00 |
| `rho_model` | veto | 0.11 / 0.39 | 0.01 / 0.05 | 0.04 / 0.07 | +1.96 | 0 of 10 | none |
| `rho_model` | votes | 0.80 / 0.94 | 0.04 / 0.05 | 0.05 / 0.08 | +0.24 | 10 of 10 | −0.05 |
| `rho_model` | M1 | 0.99 / 1.00 | 0.00 / 0.00 | 0.04 / 0.07 | +0.01 | 10 of 10 | −0.04 |
| `shallow` | veto | 0.10 / 0.40 | 0.01 / 0.03 | 0.03 / 0.05 | +2.06 | 0 of 10 | none |
| `shallow` | votes | 0.80 / 0.93 | 0.03 / 0.04 | 0.05 / 0.08 | +0.23 | 10 of 10 | +0.07 |
| `shallow` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.06 | −0.00 | 10 of 10 | +0.06 |
| `doublets` | veto | 0.11 / 0.39 | 0.04 / 0.05 | 0.06 / 0.15 | +2.03 | 0 of 10 | none |
| `doublets` | votes | 0.80 / 0.94 | 0.04 / 0.05 | 0.13 / 0.17 | +0.25 | 10 of 10 | −0.03 |
| `doublets` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.11 / 0.17 | +0.00 | 10 of 10 | −0.01 |
| `overload` | veto | 0.00 / 0.00 | 0.00 / 0.02 | 0.00 / 0.00 | none | 0 of 10 | none |
| `overload` | votes | 0.21 / 0.30 | 0.27 / 0.61 | 0.05 / 0.03 | +0.60 | 5 of 10 | −0.00 |
| `overload` | M1 | 0.83 / 0.87 | 0.01 / 0.00 | 0.05 / 0.07 | +0.07 | 10 of 10 | −0.04 |
| `intrinsic` | veto | 0.11 / 0.02 | 0.03 / 0.49 | 0.03 / 0.03 | −2.54 | 0 of 10 | none |
| `intrinsic` | votes | 0.80 / 0.64 | 0.04 / 0.07 | 0.05 / 0.07 | −0.33 | 10 of 10 | +0.07 |
| `intrinsic` | M1 | 1.00 / 0.92 | 0.00 / 0.00 | 0.04 / 0.05 | −0.11 | 10 of 10 | +0.07 |
| `rod_marker_loss` | veto | 0.11 / 0.78 | 0.01 / 0.05 | 0.02 / 0.06 | +2.98 | 0 of 10 | none |
| `rod_marker_loss` | votes | 0.81 / 0.99 | 0.03 / 0.06 | 0.05 / 0.09 | +0.30 | 10 of 10 | −0.01 |
| `rod_marker_loss` | M1 | 1.00 / 1.00 | 0.00 / 0.00 | 0.04 / 0.10 | +0.00 | 10 of 10 | −0.01 |
| `inner_cone` | veto | 0.11 / 0.41 | 0.15 / 0.22 | 0.03 / 0.05 | +2.00 | 0 of 10 | none |
| `inner_cone` | votes | 0.80 / 0.95 | 0.18 / 0.25 | 0.04 / 0.06 | +0.25 | 10 of 10 | +0.05 |
| `inner_cone` | M1 | 1.00 / 1.00 | 0.44 / 0.48 | 0.04 / 0.04 | +0.00 | 10 of 10 | +0.03 |

### Verdict of the full protocol in each scenario

| Scenario | Protocol verdict | Reasons | H1 | H2 | Estimated doublets WT / RP |
|---|---|---|---|---|---:|
| `base` | INDETERMINATE 2, PASS 8 | none | PASS 10 | PASS 10 | 0.04 / 0.07 |
| `null` | REFUTED 10 | none | PASS 10 | PASS 10 | 0.04 / 0.07 |
| `acute` | INDETERMINATE 1, PASS 9 | none | PASS 10 | PASS 10 | 0.04 / 0.08 |
| `marker` | INDETERMINATE 1, PASS 9 | none | PASS 10 | PASS 10 | 0.04 / 0.09 |
| `opsin` | INDETERMINATE 1, PASS 9 | none | PASS 10 | PASS 10 | 0.04 / 0.08 |
| `depth_soup` | INDETERMINATE 1, PASS 9 | none | PASS 10 | PASS 10 | 0.05 / 0.07 |
| `rho_model` | PASS 10 | none | PASS 10 | PASS 10 | 0.05 / 0.08 |
| `shallow` | INDETERMINATE 2, PASS 8 | none | PASS 10 | PASS 10 | 0.04 / 0.08 |
| `doublets` | INDETERMINATE 2, PASS 8 | DOUBLETS 2 | PASS 10 | PASS 10 | 0.11 / 0.17 |
| `overload` | INDETERMINATE 10 | AMBIENT_OVERLOAD 10, DOUBLETS 10 | PASS 10 | PASS 10 | 0.18 / 0.40 |
| `intrinsic` | INDETERMINATE 10 | AMBIENT_MODEL_REFUTED 10, DOUBLETS 8, IDENTIFICATION_UNSTABLE 3 | INDETERMINATE 3, PASS 7 | REFUTED 10 | 0.04 / 0.25 |
| `rod_marker_loss` | INDETERMINATE 10 | DOUBLETS 10 | PASS 10 | INDETERMINATE 4, PASS 6 | 0.04 / 22.43 |
| `inner_cone` | INDETERMINATE 10 | CALIBRATION_FAILED 10, DOUBLETS 10, IDENTIFICATION_UNSTABLE 10 | INDETERMINATE 10 | PASS 10 | 0.56 / 1.65 |

### Locked acceptance criteria

| Locked criterion | Result |
|---|---|
| `complete` | PASS |
| `recall` | PASS |
| `false_cones` | PASS |
| `mixed_doublets` | PASS |
| `count_bias` | PASS |
| `S_error` | PASS |
| `less_count_bias_than_legacy` | PASS |
| `no_false_pass` | PASS |
| `H2_pass` | PASS |
| `H3_pass` | PASS |
| `H2_refuted` | PASS |

How to read this:

- **The veto is biased in both directions.** When RP has less ambient RNA (`base`), it loses a larger share of the WT cones. When RP has more (`acute`), it loses a larger share of the RP cones. These loads are inputs of the simulation. The formula $e^{-\lambda a_V}$ predicted a survival of 0.09 / 0.41 in `base`, near the simulated recall. The recall also needs two cone votes.
- **Against the vote rule, the gain of M1 is smaller.** `votes` keeps coverage in every core scenario. Its count bias is between 0.2 and 0.4 in absolute value. In `acute` it also calls 21% false cones in RP, and M1 calls none to two decimals.
- **M1 does not estimate $S$ better than `votes`.** The errors are the same size. The gain is in cone recovery, count bias and false calls, except in `inner_cone`, where M1 has the most false calls.
- **The H3 criterion passed at its limit.** 8 of 10 `base` cohorts ended in PASS, and the limit was 8. The simulated effect was $S = -0.9$, with 5 animals in each arm. Over the seven core scenarios with this effect, 8 of 70 cohorts ended INDETERMINATE.

## 2. Recorded aggregates of GSE183206 (F2, post hoc)

This section uses only numbers that the repository already published ([D03-E1](../discovery/SELECTIVITY.md), [Cycle 3](../discovery/cycle3/SINGLECELL.md)). No count was reopened.

| | WT | rd10 |
|---|---:|---:|
| Primary cones | 167 | 570 |
| Cones after the binary veto | 0 | 7 |
| Veto molecules in each cone that would explain the loss, if Poisson | at least 4.03 | 4.40 |

The rd10 value is $-\ln(7/570)$. The WT value is the lower limit of a one-sided 95% interval for 0 survivors in 167. It treats barcodes from 2 animals as independent, so it is descriptive only. *Gngt1* was detected in 167 of 167 WT cones and in 561 of 570 rd10 cones.

What this supports: under the Poisson formula, a mean of about four ambient molecules of the three veto genes in each droplet would erase almost every cone. The record did not measure this load.

What it does not support: a loss that is specific to degeneration. **The veto erased the WT cones as well**, so the record does not show a difference between genotypes. It has 2 animals in each arm. The original record says that the loss could also come from co-expression or doublets. The dependence on genotype follows from the formula, and the simulation assumes it. It was not observed in these data.

M1 cannot run on this record. It needs empty droplets, and only filtered aggregates are public here.

## 3. Negative results and limitations

From the benchmark:

- **`inner_cone` defeats M1.** When inner neurons express cone markers, 44% of the called cones in WT and 48% in RP are false. That is worse than both older rules. Only the gates prevent a verdict.
- **`rod_marker_loss` stops a good run.** M1 recall is 1.00 with no false cones, and 10% of the RP calls are mixed doublets. But the doublet estimate rises to 22.4 because rods are no longer recognised. The protocol abstains in 10 of 10 cohorts. A model with strong loss of rod identity can end INDETERMINATE for this reason alone.
- **Doublets with cells that are not rods stay in the pool.** In `doublets`, 11% of the WT cones and 17% of the RP cones are mixed. The gate stopped only 2 of 10 cohorts.
- **Mixed doublets differ between the arms.** Even in `base` they are 4% in WT and 7% in RP, so a small contamination that depends on genotype remains. In WT, M1 keeps a larger share of mixed doublets than the veto in 13 of 13 scenarios.
- **Intrinsic rod RNA costs RP cones.** In `intrinsic`, M1 recall is 0.92 in RP and 1.00 in WT, a count bias of −0.11. The gates stopped all 10 cohorts.
- **Recall near 1.00 is an idealisation.** All simulated cones of one type share one expression profile. Real cones vary, and real recall will be lower.

From the design:

- The firewall removes numerical circularity only. Identity genes and outcome genes share biology.
- A shift between M and S cones could produce $S$ without a change inside any cone. This protocol does not test it.
- The method was designed after D03 was known. H1 and H3 are not blind.
- One mouse panel is used. Human retina needs a new protocol, because the opsin genes and the ambient profile differ.
- M1 needs unfiltered matrices, and many deposits do not have them.
- M1 estimates one ambient load for each library. It does not remove ambient RNA cell by cell, and it was not compared with SoupX, CellBender or DecontX.

From the process:

- The first sealed entropy was discarded before the lock, because a unit test had touched it ([PROTOCOL.md](PROTOCOL.md), section 11).
- That same phase found a leak: the choice of empty droplets used the outcome genes. It was fixed before the lock.

## 4. Blocked

| Item | State | Cause |
|---|---|---|
| Test of H1, H2 and H3 in a new cohort | BLOCKED | no eligible cohort is known. The four candidates are not eligible (below). The registered GEO search was not run, because its interface is on another NCBI host that the network policy refuses |
| M1 on GSE183206 | BLOCKED | no unfiltered matrix was found, and the public reads were not reprocessed. A run would be post hoc |
| Gates G4 and G6 of Cycle 4 | BLOCKED | unchanged by this work |

### The four named candidates

The first attempt to read the GEO records failed, because the network policy refused the host ([exact errors](../../manifests/cone_m1/access.json)). The owner then allowed `ftp.ncbi.nlm.nih.gov`, and the design fields were read. This happened after the lock and after the sealed benchmark ([reading](../../manifests/cone_m1/screen.json)).

| Accession | Design in the GEO record | Eligible |
|---|---|---|
| GSE161622 | 17 samples of FACS sorted cones, rd1 at P21 and Rho-/- at P90, Txnip or control vector | no: no wild-type arm, no droplets |
| GSE97534 | 39 samples of purified healthy cones, P0 to P12 | no: no degeneration, no droplets |
| GSE254669 | 254 samples marked as single cell, labelled cones, retina and pigment epithelium of *Mct8* and *Tshr* mutants | no: not an RP model |
| GSE186612 | 5 samples of CAR+ cells, one strain at P30, center against periphery | no: no wild-type arm, no droplets |

**Correction.** The locked protocol says that GSE254669 is "not described as single cell". The record marks its libraries as single cell. The decision does not change, and the locked text stays as it was. That no series uses droplets is inferred from the sample tables, with one sample for each sorted pool or cell.

The sorted cones of these series could serve as an independent reference for cone identity genes, under a separate protocol.

## 5. Reproduction

Use the environment of `ENGLISH_EDITION.md` in the repository root. All commands run from that root.

```sh
python3 -m unittest discover -s tests/cone_m1
python3 -m retina_cone_m1 verify
python3 -m retina_cone_m1 screen GSE161622 GSE97534 GSE254669 GSE186612
python3 -m retina_cone_m1 fetch <accession> <BioProject> <new directory outside the repository>
python3 -m retina_cone_m1 run <cohort sheet>
```

`verify` checks the lock and replays the whole sealed benchmark. `screen` reads design fields only. `fetch` refuses exposed cohorts, the four ineligible candidates and any target inside the repository. `run` needs a cohort sheet beside the files:

```json
{"accession": "GSE...", "aliases": ["PRJNA..."], "disease_genes": ["..."],
 "libraries": [{"animal": "m1", "arm": "WT", "filtered": "m1/filtered", "unfiltered": "m1/raw"}],
 "sha256": {"m1/raw/matrix.mtx.gz": "..."}}
```

The sheet joins libraries to animals and names the BioProject of the series, so that an excluded project cannot enter under another name. Both come from the sample table, and a person must check them.

## 6. What was not checked

- No real count matrix was read by this code. The readers were tested on synthetic 10x files.
- Only design fields of the four GEO records were read. The registered search for other cohorts was not run.
- The simulator was written by the authors of the method. An independent simulator could disagree.
