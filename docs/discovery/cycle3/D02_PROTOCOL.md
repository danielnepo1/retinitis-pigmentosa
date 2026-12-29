# D02-F1-C3 · Synthetic discrimination protocol v1

2026-12-28 UTC · Base `baa4b3947c3aba157a94c667d43bb94c0d861bdf` · F1 · clinical_n = 0

This local design exercise extends [the D02 model](../COMPOSITION.md#L29).
D01, D03 and D03-E1 were known. No observations are fitted or withheld. No
external timestamp, prospective test, choice of biological margin or animal
sample size. Inputs are specified here. Arithmetic uses synthetic group
contrasts in log₂ units, with no physiological scale and no random draws.

## Decomposition and measurements

Keep the [six genes and equal log weights](../PROTOCOL.md#L11). C denotes
the contrast of log₂ rod/cone number ratios. Split R into U + M, where M is
the change predicted by reweighting fixed WT stratum-specific mean abundances
within each class using mutant versus WT frequencies. Reweight each gene on
the linear scale before taking logs, then compute the panel contrast. U is
the remaining contrast at mutant weights. This assigns interaction to U.
Changes in stratum definition or loss of overlap undermine the interpretation.
B is differential measurement bias. Use five nested sets of observations.

| Add one channel at a time | Exact reading |
|---|---|
| Bulk Y | C + U + M + B |
| Independent count contrast K | C |
| Class RNA X, adversarial shared bias | U + M + B |
| Independent bias measurement Z | B |
| Independently estimated mixture contrast W | M |

Calculate row rank and check whether adding each latent coordinate or R
increases it. A target already in the row span is unique with exact readings.
Record every exact collision among these five fixed templates.

| ID | Synthetic cause | C | U | M | B |
|---|---|---:|---:|---:|---:|
| A | Relative rod loss alone | −1 | 0 | 0 | 0 |
| B | Selective regulation alone | 0 | −1 | 0 | 0 |
| C | Disease-dependent capture alone | 0 | 0 | 0 | −1 |
| D | Stratum mixture alone | 0 | 0 | −1 | 0 |
| E | Combination | −0.5 | −0.25 | −0.125 | −0.125 |

These model the aggregate panel. For example, a change of −3 in just one
rod gene gives U = −1. No expression values from D03 enter these scenarios.

## Error stress, abstention and coverage

For each design and truth, enumerate the Cartesian product of errors from
{−e, 0, +e} over its channels. Deduplicate zero. Use (true radius e, assumed
radius a) = (0,0), (⅛,⅛), (¼,¼), (½,½), (½,¼). Include a template when
every absolute discrepancy is at most a. Report sole correct and incorrect
calls, abstentions split into ambiguity and empty set, and coverage (true
template included) over all grid points. For designs with K and Z also
check coverage of R by [Y − K − Z − 3a, Y − K − Z + 3a], using the observed
channels. This presumes an error bound on each individual contrast. Grid
frequencies imply no sampling probabilities.

For a separate illustration of [the paired rule](../COMPOSITION.md#L60),
use a synthetic paired Y − K interval [−0.625, −0.375] about case E's
expected difference. Vary the symmetric B radius over 0.125 and 0.5.
Set no margin, with controls unverified. No biological decision is possible.

## Design precision only

For two independent equal arms with known common SD σ of the within-unit
difference, tabulate the normal approximation with 1.96 as multiplier.
Target total half-width H/σ in {1, ½, ¼}. Allow a fixed calibration uncertainty
half-width b/H in {0, ½, 1}. Find the smallest integer n per arm satisfying
1.96 σ √(2/n) + b ≤ H, or report infeasibility. No power or equivalence
target is implied. See [analysis and limitations](D02.md).
