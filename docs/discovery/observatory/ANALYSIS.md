# What changes when mixed calls enter a cone RNA panel?

30 December 2026 UTC · Exploratory calculations on exposed aggregates · `clinical_n = 0`

**Gnat2 shifted lower than either comparator in every one of eight selections.**
The two comparators changed places whenever the selection included calls labeled
mixed by the primary rule. Even the *direction* of the change in the Gnat2 gap
depends on which comparator is used. These are differences in relative RNA in
the same four mice. The [original study already described reduced Gnat2](../cycle3/SINGLECELL.md#L15).
The new question is which comparisons survive changes of labels and weighting.

[Arithmetic](../../../retina_discovery/observatory_analysis.py#L33) ·
[Tests](../../../tests/observatory/test_analysis.py#L20) ·
[Source grid](../../../manifests/discovery/cycle3/subsets.json#L9) ·
[Earlier sign question](../cycle3/DISCORDANCE.md#L98) · [Separate arithmetic review](REVIEW.md#L1)

## OBS-D03-1 · F2 post hoc

In GSE183206, the unit is a P21 mouse with two retinas pooled, two mice per arm.
Litter independence is unresolved. All comparisons use the same animals and
overlapping selections. See the [linkage](../cycle3/SINGLECELL.md#L23),
[coverage rules](../../../manifests/discovery/cycle3/singlecell_protocol.json#L13)
and [litter limit](../CYCLE4_PREREG.md#L79). There is no sampling interval,
significance test or additional replication here.

Use [the E4 factorial](../../../manifests/discovery/cycle3/subsets_protocol.json#L4)
unchanged. Keep alternate rod calls fixed. Start with shared cone calls. Among
the other alternate cones, include or exclude each entire primary category
(unassigned, mixed, rod). For each gene, the shift is rd10 minus WT in log₂
pooled RNA fraction, with equal mouse weights. Write **G, C, P** for Gnat2,
Cnga3 and Pde6c. The [reconstruction](../../../retina_discovery/observatory_analysis.py#L45)
checks both stored summaries against the gene shifts.

- **D** = fixed rod panel − (G + C + P)/3. A positive D means the cone panel shifted lower.
- **S** = G − (C + P)/2. A negative S means Gnat2 shifted lower than the average comparator.
- **GC, GP, CP** in the JSON denote G − C, G − P and C − P.

### The largest contributions differ by endpoint

The [factorial calculation](../../../retina_discovery/observatory_analysis.py#L74)
averages a category's incremental change over all six orders of adding the three
categories. This is the Shapley allocation of the full shift from shared to all
alternate cones. For each nonempty set T, form the alternating sum of the values
at its subsets V, weighted by (−1) raised to the number of elements in T absent
from V. Divide this term equally among the members of T. Each member arrives
last equally often. A [separate enumeration](../../../tests/observatory/test_analysis.py#L51)
uses stored decimal values as fractions.

| Added category | Change in D | Change in S | Change in G − C | Change in G − P |
|---|---:|---:|---:|---:|
| Unassigned | +0.254978 | +0.028821 | +0.034853 | +0.022789 |
| Mixed | +0.116082 | +0.108097 | +0.234719 | −0.018525 |
| Rod | +0.079701 | +0.000312 | −0.000777 | +0.001401 |
| Total before rounding | +0.450762 | +0.137231 | +0.268795 | +0.005666 |

Adding up the three single additions to the empty background would predict a
D change of +0.734261. The pair and triple terms together subtract 0.283500.
These interactions describe pooling and selection. They carry no causal attribution.
As a check without order averaging, [compare two possible additions](../../../retina_discovery/observatory_analysis.py#L109)
to the same background, with the third category present or absent. Unassigned
always moves D most positively, mixed moves S most positively and rod comes
last for each. The closest pairwise differences are only 0.017685 and 0.024180.

### A comparator can reverse the effect of adding mixed calls

[Pair each selection](../../../retina_discovery/observatory_analysis.py#L93)
without mixed calls to its counterpart with them. Across the four pairs, C − P
moves from **+0.131652 to +0.148435** before inclusion to **−0.118978 to
−0.107277** afterward. G − C increases by 0.228433–0.241259, while G − P
decreases by 0.014329–0.022197. Both Gnat2 contrasts stay negative.

For any weight 0 ≤ w ≤ 1, use S(w) = w(G − C) + (1 − w)(G − P).
The two endpoint values bound the entire line. Its change on adding mixed
calls crosses zero at −Δ(G − P) / [Δ(G − C) − Δ(G − P)]. The four crossings
range from **5.61% to 8.86%** weight on Cnga3. Below every crossing the gap
widens. Above every crossing it narrows. This post hoc sweep leaves the
original equal-weight endpoint intact.

### How much error would permit a tie?

Allow any simultaneous errors up to ±ε in each gene's **group shift** in
each selection. The rod panel has one shared error bounded by ε. This box
allows arbitrary signs, even combinations that shared captures may prevent.
For a linear contrast the largest error is ε times the sum of the absolute
coefficients. This factor is two for each single ratio or D. It is four for
a difference of ratios across selections, and two for a difference of D values
because the shared rod term cancels. Divide the smallest absolute gap by that
factor. Strict signs hold **below** the unrounded thresholds. A tie is attainable
at the boundary within this box. See the [calculation](../../../retina_discovery/observatory_analysis.py#L121)
and [exhaustive error signs](../../../tests/observatory/test_analysis.py#L101).

| First failure anywhere in the grid | ε in log₂ units |
|---|---:|
| Opposite directions of mixed-call changes in G − C and G − P | 0.003582 |
| Category ordering on S in matched comparisons | 0.006045 |
| Sign of D | 0.007108 |
| Category ordering on D in matched comparisons | 0.008842 |
| Sign of C − P | 0.053639 |
| Gnat2 below every convex log comparator | 0.384128 |
| Negative equal-weight S | 0.413872 |

For example, the [unassigned plus mixed row](../../../manifests/discovery/cycle3/subsets.json#L107)
has G − C = −0.768256. Moving G up and C down by 0.384128 each nearly
erases this gap. An [offset shared by all three cone genes](../../../tests/observatory/test_analysis.py#L74)
moves D but cancels from every cone ratio. Unchanged category profiles give
zero allocation. These are algebra checks. They assume no independence between
selections and estimate no assay error, probability of reversal or biological margin.

## OBS-D04-1 · F2 comparison with a control reference

Could mixture changes span the comparator reversal? Use the [two regional means](../../../manifests/discovery/cycle3/regional.json#L36)
and [four opsin strata](../../../manifests/discovery/cycle3/regional.json#L88)
of GSE203481. These are cell-weighted SMART-Seq CPM means of 48 P21
reporter-control cones. The independent animal count and cell-to-animal map
are [unknown](../cycle3/REGIONAL.md#L13). The opsin groups split each region
by within-region rank, as [defined earlier](../cycle3/REGIONAL.md#L42).

For positive profile means aᵢ, bᵢ, a ratio of mixtures Σwᵢaᵢ / Σwᵢbᵢ is a
weighted average of aᵢ/bᵢ with weights proportional to wᵢbᵢ. Mixing the two
extreme profiles reaches every intermediate ratio. The largest possible
difference of log ratios is the log₂ span across the profiles. To realize
multiple shifts with a common baseline, the span must cover the range of
those shifts **and zero**. This is sufficient for one ratio when each
comparison can choose its weights freely. [The test](../../../retina_discovery/observatory_analysis.py#L211)
uses the magnitudes of the shifts. Any positive span can produce a sign reversal
of sufficiently small magnitude.

| Ratio | Two regions | Four strata | Smallest absolute E4 shift | Span needed for all eight with one baseline |
|---|---:|---:|---:|---:|
| Gnat2 / Cnga3 | 0.098179 | 0.472124 | 0.768256 | 1.039483 |
| Gnat2 / Pde6c | 0.099547 | 0.328165 | 0.865036 | 0.907462 |
| Cnga3 / Pde6c | 0.001368 | 0.654599 | 0.107277 | 0.267413 |

**Two separate reweightings suffice for the observed Cnga3/Pde6c reversal.** Use only
the inferior low and high profiles and weight the latter by 0.448978 for the
baseline. Weights 0.681632 and 0.288690 reproduce the shared-only and
mixed-added shifts of +0.146350 and −0.109238, respectively. For profiles
(c₀,p₀), (c₁,p₁) and target ratio q, solve for the high weight as
(qp₀ − c₀) / [(c₁ − c₀) − q(p₁ − p₀)]. The [eight constructed weights](../../../retina_discovery/observatory_analysis.py#L233)
use a common geometric midpoint ratio for the baseline. Dropping any one of
the four strata still leaves a span of at least 0.329385, sufficient with a
[reselected common baseline](../../../tests/observatory/test_analysis.py#L189).

A joint fit would require the same mixture weights for all genes within a
selection, consistent with nested captures and linked animal measurements.
Either Gnat2 gap alone already exceeds its entire fixed-profile span. Hence
these profiles cannot fit all ratios together. The constructed weights have
no observed animal linkage. Differences in technology, expression, stage,
selection and RNA yield preclude calibration across studies. This exercise
cannot bound diseased mixtures or assign a fraction of the deficit to them.

## OBS-D02-1 · F1 synthetic design, biological D02 BLOCKED

How much shared bias could a second assay tolerate? Extend the [earlier shared-bias model](../cycle3/D02.md#L15)
with a fractional loading λ and a separate offset d. All quantities below
are illustrative group contrasts in log₂ units. No D03 values enter the
[calculation](../../../retina_discovery/observatory_analysis.py#L154).

- H = R + B + eₕ is bulk minus the independent count contrast.
- X = R + λB + d + eₓ is a second estimate on the same absolute per-class scale.
- R = U + M splits the per-class residual into within-stratum and mixture terms
  at a fixed reference. B is differential bias. Assume 0 ≤ λ ≤ L < 1,
  absolute errors at most a each, absolute offset at most b and |M| ≤ m.
  The error bound for H covers the paired difference as a whole. Separate
  errors in bulk and counts can accumulate, as the [review](REVIEW.md#L76) illustrates.

Take **H = −1, X = −5/8**. With zero errors and offset, two explanations give
exactly those readings. One has R = −1/2, B = −1/2 and λ = 1/4. The other
has R = 0, B = −1 and λ = 5/8. More precise readings alone cannot select one.

At fixed λ the center of the possible R range is (X − λH)/(1 − λ) with
radius [a(1 + λ) + b]/(1 − λ). Each endpoint is monotone or constant
in λ, so take the minimum lower and maximum upper endpoints at 0 and L.
Opposite signs of reading errors attain the extremes. Expand this range by
m on both sides for U. These are sharp ranges for the stated simultaneous
box. A model allowing a freely varying second bias would lose this constraint.

| L | b | R with a = 1/16 | U with m = 1/8 |
|---:|---:|---:|---:|
| 0 | 0 | [−0.6875, −0.5625] | [−0.8125, −0.4375] |
| 1/4 | 0 | [−0.6875, −0.3958] | [−0.8125, −0.2708] |
| 1/2 | 0 | [−0.6875, −0.0625] | [−0.8125, +0.0625] |
| 9/17 | 0 | [−0.6875, 0] | [−0.8125, +0.1250] |
| 3/4 | 0 | [−0.6875, +0.9375] | [−0.8125, +1.0625] |
| 1/2 | 1/32 | [−0.71875, 0] | [−0.84375, +0.1250] |
| 1/2 | 1/16 | [−0.7500, +0.0625] | [−0.8750, +0.1875] |

With b = 0, **U reaches zero at L = 7/15**, earlier than R at 9/17. At L = 1/2
a second-channel offset bound of only 1/32 allows R = 0. The [boundary checks](../../../tests/observatory/test_analysis.py#L147)
solve for B first and test both sides of each threshold.

[Negative controls](../../../retina_discovery/observatory_analysis.py#L190)
at L = 1/2 and b = 0 admit R = 0 for both no change (H = X = 0) and pure bias
(H = −1, X = −1/2). If λ is exactly one and d is zero, equal readings leave
R unbounded. A gap greater than 2a instead contradicts the shared-bias model
or the measurement bounds. The illustrated gap of 3/8 exceeds 2a = 1/8.

## What would distinguish the explanations?

The highest priority is a separately calibrated, registered study in new P21
rd10 and WT mice, with independently identified cones and linked regional
counts. Preserve the [animal, litter, batch and pairing rules](../cycle3/D02.md#L96).
Measure all six rod and cone targets on an absolute scale in intact registered
fields and in matched captured material. Use orthogonal identity, background
controls and independently assigned subtype weights. Record both rod and cone
numbers and the corresponding bulk panel. Test agreement across modalities
with no-change and known-shift controls in disjoint calibration animals.

1. If weighting intact profiles by independently measured recovery reproduces
   the Cnga3/Pde6c reversal and common weighting removes it, selection remains
   plausible. Persistence with adequate common support challenges that specific
   explanation. A precise absence of lower absolute Gnat2 in matched strata
   challenges a numerator-loss interpretation even if its relative shift persists.
2. Prefer an independent absolute reference for X. Establish bounds on λ, d
   and joint measurement errors across relevant batches before evaluating R.
   Block if the two assays target different quantities, if common support fails
   or if calibration cannot transfer. Freeze a justified positive repeatability
   margin, precision and replication rule before access. A reproducible residual
   outside that margin would challenge [composition alone](../../../manifests/discovery/questions.json#L21).
   Separating U from M requires independent stratum weights and valid profiles.

These are proposals. The [G4 and G6 contracts](../CYCLE4_PREREG.md#L3)
remain blocked and unchanged. No relative RNA result establishes cell survival,
electrical function, disease mechanism, treatment benefit or human outcomes.

## Reproduce offline

Run from the repository root with CPython 3.12.14 in the [project environment](../VERIFY_CYCLE4.md#L3).
The [report](../../../retina_discovery/observatory_analysis.py#L261) verifies
six pinned local inputs against SHA-256 values at base
`5182aff38d3d1c1f57e6bda351d10bae39f06864`. It uses the standard library,
binary floating point for exposed aggregates and rational arithmetic for the
synthetic design. No random draws or seed.

~~~sh
export PYTHONDONTWRITEBYTECODE=1
python -m retina_discovery.observatory_analysis
python -m unittest discover -s tests/observatory -p test_analysis.py -v
~~~

The [checks](../../../tests/observatory/test_analysis.py#L20) cover source drift,
coverage failures, factorial reconstruction, simultaneous perturbations,
mixture constructions and synthetic controls. No raw sequencing files,
independent custody, biological calibration or new test cohort were checked.
