# Retina Convergence · Cycle 5 — interim close-out

The owner closed this cycle on 2026-12-31 before its campaigns were finished. This page records
what exists, what was run and what was not done. It does not replace the deliverables it lists
as missing.

**Grade.** The controls, the tests and the battery of `retina_cycle5` are F1: exact arithmetic or
seeded simulation, `clinical_n = 0`. The cohort table reads public metadata only, and no count,
matrix or outcome was opened for it. Three readings added after the close are F2, exploratory, on
public tables collected by others: `C5-WITHIN/1`, `C5-ARTIFACT/1` and `C5-SORTED/1` (section 5).
No reserved or private cohort was opened. G4, G6 and D02 stay blocked and D03 stays F2.

**Not a discovery.** Nothing on this page is a biological finding. It gives no evidence for or
against a reversible state of cone dysfunction. The simulated results describe how methods behave
on libraries whose truth is known. They say nothing new about a retina. The three readings of
public data are retrospective. One was infeasible. One found no fall of cone
phototransduction transcripts beyond the fall of cone markers, which for the Rpe65-/- arrays is
what their authors wrote in 2006. The third, in sorted cones, returned `LOWER` by its fixed rule
for a small net difference between rd1 on FVB and BALB/c wild type. Strain and genotype cannot be
separated in it, and the sign of the difference depends on the gene list.

## What is in the tree

| Path | What it is | Grade |
|---|---|---|
| `retina_cycle5/controls.py` | Exact arithmetic for mixtures of cone states and for the cost of selection | F1 |
| `retina_cycle5/permutation.py` | Exact permutation tests, plain and stratified, with the table of attainable p-values | Method |
| `retina_cycle5/cohorts.py`, `eligibility.py`, `acquire.py` | Metadata-only screens for G6 and for the method of PR #21 | Metadata |
| `retina_cycle5/simulate.py`, `methods.py`, `states.py`, `battery.py` | Simulator, estimators and the battery `C5-STRESS/1` | F1 |
| `manifests/cycle5/reserve_protection.json` | Conflict record `C5-RESERVE-1`, written before any cohort search | Record |
| `manifests/cycle5/COHORT_ELIGIBILITY.csv`, `eligibility_summary.json` | Candidate matrix, 141 rows | Metadata |
| `manifests/cycle5/sra_design_scan.json`, `geo_aliases.json`, `m1_register.json`, `leads.json` | Inputs of the matrix | Metadata |
| `manifests/cycle5/stress/development/` | Two development runs of the battery | F1 |
| `manifests/cycle5/cycle5.sha256` | Hash inventory of the code, tests and records of the first commit of this cycle | Record |
| `retina_cycle5/measures.py` | Checks and renders the table of published cone measures | Method |
| `manifests/cycle5/measures/`, `docs/cycle5/CONE_MEASURES.md` | 87 statements about cones from seven open-access papers, with their own hash inventory | Published statements |
| `retina_cycle5/within_cone.py`, `manifests/cycle5/within_cone/`, `docs/cycle5/WITHIN_CONE.md` | One fixed reading of the public matrix GSE183206: plan, result and page | F2, exploratory |
| `retina_cycle5/artifact_screen.py`, `artifact.py`, `artifact_page.py`, `manifests/cycle5/artifact/`, `docs/cycle5/ARTIFACT.md` | `C5-ARTIFACT/1`: screen of public bulk series, plan and marker reference fixed before the run, result, notes and page | F2, exploratory |
| `retina_cycle5/sorted_cones.py`, `manifests/cycle5/sorted/`, `docs/cycle5/SORTED_CONES.md` | `C5-SORTED/1`: one fixed reading of sorted-cone counts of two public series. Plan, code and tests fixed before the run, then result, notes and page | F2, exploratory, strain-confounded |
| `retina_cycle5/addendum_search.py`, `manifests/cycle5/sorted/addendum_*`, `docs/cycle5/SORTED_CONES_ADDENDUM.md` | `C5-SORTED/1-A1`: the three searches that the proxy had refused for `C5-SORTED/1`, run later the same day. Queries, counts, records returned and the sentences kept from open texts | F2, exploratory; changes no number and no verdict |
| `tests/cycle5/` | 455 tests | — |

## Gates

| Gate | Status | Evidence | Missing |
|---|---|---|---|
| RC5-0 Inventory reconciled | INDETERMINATE | Section 6 below | No separate inventory document. The baseline replay predates the last two commits of `main`. |
| RC5-1 P23H receipt audited, or the block documented | BLOCKED | Section 2. No execution receipt of the P23H analysis exists in any ref of this repository. Private inputs were not accessed. | Receipt checks, input hashes in the authorized environment, the recount in the eligible subset |
| RC5-2 PR #21 method under separate adversarial tests | INDETERMINATE | Section 4 and `STRESS_DEVELOPMENT.md`: two development seeds, 16 scenarios, 5 replicates each | The sealed run. Prediction HB3 failed on both development seeds. |
| RC5-3 Cohorts by metadata, reserve not spent | PASS, with limits | Section 3. 141 rows, 0 eligible, 0 outcomes opened by that screen, one project held for the owner. `C5-ARTIFACT/1` (section 5) later read the processed bulk tables of four rows classed INELIGIBLE, none with a reserve mark. `C5-SORTED/1` (section 5) later read the count files of control samples of GSE161622, one row classed INELIGIBLE with no reserve mark, and of GSE168503, which is not a row. The table was not edited and still says `outcomes_opened` = `no` for that row | The registered search of PR #21 was not run. Four leads are unread. |
| RC5-4 RNA, structure, abundance and function kept apart | INDETERMINATE | Section 5 and `CONE_MEASURES.md`: 87 rows from seven open-access papers, each quote checked on its line of the PMC text | The linkage graph. Sources beyond these seven. One paper is blocked. Gap G1 narrowed by one cross-study step and stays open: no animal has both measures. |
| RC5-5 Reversibility hypotheses with falsifiers | FAIL, not delivered | — | The whole document |
| RC5-6 Visualization validated, if implemented | Not applicable | Not implemented | — |
| RC5-7 Existing tests, new tests and hashes | INDETERMINATE | 455 tests of `tests/cycle5` pass. `manifests/cycle5/cycle5.sha256` verifies. On this tree, `python3 -m retina_english verify` returns PASS and `.claude/tools/retina_claims.py` matches 59 of 59 claims. | Replay of the other existing suites, and of all of them in the reference container |
| RC5-8 Independent audit and final report | FAIL, not delivered | — | Independent reimplementation, reviewers, final report |

## 1. The mandatory control: a mixture that looks like a selective deficit

`retina_cycle5.controls.mixture_control()` computes it with exact fractions.

Two cone states carry Gnat2 at 4 and at 1. Cnga3 and Pde6c are 1 in both. The share of the high
state is 4/5 in the wild type and 1/5 in the diseased retina. No cell changes.

| Quantity | Wild type | Diseased | Shift |
|---|---:|---:|---:|
| Mean Gnat2 over cones | 17/5 | 8/5 | −1.0875 log2 |
| Cnga3 and Pde6c | 1 | 1 | 0 |
| Pooled S = log2 of Gnat2/√(Cnga3·Pde6c) | | | −1.0875 |
| Shift inside each state | | | 0 |
| S after standardising to the wild-type shares | | | 0 |

The whole shift is composition (−9/5 of −9/5 in the decomposition, 0 within). A pooled index
therefore reports a selective deficit of more than twofold when no cone has changed. Three
explanations give the same pooled number: fewer high-state cones because they died, because they
were captured or called less often, or because living cones moved to the low state. Only the last
one is a change of state, and the pooled index cannot tell them apart.

The registered G6 rival does not cover this case. It tests one composition axis, the share of
Opn1mw-only cones, and returns `False` when that share moves by less than its limit
(`retina_discovery/c4_common.py:119-125`). A mixture of states inside one opsin class leaves that
share unchanged.

## 2. Exact tests the P23H design allows (Campaign A)

The litters are public in `docs/muller_repurposing/PROTOCOL-v1.0.md:29-37`. The two-sided p-value
is `min(1, 2 × min(p_upper, p_lower))`, the convention locked there at lines 88-91 and returned
by `retina_cycle5.permutation.exact_test` as `p_two_sided_doubling`. The observed assignment
counts in both tails.

`retina_cycle5.permutation.design_table` gives, for this design:

| Design | Assignments | Smallest two-sided p | p < 0.05 attainable | Finite 95% interval attainable |
|---|---:|---:|---|---|
| Unstratified, all eight animals | 70 | 1/35 | yes | yes |
| Unstratified, without `Het_5` | 35 | 2/35 | no | no |
| By litter, all eight animals | 30 | 1/15 | no | no |
| By litter, without `Het_5` | 18 | 1/9 | no | no |

A litter-stratified sensitivity is post hoc and can only be descriptive. Its interval is
unbounded at the 95% level, so it must be reported as such and not as a finite interval. A
p-value that cannot fall below 0.05 is not evidence of no difference.

**Block.** The audit itself is `BLOCKED_BY_ACCESS`. No execution receipt of the P23H analysis was
found in any ref of this repository, and the private objects were not accessed or transferred.
The classification, the coverage floors, the two-object sensitivity and the recount of
assignments in the eligible subset were not checked. No aggregate of that analysis is in this
change.

## 3. Cohorts by metadata (Campaign C)

`manifests/cycle5/reserve_protection.json` (`C5-RESERVE-1`) records the conflict between G6 and
the first-eligible selection of PR #21. It was written before any search. Its first verifiable
timestamp is the commit that adds it.

`manifests/cycle5/COHORT_ELIGIBILITY.csv` has 141 rows (`eligibility_summary.json`):

| Class | Rows |
|---|---:|
| ELIGIBLE | 0 |
| BLOCKED_BY_DATA | 8 |
| DEVELOPMENT_ONLY | 10 |
| INELIGIBLE | 123 |

- No cohort eligible for G6 was identified in the documented searches. This is a search result,
  not proof that none exists.
- The screen cannot return ELIGIBLE. Eligibility for G6 needs attestations that public metadata
  does not carry. Its strongest reading is `CANDIDATE_FOR_CUSTODIAN_REVIEW`, and no row has it.
- `PRJNA1565336` is held for the owner (`RESERVED_PENDING_OWNER_DECISION`). Its public run
  fields show 57 rd10 and 61 unlabelled samples, no age and no declared single-cell assay.
  Nothing beyond those fields was read.
- Five projects are left unopened for the selection of PR #21 and four leads are left unread.
- The scan read 46,115,196 SRA metadata rows and kept 1,297 mouse retina projects. Its recall is
  measured on the 16 cohorts this repository already held: the tissue filter kept 15, a
  degeneration label was read in 8, and 7 were both kept and labelled. Absence from the scan is
  therefore weak evidence.
- G6 still needs what `manifests/discovery/cycle4/g6_protocol.json` states: untreated rd10 and
  wild-type mice at P21, whole retina, at least 6 animals per group, one animal per litter,
  same-sex pairs in the same batch, and the attestations of its custodian.

## 4. Stress battery (Campaign B)

`C5-STRESS/1` simulates 16 scenarios in which the truth is known and asks five method families
for a reading. It is separate from the benchmark of PR #21, which was not relabelled or
modified. The method of PR #21 runs from its own code at `ecb75d876bb203de792184f12d3e5ede2722ebdc`.

Only development runs exist, on seeds 11 and 12. **The sealed seed was not run.** The full
tables are in [`STRESS_DEVELOPMENT.md`](STRESS_DEVELOPMENT.md). Over 10 replicates per cell:

| Scenario | Truth | G6 evaluator | PR #21 method |
|---|---|---|---|
| `S02_latent_mixture`, the control of section 1 | No cell changes | pass 8, indeterminate 2 | pass 10 |
| `S05_hidden_deficit`, the low state also loses its identity markers | Real deficit | indeterminate 10 | no deficit 10 |
| `S11_global_suppression`, the three cone genes halved together | Real loss, ratio unchanged | no deficit 8, indeterminate 2 | no deficit 10 |
| `S04_marker_repression`, identity markers repressed, outcomes unchanged | No deficit | abstains 10 | indeterminate 10 |

Read as statements about design:

- A passing token from a pooled index does not separate a change of composition from a change
  inside cells. The G6 evaluator saw clean counts here, which is its best case.
- A deficit can leave the analysis when the affected cells lose the markers used to call them.
- A coordinated loss of the three genes is invisible to the ratio by construction.
- The rod-marker veto abstained in every scenario.

**The selection bound is not validated.** `retina_cycle5/states.py` estimates the smallest share
of control-like cones that must be missing for selection alone to reproduce the diseased arm.
Its prediction HB3 failed on both development seeds. On seed 11 it read the uniform deficit as
needing most cones missing in 3 of 5 replicates, where 4 were required. On seed 12, with marker
votes, one replicate of the pure mixture exceeded the true cost of 0.75 and was read as needing
most cones missing. Two earlier designs were abandoned during development: a range test that was
unstable under the simulator's cell-to-cell noise, and a ratio of cumulative distributions that
overstated the cost. The instrument must not be applied to real data in this state.

## 5. Published cone measures (Campaign D)

[`CONE_MEASURES.md`](CONE_MEASURES.md) holds 87 statements about cones from seven open-access
papers, by axis: RNA 10, structure 14, soma counts 12, function 13 and design 38. Each row
carries its PMID, its PMCID, the figure or section, the line of the PMC text and an explicit gap.
The 71 quotes were checked on their lines and the 16 absences on the whole texts. These are
statements of the authors. Nothing was reanalysed and no evidence grade changes.

Read together, and as a reading of seven papers only:

- No source measures cone transcripts and cone soma counts in the same animals, and no mouse
  source isolates cone function.
- The rd10 contrast in cone transcripts rests on 2 mice per genotype.
- In one study, the share of photoreceptor classes by single-cell RNA-seq and the counts by
  staining disagree.

Sakami et al. 2011 (PMID 21224384) is recorded as blocked: it is not in the open-access store.

The record is `C5-MEASURES/3`. Two sources were added for gap G1 after the first record, and no
earlier row was changed.

- `C5-MEASURES/2` (commit `24d00b7`) added the rd10 time course of Rösch et al. 2014 (PMID
  24683495, PMC3941775), which reaches 3 weeks. It does not narrow the gap. At 3 weeks the paper
  reports a full-field flash ERG, with dark adaptation as the only state described and amplitudes
  only as plotted bars, and an OCT thickness of the photoreceptor layer, rods and cones together.
  Its legends list no histological section for that age, it labels cones only at 7 and 24 weeks,
  it counts no cones and it measures no RNA (rows ROS-01 to ROS-17).
- `C5-MEASURES/3` adds Murakami et al. 2015 (PMID 27551484, PMC4979449), which counts
  PNA-positive cone cells in whole mounts of rd10 retina at P21 and P42 (rows MUR-01 to MUR-18).
  Its authors call the density at P21 comparable to wild type, with n = 6 per group, and the
  width of the cone inner segment significantly increased. At P42 they call the density
  significantly decreased.

G1 narrows by one cross-study step and stays open. The cone count at P21 and the cone transcripts
at P21 of the single-cell source (KAR-06) come from different studies and different animals. It
is a cross-study bridge, not a same-animal one, and three limits apply.

- The count is of cells carrying a segment label, not of cell bodies (MUR-03, MUR-18).
- "Comparable" is stated without the densities or an interval, the legend gives the wild-type
  group no age, and the paper has no RNA and no functional measure of its mice (MUR-05, MUR-02,
  MUR-14, MUR-15).
- The count source places the enlargement of cone inner segments seen at P21 in "an early phase
  of cone degeneration" (MUR-08). The single-cell source places its P21 transcripts "prior to
  the onset of their degeneration" (KAR-06). Side by side, the two studies say that at P21 cone
  number is called comparable to wild type while cone phototransduction transcripts are reported
  lower. They do not say that cones are unchanged at P21, and they do not order the fall of
  transcripts and the change of structure in time.

### One reading of the public matrix (`C5-WITHIN/1`, exploratory F2)

After the table, one small analysis was run on real data: the public matrix GSE183206, which
D03 pins. The downloaded matrix has the pinned size and sha256 (67,524,013 bytes,
`daa8700921db912300a378596ad7e452913243ea55e62c693debdeae3d927e51`). The plan
([`plan.json`](../../manifests/cycle5/within_cone/plan.json)) was committed in `fb2fffe`, before
the matrix was opened for this analysis. The numbers are in [`WITHIN_CONE.md`](WITHIN_CONE.md).

The question was whether the six phototransduction transcripts that the authors report lower in
rd10 cones are lower within cones that keep their identity markers, or only because the mix of
cone states changed. Cells were chosen by Arr3 and Rxrg and by the rod labels of D03, never by
an outcome gene.

**The verdict by the fixed rule is INFEASIBLE.** The stratum with both identity markers holds 83
and 32 cells in the two rd10 animals and 35 and 8 cells in the two wild-type animals. Eight is
below the minimum of 20 set in the plan, so that stratum has no animal-level comparison and the
contrast was not split into a part within strata and a part due to their mix. The hypothesis is
neither supported nor contradicted. No second rule was tried.

What the fixed analysis did estimate, outside the verdict:

- In the stratum with Arr3 alone, the score of the six genes is 4.07 and 4.14 in the rd10
  animals and 5.59 and 5.16 in the wild-type animals. Both rd10 animals are below both wild-type
  animals, also for the three cone-specific genes and for the three genes that rods share. The
  exact two-sided p is 1/3, the smallest that four animals allow.
- In that stratum the rod transcripts used as a control for ambient RNA do not separate the
  genotypes: 1.19 and 0.76 against 0.94 and 0.99.
- In the stratum with both markers, three animals are estimated: 5.27 and 5.18 in rd10 against
  5.78 in one wild-type animal. Opn1sw goes the other way there: 3.01 and 2.85 against 2.16.

A limit that the plan did not foresee: candidates are 5.6% and 4.0% of the cells that pass QC
in the rd10 animals and 1.3% and 0.7% in the wild-type animals. A candidate needs only Arr3 and
fewer than two rod labels. In rd10 the stratum with Arr3 alone may therefore hold cells that are
not cones, which would lower its means with no change within cones. So its lower means cannot be
read as a fall within cones either. Any other rule would need a new identifier, and it would no
longer be blind to these numbers.

Novelty: unknown. Two PubMed queries on 2026-12-31 returned 4 and 6 records, 9 distinct:
`rd10 AND cone AND (single-cell OR scRNA-seq) AND (phototransduction OR opsin)` and
`(retinitis pigmentosa OR rod degeneration) AND cone AND single-cell AND mouse AND phototransduction`.
None of the seven abstracts read reports a split of the rd10 cone contrast into a part within
identity strata and a part due to their mix. The other two records are a paper already in the
table of measures (PMID 34799683) and one that was not read (PMID 11095744). Two queries cannot
show that nobody did it, and this analysis produced no such split either.

### Does the fall of cone transcripts in bulk retina outlast the fall of cone markers? (`C5-ARTIFACT/1`, exploratory F2)

The stress record shows that a change of cone fraction alone passes `g6` in 8 of 10 development
runs and `m1` in 10 of 10 (`STRESS_DEVELOPMENT.md`, scenario `S02_latent_mixture`). This study
asks whether that matters in published tables of whole retina. The numbers are in
[`ARTIFACT.md`](ARTIFACT.md).

- **Screen** (`6139e25`). 213 records were screened through the BioProject catalogue: 5 eligible,
  207 excluded with a reason each, and GSE281959 held for the owner. GEO's own search and
  ArrayExpress were refused by the session proxy, which
  [`screen.json`](../../manifests/cycle5/artifact/screen.json) records as a block. The ten
  accessions with a reserve mark were excluded unopened.
- **Pre-registration** (`42b3fe8`). The plan, the marker reference, the code and its tests were
  committed before any outcome was read, and they are byte for byte the same today
  (`manifests/cycle5/artifact/artifact.sha256`, first eight lines). The reference comes from the
  two wild-type animals of GSE183206 (301 cone cells). For each sample the cone phototransduction
  index P is divided by the index C of the owner's cone markers (Arr3, Rxrg, Gnat2, Pde6h), both
  relative to the control mean: A = P − C in log2. The tests are exact permutation tests with the
  sample as the unit, and the verdict rule was fixed: ARTIFACT, SURVIVES or INDETERMINATE.
- **Result.** Seven contrasts in five series: 4 ARTIFACT, 0 SURVIVES, 3 INDETERMINATE. There was
  no deviation from the plan, and a second run reproduced `result.json` byte for byte.

| Series | Model and age | Samples, model and control | Verdict by the fixed rule |
|---|---|---|---|
| GSE3249 (array) | Rpe65-/- at 2, 4 and 6 months | 3 and 3 at each age | ARTIFACT at all three ages |
| GSE238216 | Rpe65-/- at P64 | 4 and 4 | ARTIFACT, not stable when one marker is left out |
| GSE94534 | rd10 at P30 | 3 and 3 | INDETERMINATE, `not_down` |
| GSE200621 | rd10 with saline at P28 | 3 and 3 | INDETERMINATE, `not_down` |
| GSE156533 | Rho P23H/WT at P90 | 4 and 3 | INDETERMINATE, `not_down` |
| GSE281959 | Rho P23H/+ at 3 and 6 months | not read | HELD for the owner |

What the result says and what it does not say:

- In Rpe65-/- retina the cone phototransduction transcripts fall, and the cone markers fall by
  about as much. The fall does not outlast the markers. For GSE3249 this agrees with the paper
  of the series, which reads the fall as an early loss of cones (PMID 17012256).
- The verdict does not count cones. Three of the four markers are genes of the cone cascade, and
  bulk tissue cannot tell fewer cones from cones whose whole cone programme is lower. With Arr3
  and Rxrg alone as markers, three of the four contrasts keep a separated residual of less than
  half of the fall (INDETERMINATE, `partial`). With Rxrg left out the residual has the opposite
  sign.
- In rd10 and in P23H the cone outcome is not lower per million than in controls: the loss of
  rods raises the share of every transcript that remains. There the rule stops at `not_down`,
  and the adjusted index has no consistent sign (the two rd10 series disagree).
- No contrast supports a fall inside surviving cones, and none excludes it. D02 stays BLOCKED.

Novelty. Adjusting cone transcripts for the loss of cones was reported before (PMID 32842706,
with a cone reporter in Rho-/- mice), and so was the reading of the Rpe65-/- arrays as a loss of
cones (PMID 17012256). Whether this form across several public series was published is unknown.
According to PubMed, three searches returned 43 records, 40 of them distinct. Titles and parts
of the abstracts were read, and no full text. The queries and the closest records, with their
DOIs, are in [`ARTIFACT.md`](ARTIFACT.md). No claim of novelty is made.

### Are cone phototransduction transcripts lower in sorted rd1 cones? (`C5-SORTED/1`, exploratory F2, strain-confounded)

The two readings above work in single cells of two animals per genotype and in bulk retina. This
one reads cones that were physically sorted, so that the sort removes the other retinal cells and
the retina is the unit. The numbers are in [`SORTED_CONES.md`](SORTED_CONES.md).

- **Data.** Per-sample count files of two public GEO series of one paper (PMID 33847261):
  FACS-sorted H2BGFP cones, 1,000 per retina, Smart-seq2. The contrast with a verdict is six P21
  rd1 control retinas (rd1 on FVB, GSE161622) against six P21 BALB/c control retinas (GSE168503).
  The Txnip-treated samples were excluded by design and not read.
- **Pre-registration** (`7a2dddf`). The sizes and sha256 of the 19 files, the gene lists with
  their Ensembl IDs, the two scales, the exclusion rules, the exact permutation test over all 924
  assignments and the verdict rule (`LOWER`, `NOT_LOWER`, `INDETERMINATE`) were committed and
  pushed before any count was read. Plan, code and tests are byte for byte the same today
  (`manifests/cycle5/sorted/sorted.sha256`, first three lines).
- **Result** (`4602277`). The rule returns `LOWER` on the primary score and `LOWER` on the
  co-primary scale. No retina was excluded and there was no deviation from the plan. A second run
  reproduced `result.json` and the page byte for byte.

| Scale | rd1 (6) | Wild type (6) | Difference | Exact two-sided p | Shifts not rejected at 1/20 | Without one retina |
|---|---|---|---|---|---|---|
| Primary: mean log2(CPM + 1) of Gnat2, Cnga3, Pde6c, Opn1mw, Opn1sw, Guca1b | 10.431 | 10.635 | -0.203 | 1/231 | -0.313 to -0.094 | -0.231 to -0.181 |
| Co-primary: primary minus the mean of Arr3 and Rxrg | +1.010 | +1.296 | -0.286 | 1/462 | -0.424 to -0.148 | -0.315 to -0.258 |

What the result says and what it does not say:

- The token is the output of the fixed rule. The difference is small, and it is a net of large
  gene differences of opposite sign: Opn1sw -2.418, Guca1b -1.049, Gnat2 -0.960, Opn1mw -0.061,
  Cnga3 +0.096, Pde6c +3.172 (log2). Without Opn1sw the score is higher in rd1 (+0.240). Without
  Gnat2, or without Guca1b, its p is no longer below 1/20. The sign depends on the gene list,
  which was fixed before the run and was not changed.
- Strain and genotype are not separated: rd1 is on FVB and the wild type is BALB/c. These series
  hold no wild-type FVB cones. The result is labelled 'strain-confounded F2' whatever the verdict.
- The wild-type sorts carry more rod RNA than the rd1 sorts (rod score 7.298 against 3.459). No
  retina crossed the exclusion line, and the cone identity score does not differ between the
  groups (+0.083, p 5/22).
- The descriptive contrast, P90 Rho-/- (4 retinas) against P35 C57BL/6J (3 retinas), gives -1.620
  on the primary score and -0.753 on the co-primary, p 2/35 on both. It carries no verdict: 2/35
  is the smallest p that 35 assignments allow.
- Cone degeneration is under way in rd1 at P21. Nothing here shows a state that comes before cone
  death, and nothing speaks to reversibility. The study satisfies no requirement of G4, G6 or
  D02. D02 stays BLOCKED.

Novelty. Lower phototransduction transcripts in the cone clusters of RP models were reported
before in single-cell data (PMID 35413909, PMID 34799683, PMID 42990930), and so was the decline
of cone opsin mRNA in rd1 whole retina (PMID 31481030). Whether a retina-level contrast of sorted
rd1 cones against wild-type cones was published is unknown. According to PubMed, seven queries
returned 52 records, 44 of them distinct, and their titles and abstracts were read. A search of
the 2,597 mouse retina projects of the BioProject catalogue found no series of sorted cones with
an RP arm beside a wild-type arm, other than the two read here. Full-text search in PMC and in
Europe PMC and the GEO search were refused by the session proxy and are recorded as blocks. The
queries, the counts and the closest records, with their DOIs, are in
[`SORTED_CONES.md`](SORTED_CONES.md). No claim of novelty is made.

Addendum `C5-SORTED/1-A1`. The owner allowed the two hosts later the same day and the three
refused searches were run: eleven fixed queries, 22 GEO records, and 1,023 articles of PMC and
Europe PMC, of which 857 have an open text that was read by pattern. 222 open texts have a
sentence on sorted, purified or isolated cones, 50 name an RP model beside it and 10 name wild
type there too. None of the 50 reports a transcriptome of sorted or purified cones that compares
an RP model with wild type, other than the two series read here. The label of the sorted-cone
contrast stays `unknown`: 166 articles are outside the open store and were judged by title, the
open texts were read by pattern and not in full, and figures and supplements were not read. The
fourth GEO query found no series of sorted cones of a strain-matched wild type. The addendum
adds a closest record that the notes of the run do not list (PMID 32842706: lower cone opsin
transcripts in Rho-/- retina after division by the transcript of a cone reporter, without
sorting) and two published comparisons that do not point the same way (PMID 40171489: no
significant change of cone cascade transcripts in rd10 cones at P126 in single-cell data;
PMID 39389360: lower cone cascade proteins in rd10 retina and not in P23H retina). It changes
no number, no verdict and no gate. The queries, the counts, the records and the quotes are in
[`SORTED_CONES_ADDENDUM.md`](SORTED_CONES_ADDENDUM.md). No claim of novelty is made.

## 6. Inventory at close

- Branch `claude/admiring-davinci-cptgct`, on `main` at `730716b9b718291b3ce838ece1e13016a5fb07c9`.
  The work was developed on `ef3f024914a1be2d05f178d29aae2537ac903b08` and fast-forwarded at
  close. The two commits in between change four files that this package does not import.
- Pull requests read from the GitHub API on 2026-12-31: #14, #15, #20, #22 and #23 merged.
  #16, #17 (head `af86e3fbf2859adb67833fe53552e8fbb0a326e8`) and #21 (head
  `ecb75d876bb203de792184f12d3e5ede2722ebdc`) open as drafts.
- Recorded earlier in the session and not repeated at close: the four hashes of
  `prereg/PRJNA707351/PRJNA707351-P23H.sha256` verified in a checkout of #17, and the existing
  verifications and suites passed on `ef3f024` in the reference container, with two failures
  that predate this change (`tests/consultation` and `scripts/verify_phase2.py`, the second
  addressed since by #23).

## 7. Not done

- The sealed run of the battery, and any use of its instruments on real data.
- The linkage graph of the published measures, and any source beyond the seven papers of
  `CONE_MEASURES.md`. The densities of Murakami et al. 2015 are bars in a figure and were not
  read from it, and its measures in patients were not extracted.
- The reversibility hypotheses, the next-experiment proposal and the Cone State Explorer.
- The independent reimplementation and the reviewers' audit.
- The replay of the existing suites in the reference container after this change.
- A command-line entry point for `retina_cycle5`.
- The full text of Sakami et al. 2011 (PMID 21224384) was not obtained.
- For `C5-ARTIFACT/1`: the held series GSE281959, a second reader for the screen, cone counts
  from the animals that gave the RNA, and any other scale for the three tables where the cone
  outcome was not down. The last would be a new question and needs its own plan first.
- For `C5-SORTED/1`: sorted cones of a strain-matched wild type (FVB without rd1, or rd1 on the
  BALB/c background), the figures and supplements of the source paper, and any other gene list
  or scale. The last would be a new question and needs its own plan first. The full-text and GEO
  searches that the session proxy refused were run later as `C5-SORTED/1-A1`. Not done there:
  the full text of the 166 articles outside the open store, two of them from the laboratory that
  deposited the series (PMID 31036641, PMID 32352930), preprint servers, archives other than
  GEO, and a second reader.

## 8. Reproduce

```sh
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c manifests/cycle5/cycle5.sha256 manifests/cycle5/measures/measures.sha256
sha256sum -c manifests/cycle5/within_cone/within_cone.sha256 manifests/cycle5/artifact/artifact.sha256
sha256sum -c manifests/cycle5/sorted/sorted.sha256 manifests/cycle5/sorted/addendum.sha256
python3 -m unittest discover -s tests/cycle5
python3 -c "from retina_cycle5 import controls; print(controls.mixture_control())"
python3 -c "from retina_cycle5 import eligibility; print(eligibility.build()[1]['counts'])"
```

The tests that run the method of PR #21 need `RETINA_M1_ROOT` set to a checkout of that pull
request at the commit above. A development run of the battery takes about six minutes on four
cores:

```sh
python3 -c "
from pathlib import Path
from retina_cycle5 import battery
out = Path('/tmp/c5-dev-11')
battery.write_specification(out, 11)
battery.run(out, m1_root='PATH/TO/PR21', workers=4)"
```

`C5-ARTIFACT/1` reads public tables that are not in the tree. Their URLs, sizes and sha256 are
in `manifests/cycle5/artifact/plan.json`. With each table at `FOLDER/<series>/<file name>`:

```sh
python3 -m retina_cycle5.artifact FOLDER      # checks the pins, rewrites result.json
python3 -m retina_cycle5.artifact_page        # writes docs/cycle5/ARTIFACT.md with the notes
```

`C5-SORTED/1` reads 19 public count files that are not in the tree. Their names, sizes and sha256
are the `samples` of `manifests/cycle5/sorted/plan.json`. With each file at
`FOLDER/<series>/<file name>`:

```sh
python3 -m retina_cycle5.sorted_cones FOLDER  # checks the pins; refuses to replace a stored result it does not reproduce
python3 -m retina_cycle5.sorted_cones page    # rewrites docs/cycle5/SORTED_CONES.md from the stored result and notes
```

The addendum `C5-SORTED/1-A1` reads no count. Its page is printed from the stored record and
notes. Its searches need the hosts `eutils.ncbi.nlm.nih.gov`, `www.ebi.ac.uk` and
`pmc-oa-opendata.s3.amazonaws.com`, and the services change, so a later run can return other
counts:

```sh
python3 -m retina_cycle5.addendum_search page  # rewrites docs/cycle5/SORTED_CONES_ADDENDUM.md
python3 -m retina_cycle5.addendum_search run   # asks GEO, PMC and Europe PMC again and rewrites the record
```

## Resumo em português (pt-BR)

O ciclo foi encerrado pelo dono antes do fim das campanhas. O que existe: testes de permutação
exatos com a tabela de valores de p atingíveis (por ninhada, p < 0,05 é impossível no desenho
P23H), a triagem de coortes só por metadados (141 linhas, nenhuma elegível, nenhum desfecho
aberto, um projeto retido para decisão do dono) e uma bateria adversarial sintética (F1). A
bateria mostra, em simulação, que um índice agregado aprova uma simples mudança de composição
de estados de cone e pode deixar de ver um déficit real quando as células afetadas perdem seus
marcadores. Isso é uma propriedade dos métodos, não um achado sobre a retina. O instrumento por
célula não foi validado: sua previsão falhou nas duas sementes de desenvolvimento e a semente
selada não foi usada. A auditoria P23H está bloqueada por acesso. Depois do fechamento entrou a
tabela de medidas publicadas de cone: 87 linhas de sete artigos abertos, cada citação conferida
na linha do texto do PMC. Ela mostra o que ainda não foi medido no mesmo animal e não é um
achado novo. Dois artigos foram lidos para a lacuna G1. Rösch et al. 2014 (rd10) não a estreita:
não conta cones, não isola resposta de cone e não mede RNA. Murakami et al. 2015 (rd10) relata,
a P21, densidade de cones PNA-positivos dita comparável ao tipo selvagem (n = 6 por grupo) e
largura do segmento interno aumentada. Isso é uma ponte entre estudos, em animais diferentes dos
do RNA de P21, não uma medida no mesmo animal: G1 estreita nesse passo e segue aberta. A contagem
é de células com o marcador de segmento, não de corpos celulares, e o mesmo artigo descreve o
alargamento visto em P21 como fase inicial da degeneração dos cones. Uma análise fixa
foi rodada na matriz pública GSE183206 (F2 exploratória, plano gravado antes): o veredito pela
regra fixa é INVIÁVEL, porque o estrato com os dois marcadores de identidade tem só 8 células em
um animal selvagem. A separação entre mudança dentro dos cones e mudança de composição não foi
estimada, e a hipótese não foi apoiada nem contrariada. Não foram entregues o grafo
de ligação, as hipóteses de reversibilidade, o explorador e a auditoria independente. G4, G6 e
D02 seguem bloqueados e D03 segue F2.

Na janela seguinte entrou o estudo `C5-ARTIFACT/1` (F2 exploratório, com plano, referência,
código e testes gravados antes de abrir qualquer desfecho). A triagem leu 213 registros públicos:
5 séries de retina inteira elegíveis, 207 excluídas com motivo e 1 retida para o dono
(GSE281959). Em Rpe65-/- (duas séries, quatro contrastes) os transcritos de fototransdução de
cone caem e os marcadores de cone caem na mesma medida: veredito `ARTIFACT` (artefato) nos
quatro, em acordo com o que os autores da série GSE3249 já haviam escrito em 2006 (perda precoce
de cones). Em rd10 e em P23H os transcritos de cone não estão mais baixos por milhão, porque a
perda de bastonetes aumenta a fração de tudo o que resta: veredito `INDETERMINATE`
(indeterminado) nos três. Nenhum contraste sustenta uma queda dentro dos cones sobreviventes, e
nenhum a exclui. Tecido inteiro não distingue menos cones de cones com menos transcritos, e três
dos quatro marcadores são genes da própria cascata do cone. Nada disso é achado novo: o ajuste e
a leitura dos arrays Rpe65-/- já estavam publicados, e a novidade desta forma entre séries é
desconhecida. D02 segue bloqueado.

Em 2027-01-01 entrou o estudo `C5-SORTED/1` (F2 exploratório, rotulado 'strain-confounded F2';
plano, código e testes gravados e enviados antes de ler qualquer contagem). Em cones separados
fisicamente por FACS (1.000 por retina; seis retinas rd1 em fundo FVB contra seis retinas BALB/c
selvagens, em P21), a regra fixa devolveu o veredito `LOWER` (mais baixo) nas duas escalas:
diferença de -0,203 log2 no escore primário (p exato 1/231) e de -0,286 na escala co-primária
(p exato 1/462). O resultado é frágil e não é uma descoberta. A diferença é o saldo de diferenças
grandes e opostas entre genes (Opn1sw -2,418; Pde6c +3,172), e o sinal se inverte sem Opn1sw.
Linhagem e genótipo não podem ser separados, porque as séries não têm cones FVB selvagens. Em rd1
a degeneração dos cones já está em curso em P21: nada aqui mostra um estado anterior à morte dos
cones nem fala de reversibilidade. O estudo não satisfaz nenhum requisito de G4, G6 ou D02, que
seguem bloqueados. A novidade do contraste em cones separados ficou como `unknown`
(desconhecida): nenhuma comparação desse tipo foi encontrada, mas as buscas em texto completo
(PMC, Europe PMC) e no GEO foram recusadas pelo proxy da sessão e estão registradas como bloqueio.

Mais tarde no mesmo dia, com os dois hosts liberados pelo dono, as três buscas recusadas foram
executadas como adendo `C5-SORTED/1-A1`: onze consultas fixas, 22 registros do GEO e 1.023
artigos do PMC e do Europe PMC, dos quais 857 têm texto aberto, lido por padrão. Em 50 deles um
modelo de RP aparece ao lado de cones separados ou purificados, e nenhum relata um transcriptoma
de cones separados que compare um modelo de RP com o selvagem, além das duas séries lidas aqui.
O rótulo continua `unknown`: 166 artigos estão fora do acervo aberto e foram julgados só pelo
título, os textos abertos foram lidos por padrão e não por inteiro, e figuras e suplementos não
foram lidos. O adendo acrescenta um registro próximo que as notas da execução não listavam
(PMID 32842706) e duas comparações publicadas que não apontam na mesma direção (PMID 40171489,
PMID 39389360). Ele não altera nenhum número, veredito ou gate. Detalhes em
[`SORTED_CONES_ADDENDUM.md`](SORTED_CONES_ADDENDUM.md).
