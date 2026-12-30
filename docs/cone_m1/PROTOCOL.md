# Protocol M1: cone identification under rod ambient RNA

Identifier `CONE-M1/1`. Written on 30 December 2026 from main commit `2a364223836d8b9d3fbda00ae8fb710d6d88ee02`. Research use only. `clinical_n = 0`.

This file was committed before the implementation, before the sealed benchmark and before any new cohort was opened. Draft code existed, and it was used on synthetic data to set the thresholds (section 11). This commit was pushed to GitHub before the sealed run. No other independent timestamp exists.

This text decides the rules. The machine copy, [protocol.json](../../manifests/cone_m1/protocol.json), decides the numbers. The code decides nothing. If the code differs from this text, the code is wrong. The hashes are in [protocol.sha256](../../manifests/cone_m1/protocol.sha256). After this commit nothing here changes. A later change needs a new identifier, and this version stays.

## 1. The problem

A post hoc stress test of the D03 study, D03-E1, rejected a cone when it held even one molecule of *Nrl*, *Nr2e3* or *Gngt1*. It left 0 wild-type cones and 7 rd10 cones, from 167 and 570 ([record](../discovery/SELECTIVITY.md)). The record cannot tell whether the rod molecules came from background RNA, co-expression or doublets.

This protocol studies one of these explanations. Rods release RNA during dissociation, and that RNA can enter every droplet. If ambient RNA is the source, let a droplet receive $\lambda$ ambient molecules, and let $a_V$ be the share of the three veto genes in the ambient profile. If the ambient count is Poisson, a cone without rod RNA of its own survives the veto with probability

$$P(\text{survive}) = e^{-\lambda a_V}$$

Rod death can change both $\lambda$ and $a_V$. The veto would then lose a different fraction of cones in each genotype. A loss that depends on genotype is a bias, and more cells do not remove it. H2 tests whether the explanation holds.

M1 replaces the question "is there any rod molecule?" with "is there more rod RNA than the droplet's ambient load explains, relative to its cone RNA?".

## 2. What this protocol does not do

- It does not replace, activate or relax gates G4 and G6 of [Cycle 4](../discovery/CYCLE4_PREREG.md). Both stay BLOCKED. A PASS here is not a PASS there.
- It gives no diagnosis, prognosis or treatment advice.
- It uses no unpublished or third-party private data.
- A benchmark result is F1. A run on any public cohort is F2, because others collected the data. A lock makes a run confirmatory. It does not make it prospective, so F3 and F4 stay blocked.

## 3. Outcome firewall

The outcome genes are *Gnat2*, *Cnga3* and *Pde6c*. Their rod counterparts are *Gnat1*, *Cnga1* and *Pde6a*. All six rows are deleted from the matrix before depth, quality control, the choice of empty droplets, the ambient profile and every score are computed. The limits of 10 to 100 UMIs and of 500 UMIs do not count these genes. The classifier receives an object that does not contain them.

The outcome counts are read only by the pooling step. That step needs calls that are already frozen and hashed with SHA-256. This includes the calls of the sensitivity analyses.

One path stays outside our control. The depositor's filtered matrix comes from a cell calling step that usually counts all genes, the outcome genes included. Their share of the UMIs of a cell is small, but it is not zero.

The firewall removes numerical circularity. It does not remove shared biology. The identity genes and the outcome genes belong to the same cell type and can share regulators. A disease that shuts down the whole cone programme can move both.

## 4. Method

### 4.1 Panels

| Panel | Genes |
|---|---|
| Cone, six features | *Arr3*; *Opn1mw* or *Opn1sw*; *Gngt2*; *Pde6h*; *Rxrg*; *Cngb3* |
| Rod | *Rho*, *Gngt1*, *Nrl*, *Nr2e3*, *Cngb1*, *Slc24a1* |
| Half panel A | *Arr3*; opsins |
| Half panel B | *Gngt2*; *Pde6h*; *Rxrg*; *Cngb3* |

A gene that is mutated in the disease model is dropped from its panel in both arms. It is not replaced. At least four rod genes and two cone features must remain.

### 4.2 Ambient RNA

1. The ambient profile comes from uncalled barcodes with 10 to 100 UMIs. A library needs at least 100 such barcodes and 3,000 pooled UMIs. There is no proxy: without empty droplets the library is BLOCKED.
2. The load $\lambda$ comes from barcodes that are neither rods nor cone candidates. These barcodes pass quality control, have a rod share below half of the ambient rod share, and show fewer than 2 of the 6 cone features. In them, rod RNA is taken as ambient. $\lambda$ is their median rod panel count divided by the rod share of the ambient profile. If the median is below 3, the share of zero counts gives the Poisson mean instead. At least 50 such barcodes are needed.
3. If the rod share of the ambient profile is below 0.005, the load cannot be measured and the library is flagged LOW_ROD_AMBIENT.
4. If $\lambda$ exceeds 0.35 of the median depth, the library is flagged AMBIENT_OVERLOAD.

### 4.3 Score and margin

For panel $P$ with count $n_P$, ambient share $a_P$ and depth $N$:

$$x_P = \frac{\max(n_P - \lambda a_P,\ 0)}{\max(N - \lambda,\ 100)}$$

The cone score $c$ is $x_{cone}$ in units of the median wild-type cone. The rod content $r$ is $x_{rod}$ in units of the median wild-type rod. The anti-rod margin is

$$m = \log_2\frac{c + 0.05}{r + 0.05}$$

| Call | Rule |
|---|---|
| cone | passes quality control, at least 2 cone features detected, $c$ and $m$ reach their thresholds |
| mixed | the same, but $m$ is below its threshold |
| rod | not cone-positive, $r \ge 0.5$ |
| other | everything else |

### 4.4 Calibration in wild type only

The code refuses to calibrate if any animal is not in the WT arm.

- **Score threshold.** In each WT library, take the 99th percentile of $c$ among barcodes with $r \ge 0.5$. The threshold is the median over the WT libraries. The floor is 0.2.
- **Margin threshold.** In each WT library, each cone seed is paired with 5 rods by barcode order, without sampling. The $c$ and $r$ of a pair are averaged with $\max(N - \lambda,\ 100)$ of each cell as its weight. Take the 90th percentile of $m$ among these constructed doublets. The threshold is the median over the WT libraries. The floor is 1.0.
- **Seeds.** WT barcodes with 2 or more cone features, 5 or more cone UMIs above ambient, and $r < 0.25$. At least 20 for each WT library. Each WT library also needs 200 rods.
- **Cross-fitting.** A WT animal is scored with thresholds fitted to the other WT animals. An RP animal is scored with thresholds fitted to all WT animals. An animal with two libraries weighs twice in these medians.

No threshold is a function of an RP animal or of an outcome gene. The load and the ambient profile of each library are measured in that library, RP included. They are nuisance values, not thresholds.

## 5. Unit of analysis

The animal is the unit. Counts of cells and libraries are summed within an animal. Intervals are two-sided 95% t intervals over animals, and Welch intervals between arms. A cell, a barcode or a library is never a replicate.

## 6. Contamination metrics

Every run reports, for each animal:

1. barcodes, quality control failures, and rod, mixed, cone and other calls;
2. ambient UMIs per droplet, and the ambient share of the cone pool;
3. predicted survival of the binary veto, $e^{-\lambda a_V}$;
4. the estimated doublet fraction of the cone pool, $D$;
5. seed retention and leak of constructed doublets, for the calibration.

Let $L$ be the leak, and let the letters below be call counts of the animal. *Other* leaves out the barcodes that failed quality control.

$$D = \frac{\text{mixed}}{1 - L}\cdot\frac{L + \text{other}/\max(\text{rod}, 1)}{\text{cone}}$$

Mixed barcodes show the rod and cone doublets that were caught. The leak adds those that were missed. The ratio of other cells to rods extends the count to doublets of a cone and a cell that is not a rod, which the rod panel cannot see. $D$ is an estimate. It assumes that cones pair with rods and with other cells in proportion to their numbers.

## 7. Hypotheses

The verdict tokens are PASS, REFUTED, INDETERMINATE and BLOCKED. In Portuguese: PASS, REFUTADO, INDETERMINADO, BLOQUEADO.

### H1. The veto loses reference cones and M1 keeps them

Reference cones are the barcodes that both half panels call a cone. Each half panel is calibrated on its own. The gain is the M1 retention minus the veto retention among reference cones, for each WT animal.

- PASS: the lower limit of the mean gain is 0.30 or more.
- REFUTED: the upper limit is below 0.30.
- INDETERMINATE: anything else, or the half panels are not reliable (section 8).

What H1 can and cannot show:

- The M1 retention in this set is high by construction, because the full panel contains both halves. The part that can fail is the veto's loss.
- The half panels share the rod panel, the load and the margin. They are disjoint in cone genes only. A doublet that passes both counts as a reference cone.
- H1 is not blind. D03-E1 already showed 0 of 167 WT cones after the veto.
- The limit of 0.30 is a convention for a loss that matters. It has no biological source.

### H2. The rod molecules in cones are ambient

For each animal, compare the veto gene UMIs seen in M1 cones with the number that $\lambda a_V$ predicts. The load comes from other cells (section 4.2).

- PASS: in both arms the 95% interval of $\log_2(\text{seen}/\text{expected})$ lies within −1 and 1.
- REFUTED: in either arm the interval lies wholly outside.
- INDETERMINATE: anything else.

M1 rejects cones with high rod content, so the seen count is capped. H2 can miss a small intrinsic expression. The factor of two is a convention for the error of the load estimate.

### H3. *Gnat2* falls more than its cone partners in RP cones

With $r_g$ the RP to WT ratio of gene $g$ in the cone pool, per UMI:

$$S = \log_2 r_{Gnat2} - \tfrac{1}{2}\left(\log_2 r_{Cnga3} + \log_2 r_{Pde6c}\right) \qquad G = \log_2 r_{Gnat2}$$

- PASS: the upper limits satisfy $S \le -0.50$ and $G \le -0.25$, with raw and with ambient-corrected counts, and the mean $S$ stays at or below −0.50 when each cone feature is left out in turn.
- REFUTED: the lower limit of $S$ is above −0.50 in both versions. This refutes the registered minimum effect. It does not prove that the effect is zero.
- INDETERMINATE: anything else.

The ambient correction is made in each library, before the sum within the animal. For $n$ cones, a gene with the pooled count $y$ and the pooled total $T$:

$$y' = y - \lambda\, n\, \frac{e_g}{E} \qquad T' = T - \lambda\, n$$

Here $e_g$ is the count of the gene in the empty droplets, and $E$ is their total without the outcome genes, as for $\lambda$. A corrected count that is not positive fails the coverage rule.

The leave-one-out analysis uses ambient-corrected counts. It can only block a PASS. If one of its six runs cannot identify cells or fails the coverage rule (section 8, step 5), that also blocks a PASS. $S$ and $G$ of the main analysis are reported in every case.

The formulas of $S$ and $G$ and the two limits are those of G6 in Cycle 4. The test is not G6. G6 needs matched pairs, at least 6 animals in each arm, P21 rd10 retinas, three rules that agree and a check of the cone subtype mix. M1 uses none of these.

- A PASS does not exclude a shift between M and S cones as the cause of $S$. The benchmark cannot show this problem, because both simulated cone types have the same outcome rates.
- The direction is not blind. It comes from D03, which is post hoc and F2.
- A cohort that is opened here is spent. It can no longer serve as the independent reserve of G6.

## 8. Gates and stop rules

The order is fixed. A failure at one step stops the run there.

1. **Eligibility** (section 9), from design metadata alone.
2. **Input.** At least 4 animals in each arm, and no animal in both. Each library needs integer UMI counts, unique gene names, every panel and outcome gene, empty droplets (section 4.2), 200 barcodes that pass quality control (200 genes, 500 UMIs, at most 10% mitochondrial UMIs) and at least 70% of its called barcodes. Otherwise the verdict is **BLOCKED**.
3. **Method gates.** All must hold. Otherwise the verdict is **INDETERMINATE** and **the outcome genes are never read**:

| Code | Gate |
|---|---|
| TOO_FEW_NON_ROD | each library has 50 barcodes to measure the load |
| TOO_FEW_WT_RODS, TOO_FEW_WT_SEEDS | each WT library has 200 rods and 20 cone seeds, for the full panel and for each half panel |
| TOO_FEW_REFERENCE_CONES | each animal of both arms has 10 or more reference cones |
| CALIBRATION_FAILED | seed retention 0.80 or more, constructed doublet leak 0.15 or less |
| AMBIENT_OVERLOAD, LOW_ROD_AMBIENT | no library is flagged |
| IDENTIFICATION_UNSTABLE | agreement of the half panels: lower limit 0.70 or more in each arm, and an interval of the difference between arms within ±0.15 |
| AMBIENT_MODEL_REFUTED | H2 is not REFUTED |
| CONE_COVERAGE | 20 or more cones in each animal |
| DOUBLETS | $D$ is 0.25 or less in each animal |

The agreement of an animal is the mean of two shares: reference cones among the cones of half panel A, and reference cones among the cones of half panel B. Both arms need it, because a panel that fails only in RP would bias the comparison.

Seed retention and leak are measured on the same WT data that set the thresholds. The margin is set for a leak near 0.10, so the gate of 0.15 fails only when the libraries differ widely. The floors can lower seed retention. It is a check of the calibration, not of real doublets.

4. **Freeze.** The calls of the main analysis and of the six leave-one-out analyses are hashed.
5. **Outcome coverage.** Each animal needs 10,000 pooled UMIs and 20 UMIs of each outcome gene. Otherwise INDETERMINATE.
6. **H3.** One analysis. There is no interim look, no second threshold and no exclusion of an animal after this point.

An INDETERMINATE or REFUTED result is published with the same prominence as a PASS.

## 9. Eligible cohorts and exclusions

A cohort is eligible only if its public design shows all of these:

- mouse, droplet single-cell RNA-seq of dissociated retina, not sorted for photoreceptors;
- a retinitis pigmentosa model and WT controls of the same study and age;
- 4 or more animals in each arm, and each library assigned to its animal;
- an unfiltered count matrix, so that empty droplets exist;
- it is not excluded below.

**Excluded.** Every GEO series named in this repository at the base commit, opened or not, test fixtures aside. They are listed in [cohorts.json](../../manifests/cone_m1/cohorts.json). Every accession, project and alias in the [Cycle 3 list](../../manifests/discovery/cycle3/cohorts.json) is excluded too. An exclusion holds under every alias, so a cohort sheet must give the BioProject of the series. One P23H project of that list is also excluded by the owner's decision on third-party data. This protocol does not use it.

Called barcodes are those of the depositor's filtered matrix. If only an unfiltered matrix exists, they are the barcodes with 500 or more UMIs.

**Order.** The four candidates named by the owner come first. Then come the results of one frozen search in NCBI GEO DataSets, whose text is in the same file, by ascending public release date and then by ascending accession number. The search covers series released up to 30 December 2026.

Screening uses the accession, the library strategy, the sample table and the file list. Summaries, abstracts and expression values are not used. The four candidates are an exception: their designs were read in index and paper extracts.

**The first eligible cohort ends this registration, whatever its result.** A cohort that ends BLOCKED, INDETERMINATE or REFUTED is not replaced by another. If a study has several ages or models, the one with most animals is used, then the youngest age, then the first model in alphabetical order.

Any analysis of a cohort already seen, GSE183206 included, is post hoc and F2 under every result.

### Status of the four named candidates

None is eligible. Their indexed designs are sorted or bulk cone RNA-seq, or they are not models of the disease.

| Accession | Design in the public index | Reason |
|---|---|---|
| GSE161622 | sorted cones of rd1 and Rho-/- mice, AAV-Txnip or control | no droplets, no WT arm in the series |
| GSE97534 | sorted healthy cones from P0 to P12 | no droplets, no degeneration |
| GSE254669 | retina, pigment epithelium and cones of *Mct8* mice | not an RP model, not described as single cell |
| GSE186612 | sorted cones, bulk RNA-seq, degeneration model | no droplets |

The GEO records themselves were not read, because the network policy of the session blocks NCBI. A later reading goes in a new file. The four stay ineligible under this identifier.

**Exposure.** Extracts of the papers' abstracts were seen while the accessions were identified. They mention counts of changed genes and mitochondrial genes for one cohort, a developmental switch for another and a thyroid phenotype for the third. No value or direction of *Gnat2*, *Cnga3* or *Pde6c* was seen.

## 10. Benchmark (F1)

The synthetic retinas have known cell identities, so recall and false calls can be measured. All molecule rates are invented round numbers. The benchmark tests the code and the logic. It says nothing about a real retina.

Thirteen scenarios, 10 replicates, 5 animals in each arm. The sealed entropy is 582917. It was not run before this commit, and no test uses it for tuning. The number of cones, the number of rods and the ambient load move at random in every replicate.

- **Core scenarios:** `base`, `null` (no change of the outcome genes), `acute` (more ambient RNA in RP), `marker` (all identity genes halved in RP), `opsin` (opsins fall eightfold), `depth_soup` (load grows with depth), `rho_model` (*Rho* mutated), `shallow` (half the depth in RP).
- **Stress scenarios:** `doublets`, `overload`, `intrinsic` (cones truly express rod genes), `rod_marker_loss` (rods lose their markers), `inner_cone` (inner neurons express cone markers). They are reported. Failure is expected, and the question is whether the gates catch it.

The methods compared are the D03-E1 stress test (`veto`), the D03 vote rule without it (`votes`) and M1 before any gate.

The count bias of a replicate is $\log_2(\text{recall}_{RP}/\text{recall}_{WT})$. It does not exist when a recall is zero, and those replicates are counted. The error of $S$ is the estimate minus the simulated value.

Acceptance:

1. In every core scenario, M1 yields 20 or more cones in each animal in at least 9 of 10 replicates. The means below use the replicates that have a value.
2. In every core scenario and arm, mean M1 recall is 0.80 or more, mean false cones are 0.05 or less and mean mixed doublets are 0.15 or less.
3. In every core scenario, the mean of the absolute count bias is 0.15 or less.
4. In every core scenario, the absolute value of the mean error of $S$ is 0.15 or less. This measures systematic error. Random errors of opposite sign cancel, so single replicates can be worse.
5. In `base` and `acute`, the mean absolute count bias of M1 is smaller than that of both older rules.
6. No replicate of `null`, `overload` or `inner_cone` ends with PASS as the protocol verdict, which is the verdict of H3 after all gates. H1 and H2 may pass there.
7. In `base`, 80% or more of the replicates end in PASS for H2 and for H3. In `intrinsic`, 80% or more end in REFUTED for H2.

A criterion that fails is reported as failed. The thresholds of M1 are not tuned again on the sealed entropy.

## 11. Design history

The thresholds were set with draft code on synthetic data only, with entropies 1, 2 and 3. Changes made during that phase:

- the score floor rose from 0.10 to 0.20, because inner neurons were called cones;
- the zero class estimator was added for sparse rod RNA;
- a mode that guessed the ambient profile from cells was removed;
- the simulator was made harder: random nuisance values, and the `inner_cone` scenario;
- the minimum number of WT animals rose from 3 to 4.

Changes made after an independent review of the draft, still before this commit:

- **The first sealed entropy was discarded.** It was 730241. A unit test drew nuisance values from it, and one of these draws did not reach the overload limit. The load of `overload` then rose from 1,200 to 2,000 UMIs, so that every draw is a true overload. A sealed value had touched a design choice, so it became a development value. Tests now use entropy 99.
- Empty droplets were first chosen by a size that included the outcome genes. A unit test found this leak. The size now leaves them out.
- The load is no longer measured in cone candidates, so H2 does not compare cones with themselves.
- The leave-one-out calls are hashed before any outcome is read.
- LOW_ROD_AMBIENT became a gate. The acceptance rules of the benchmark now use the mean absolute count bias, and they limit missing replicates.
- The cohort order, the exclusions and the two verdicts BLOCKED and INDETERMINATE were made explicit.

Failures seen during development, and kept: `inner_cone` defeats the classifier and only the gates stop it. `rod_marker_loss` ends INDETERMINATE because $D$ explodes when rods are no longer recognised. Doublets of a cone and a cell that is not a rod are invisible to M1. The `votes` rule estimates $S$ about as well as M1 in these simulations, so the advantage of M1 is in cone recovery and count bias, not in $S$.

## 12. Location of the files

The request named `docs/discovery/cone_m1/`. That directory belongs to a closed hash inventory. A new file there makes `python3 -m retina_discovery verify` fail unless locked files of the Retina Observatory are edited. No locked file was changed, so this protocol lives in `docs/cone_m1/`, `manifests/cone_m1/`, `retina_cone_m1/` and `tests/cone_m1/`.
