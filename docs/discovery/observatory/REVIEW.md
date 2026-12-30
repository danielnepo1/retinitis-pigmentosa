# Independent computational review

**The relative Gnat2 contrast survives changes in comparator weights. The order of
the two comparators is sensitive to the cone calls retained.** Both results are
exploratory F2 arithmetic on exposed aggregates. The separate D02 exercise is
synthetic F1. Both have `clinical_n = 0` (`manifests/discovery/cycle3/subsets.json:2–11`,
`scripts/observatory_review.py:112–137`).

## What I ran

Run `python3 -B scripts/observatory_review.py` from the project root. This second
implementation uses the standard library and parses stored decimals as fractions.
It checks the E4 and E3 file digests, E4's parent and protocol, the full subset
grid, group totals, coverage fields, four earlier cone results, fixed rod shift
and panel arithmetic (`scripts/observatory_review.py:1–65`). The aggregate checks
passed at absolute tolerance 10⁻¹² for shifts. This establishes internal
consistency only. The E2 agreement **rod** pool differs from the E4 fixed pool
(`manifests/discovery/cycle3/singlecell.json:160–175,211–226`).

## D03-E4 challenge

Let T (CP in the analysis) be the Cnga3 shift minus the Pde6c shift, in log₂ relative RNA, rd10
minus WT. Each row keeps the common cone calls. “Mixed” means the **primary**
rule classified these additional alternate cone calls as mixed
(`manifests/discovery/cycle3/subsets_protocol.json:3–7`). T was positive
without mixed calls (+0.13165 to +0.14844) and negative with them (−0.11898
to −0.10728). The original E4 question concerned rod minus cone, so this split
was found after exposure. There is no independent prediction here.

| Add one primary category, holding the other two fixed | Range of changes in T over four comparisons |
|---|---:|
| Mixed | −0.25571 to −0.25063 |
| Unassigned | −0.01470 to −0.00950 |
| Rod | +0.00196 to +0.00254 |

**Attempt to break the split.** Add 1/16 to every Cnga3 shift and subtract
1/16 from every Pde6c shift. All eight T values become positive. All paired
changes above stay identical. If each stored gene shift can move separately by
up to ε, T can move by 2ε and its paired difference by 4ε. The first possible
ties occur at ε ≈ 0.053639 for the split and 0.062657 for a mixed decrement
(`manifests/discovery/cycle3/subsets.json:13–205`, `scripts/observatory_review.py:72–105`).

**Attempt to erase selectivity.** A weighted average of two log shifts with
nonnegative weights summing to one lies between them. Subtracting either
endpoint from Gnat2 gives a range of −1.03948 to −0.76826 across the grid.
The closest endpoint is Cnga3 with unassigned and mixed additions. Opposing
errors of ±0.4 there reverse that comparison. The first possible tie needs
ε ≈ 0.384128 with free weights or 0.413872 with equal weights. These are
arithmetic sensitivity limits with no assay calibration or sampling coverage.
Adding an unknown common +1.5 log₂ scale to all three genes would leave the
cone-only ratios intact while making every inferred absolute Gnat2 shift positive
(`manifests/discovery/cycle3/subsets.json:121–129`, `scripts/observatory_review.py:88–109`).

The eight choices overlap in the same two mice per arm. Outcome exclusion
from QC and votes reduces direct leakage. RNA markers can still respond to
genotype. Selection, relative abundance, mixture, doublets and ambient RNA
remain plausible. No causal attribution to mixed cells, biological replication
or functional inference follows (`docs/discovery/cycle3/SINGLECELL.md:23–39,59–77,118–143`).

## D02 challenge

In this synthetic extension of `docs/discovery/cycle3/D02.md:15–34,49–56`,
H = bulk minus independent counts = R + B, X = R + λB + offset and U = R − M.
The readings are H = −1 and X = −5/8. Let 0 ≤ λ ≤ L ≤ 1, |M| ≤ 1/8 and
|offset| ≤ b. Allow ±1/16 on X and the stated radius a on H.
I projected the zero hypotheses directly through X = (1 − λ)R + λH + offset.
For R = 0 set m = 0. For U = 0 allow R = M in [−m,m] with m = 1/8. The
smallest attainable X is −(1 − L)m − L(1 + a) − b. First contact with the
X interval occurs at −9/16 in these examples. Equality already admits zero
(`scripts/observatory_review.py:112–137`).

| Assumption | First L allowing R = 0 | First L allowing U = 0 |
|---|---:|---:|
| a = 1/16, b = 0 | 9/17 | 7/15 |
| a = 1/16, b = 1/8 | 7/17 | 1/3 |
| Separate ±1/16 errors on bulk and counts, a = 1/8, b = 0 | 1/2 | 7/16 |

At λ = 1/2 with b = 0 and a = 1/16, R = −1/16 and B = −1 fit both
readings. M = ±1/8 gives U of opposite signs. Even the exact central readings
allow R = −5/8, 0 or +1/2 at λ = 0, 5/8 or 3/4 respectively. At λ fixed
to 1 the two reading intervals are incompatible for b < 1/4. Allowing λ to
approach 1 from below instead permits arbitrarily large positive R. An
unbounded offset permits any R at λ = 0 (`scripts/observatory_review.py:139–152`).
Biological D02 still needs matched regions, independent counts, calibration
and mixture evidence (`docs/discovery/cycle3/D02.md:96–122,137–151`).

## Additional arithmetic challenges

**A stable sign can have a fragile change.** Averaging over three arrival
positions for each category gives the largest contribution to rod minus cone
for unassigned calls (+0.254978) and to equal-weight selectivity for mixed
calls (+0.108097). For the four mixed additions, the change in the Gnat2 gap
crosses zero at 5.61% to 8.86% weight on Cnga3. For the first addition alone,
opposing errors of just 1/256 on Gnat2 and Pde6c in each of the two selections
can reverse the direction of the change in their gap. The levels stay negative.
These checks agree with the [analysis](ANALYSIS.md#L49) under its error model
(`scripts/observatory_review.py:201–225`, `docs/discovery/observatory/ANALYSIS.md:49–100`).

**D04 range versus a joint fit.** For Cnga3/Pde6c a mixture is a weighted
average of the profile ratios, with weights proportional to each profile's
Pde6c contribution. To reproduce the eight T values with a common baseline
and freely selected comparison weights requires a log₂ span of 0.267413.
Any positive span could give both signs alone. Two fixed regions span 0.001368.
Four opsin strata span 0.654599, or at least 0.329385 after any one omission.
The four-stratum Gnat2/Cnga3 and Gnat2/Pde6c spans of 0.472124 and 0.328165
fall short of every corresponding E4 magnitude
(`manifests/discovery/cycle3/regional.json:20–43,53–59,88–127`,
`scripts/observatory_review.py:155–176`).

**Counterexample to inferring a joint fit.** In a deliberately restrictive
thought experiment, pool equal-weight captures within each arm. Let the old
and added pools independently take any convex mixture of the four fixed
profiles. Hold old totals fixed when adding mixed calls to the unassigned
plus rod selection. Counts go from 1,289 to 1,514 in rd10 and 308 to 367 in
WT (`manifests/discovery/cycle3/subsets.json:131–154,181–205`).

Write c and p for a profile's Cnga3 and Pde6c means, q = c/p, n for old counts
and k for added counts. Minima and maxima are over the four profiles.

* In rd10 the added fraction of total Pde6c is at most
  α = k p_max / (n p_min + k p_max). The fold change in q is at least
  1 − α + α q_min / q_max.
* In WT the fold change in q is at most the maximum over added profiles of
  (1 + k c / (n c_min)) / (1 + k p / (n p_max)). With the old means bounded
  this way, the expression is a ratio of positive affine functions, so its
  maximum occurs at a vertex.

Taking the log₂ of the first bound divided by the second gives ΔT ≥ −0.223333.
The E4 value of −0.250973 falls outside that model. **This only rules out
the toy construction.** E4 averages log ratios by mouse and uses pooled UMIs.
The controls use cell-weighted SMART-Seq CPM with unknown animal linkage.
The pooled-arm bound cannot exclude mixture effects in E4 or diseased cones
(`scripts/observatory_review.py:178–198`, `docs/discovery/cycle3/REGIONAL.md:9–26`,
`docs/discovery/cycle3/DISCORDANCE.md:36–42`).

## Five proposed tests

I reviewed all five graphs and their proposed experiments. Each has seven
roles, an acyclic ordering and a path from cause to function. Acyclicity alone
cannot establish confounder coverage, intervention specificity or identification.
These are design criticisms and conditions for future interpretation
(`scripts/observatory_review.py:270–287`, `docs/discovery/observatory/CAUSAL.md:15–21`).

| Graph | What could mislead the test | Discriminating requirement |
|---|---|---|
| H1 · P23H | Selecting survivors with equal current could hide earlier toxicity. The two assay systems also differ. | Establish overlapping initial pigment and current before evaluating loss. Separate wild-type interference and dark signaling from stress. Keep the assigned groups intact (`docs/discovery/observatory/CAUSAL.md:30–39`). |
| H2 · Cone survival | Relative RNA, glucose use and native current can diverge. Rod preservation, redox and immune effects could change together. | Verify both deficits and selective changes separately. Track early current and later survival of the original cohort, accounting for failed tracking (`docs/discovery/observatory/CAUSAL.md:44–64`). |
| H3 · Capture | Removing unverified calls can erase a reversal before any reweighting. Applying one profile to both sides can manufacture agreement. | Require recurrence in independently verified singlets, withheld prediction and separately standardized captured observations. Failed common support blocks attribution (`docs/discovery/observatory/CAUSAL.md:105–110`). |
| H4 · Rewiring | A smaller decline than in signaling controls can resemble greater reliance on a new route. A recording failure can resemble cell loss. | Require an increase within the rod-loss group at matched nonzero input, larger than in each control. Track viability and current separately (`docs/discovery/observatory/CAUSAL.md:132–145`). |
| H5 · Lineage | Local dependence falling from 2 to 1 while distant dependence falls from 3 to 0 gives a positive interaction of 2. | The revised criteria also require early local equivalence to zero, a positive late effect and a positive local change. Check reversibility, lineage identity and intact host function (`docs/discovery/observatory/CAUSAL.md:159–171`). |

## Local evidence and citation audit

The 18 imported PMIDs match the recorded order. Together with 20 contextual
papers and the OCT-980 registry entry they appear in 40 evidence records.
All five graphs' cited PMIDs link to relevant records. I checked available
local CSV titles, DOIs and PMC identifiers and historical PMID pointers.
The access receipts distinguish 24 targeted PMC extractions from 14
abstract-only records. These counts describe access and indexing. They give
no independent sample size or assurance of exhaustive search
(`manifests/discovery/observatory/import.json:8–32,96–97`,
`manifests/discovery/observatory/sources.json:1–1469`,
`scripts/observatory_review.py:228–287`).

* The rd10 publication, TREM2 RNA analysis, D03 and E4 reuse GSE183206.
  The TREM2 perturbations address a separate question. The RPE65 follow-up
  reuses the randomized cohort, with no untreated comparison after year one
  (`manifests/discovery/observatory/evidence.json:41–82,123–203,395–446,1570–1623`,
  `data/evidence.csv:2–3`). Neither reuse counts as independent replication.
* I recalculated 9/23 discordant RHO substitutions among 34 at 33 positions.
  Five persist under the historical marginal bounds. The selected panel
  cannot assign toxicity (`results/phase5_ext/rho/pairs.csv:1–35`,
  `docs/phase5/continuation/RHO.md:23–29`). D01's absolute errors remain
  2.0154 for transfer and 0.2759 for zero. The verdict remains **REFUTED**
  (`manifests/discovery/result.json:11–39,69`, `docs/discovery/CYCLE4_PREREG.md:217`).
* The NXNL1 median ordering changes across atlases. Totals cannot resolve the
  two isoforms (`gene-expression/expression.csv:281,629,4695,4874`,
  `gene-expression/README.md:12`). IDUA's regional sign changes when a
  higher floor removes one donor pair (`results/phase5_ext/lysosome/contrasts.csv:2,18`).
  The OCT-980 registry reports planned enrollment and no posted results in
  this snapshot. Chen S02 and the OCT-980 response matrix remain blocked
  (`manifests/discovery/observatory/sources.json:1447–1469`,
  `docs/phase5/continuation/PENDING_ACCESS.md:9–11`).
* The anti-Prox1 minus control acuity difference shrank from +0.1223 at P35
  to +0.0017 at P60. Those group means cannot supply a paired slope
  (`results/phase5/glia/prox1_acuity.csv:3–5`, `docs/phase5/GLIA_RNA.md:71`).
  Graft persistence, goggle-assisted performance and genotype-specific
  mobility benefit have different endpoints. None establishes new-cell
  transmission in H5 (`docs/phase5/CLINICAL.md:27–29`,
  `docs/phase5/continuation/CLINICAL.md:20–32`, `data/evidence.csv:2–3`).

## What remains unchecked

This was an independent computational check in the same workspace. No new
retrieval of the public share, papers or trial records, verification of their
external digests, source matrix replay, tissue or label authentication,
independent animal test, measurement calibration or clinical evaluation.
No F3 or F4 promotion (`docs/discovery/CYCLE4_PREREG.md:217–219`). Cycle 4 remains separate.
G4 lacks pre-aggregation inputs and controls. G6 lacks a verified independent
reserve (`docs/discovery/CYCLE4_PREREG.md:3–6,90–111,144–168`).
