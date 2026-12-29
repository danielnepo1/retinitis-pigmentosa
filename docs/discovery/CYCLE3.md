# Retina Discovery · Cycle 3

28 December 2026 UTC · v1 · base baa4b3947c3aba157a94c667d43bb94c0d861bdf · audit edition

**The ordering of rod and cone RNA changes is sensitive to how cells are called.**
The Gnat2 ratio remains lower under the evaluable alternatives. Those statements concern
captured populations. There is no direct measurement here of which cells died, whether a
surviving cell changed, or when a light response failed.

[Verification](VERIFY.md) · [Portuguese brief](cycle3/audit/Summary-for-Daniel.pt-BR.pdf) · [handoff](cycle3/HANDOFF.md) · [shared provenance](../../manifests/discovery/cycle3/provenance.json#L1)

## Decision sequence

Audit → authenticate D03 and independently reproduce → compare locked alternate calls (E2) →
remove overlaps under a separate local plan (E3) → enumerate category subsets (E4). In parallel, check background inputs, screen
metadata, reproduce the disclosed control mixture and run a synthetic D02 design comparison.
Evidence review → linked hypotheses → Matrix checks. Only a verified independent reserve would
activate a separately registered test. No such branch opened.

| Work | Evidence | Decision |
|---|---|---|
| [Historical D03 and E1](cycle3/SINGLECELL.md#L11) | F2 arithmetic reproduction | Exact JSON replay. Separate integer accumulation and rational products agree within 2.23×10⁻¹⁵ log₂. Same data. |
| [D03-E2](cycle3/SINGLECELL.md#L57) | New post hoc F2 | Changing class definitions reversed the panel ranking. Neither definition has external identity validation. |
| [D03-E3](cycle3/DISCORDANCE.md#L3) | New post hoc F2 | Explicit overlap with primary rod calls is unnecessary for the reversal. |
| [C3-A2](cycle3/AMBIENT.md#L3) | Metadata and author tables | No valid ambient reference. Correction BLOCKED. |
| [D04 / C3-R1](cycle3/REGIONAL.md#L1) | F2 reference reproduction and new sensitivities | The restricted geometry falls short. No calibrated disease bound. |
| [C3-COHORTS](cycle3/COHORTS.md#L3) | Metadata screen | No eligible reserve. External evaluation BLOCKED. |
| [D02-F1-C3](cycle3/D02.md#L3) | F1 only | Shared bias leaves models indistinguishable. Biological D02 BLOCKED. |
| [C3-H](cycle3/HYPOTHESES.md#L1) | Hypotheses and prior evidence | Investigate within-region selectivity before attributing a functional mechanism. |

## A · A ranking that changes sign

GSE183206 is P21 rd10 versus WT with two mice per arm. Each mouse contributes one library from
two pooled retinas. Primary rod genes are Gnat1, Cnga1 and Pde6a. Cone genes are Gnat2, Cnga3 and
Pde6c. Compute the panel as the mean log₂ pooled CPM within mouse and class. Subtract the WT
mean from the equally weighted rd10 mean. S compares Gnat with the geometric mean of its two
partners. In every row below the unit is log₂. All eligible mice are required.

| Selection | Rod panel | Cone panel | Rod − cone | Cone S | Cone captures WT / rd10 |
|---|---:|---:|---:|---:|---:|
| Primary | −0.8703 | −0.5240 | −0.3463 | −0.9618 | 167 / 570 |
| Strict QC | −0.6735 | unavailable | unavailable | unavailable | 19 / 133 |
| Opposing marker veto | −0.7896 | unavailable | unavailable | unavailable | 0 / 7 |
| E2 alternate | −0.6322 | −0.9253 | +0.2932 | −0.8291 | 367 / 1514 |
| E2 same-class intersection | −0.6173 | −0.4746 | −0.1427 | −0.9663 | 163 / 533 |
| E3 exclude primary rod calls from alternate cones | −0.6322 | −0.9126 | +0.2805 | −0.8277 | 318 / 1248 |
| E3 also exclude primary mixed | −0.6322 | −0.8475 | +0.2153 | −0.9309 | 259 / 1023 |

The primary rod S was −0.0431. All [historical and E2 estimates and coverage](cycle3/SINGLECELL.md#L67)
are uncorrected. The new E2 label rule requires both Nrl and Nr2e3 in rods, and two of Gngt2,
Pde6h and Cngb3 in cones. It uses different genes from the outcomes, yet their pathway and state
can covary with the panel. E2 changes both arms of the class comparison. The rod shift moves
about +0.2381 and the cone shift about −0.4014. The sum of the first movement and the negative
of the second accounts for the +0.6394 change in ranking up to rounding. This is a selection
sensitivity, without a preferred label set or evidence that cones fail faster than rods.

E3 holds alternate rods fixed. Even after both removals the alternate cone set still includes
96 WT and 490 rd10 primary unassigned captures. Neither removal controls for free RNA, doublets or
state-dependent detection. Even three Müller-associated markers co-occur with rod calls.
The strict and veto results are coverage failures. Two animals per group do not justify a
population interval from thousands of barcodes. No per-mouse results are released.

## A continued · Which disagreements matter?

[D03-E4](cycle3/DISCORDANCE.md#L98) tests all eight combinations of adding primary unassigned,
mixed and rod calls among alternate cones. Alternate rods are held fixed. A further local plan
was written after E3. The shared cone set alone gives rod minus cone −0.1576. Adding unassigned
alone gives +0.2153, mixed alone +0.0319 and rod alone +0.0142. Even mixed plus rod without
unassigned gives +0.1310. **No single added category is necessary.** The prediction that only
subsets including unassigned calls would be positive fails. The last two single additions are
close to zero. These are exact signs on a small selected sample, without evidence of population
separation. S ranges from −0.9663 to −0.8277 across these overlapping subsets.
The agreement of arithmetic implementations cannot correct a shared biological misclassification.

## B · Can fixed healthy regional means span that shift?

[D04](cycle3/REGIONAL.md#L13) reproduces the supplied P21 SMART-Seq calculation on 24 inferior
and 24 superior reporter-control cones. The attainable log₂ ratio spans 0.098863, about 10.28%
of the magnitude of the D03-E1 cone S purely as an arithmetic scale comparison. The analytic
extrema and a 100,001-point grid agree. New deletion checks give spans of 0.002976 to 0.195741.
Allowing arbitrary mixtures of four operational opsin strata gives 0.270135. This expands the
range but still falls short under those fixed profiles. Different animals, technologies, total RNA
weights and disease-stage variation prevent interpreting that shortfall as unexplained disease.
Neither calculation tests whether individual rd10 cones change. There is no paired spatial key.

## C · What counts as independent?

[Sixteen candidates](cycle3/COHORTS.md#L17) were reviewed from primary metadata, including eight
additional leads. Nine are for development, three blocked, three excluded and one an exposed
reference. No candidate met all requirements. The absence of repeated BioSample IDs across the
screen cannot rule out shared animals. P23H at PW7 in PRJNA707351 offers a potential generalization
question with four animal labels per arm and technical libraries. Read structure needs reconciliation.
GSE291775 supplies paired lists for a different experiment and lacks WT. PRJNA826720 has a 69/72
literal spatial name match and unresolved nesting. No fuzzy join or cross-model calibration.
GSE281959 outcomes remain unopened. No protocol, forecast or margin was invented to claim a test.
The [old metadata screen](COMPOSITION.md#L9) remains a separate historical view.

## D · Identification before power

The [new F1 comparison](cycle3/D02.md#L14) splits R into within-stratum U and mixture M under
a specified reference. In the constructed examples loss, regulation, bias, mixture and a combination
produce identical Y. Knowing regional counts identifies C. Reading R+B again cannot separate its
terms. Independent bias information identifies or bounds R. Even exact R cannot separate U and M
without another measurement or assumption. Ranks 1, 2, 2, 3, 4 reflect this model only.
With an understated error radius the complete design produces four wrong singleton decisions and
1,206 empty abstentions among 1,215 artificial grid points. These counts carry no disease probabilities.

For a new stage-matched cohort, [pair within animal and region](cycle3/D02.md#L97). Measure
rod and cone counts separately, use independent identity, absolute RNA and recovery controls and
retain the within-class mixture. Pair technical replicates and preserve litter blocks. Then estimate
the interval for Y−C and widen it by the separately calibrated bias range. No biological
[margin, bias range or sample-size rule](cycle3/D02.md#L125) is available. This makes D02 BLOCKED.
A within-margin result could still contain nonzero or opposing changes. More bulk libraries alone
do not identify the missing terms.

## E · Falsifiable priorities and negative register

1. **Test identity first.** Seek the [specific missing files](cycle3/AMBIENT.md#L36) before raw
   reprocessing. Validate cell calls against an independently assigned class and actual background
   controls. Suppress comparisons if any animal fails coverage. Reusing D03 remains F2.
2. **Test selectivity within region.** In previously unexamined P21 rd10 and WT animals, predict lower
   cone S at common regional and subtype weights. A precise replicated nonnegative shift with
   adequate assay controls would contradict that direction. A loss of coverage is inconclusive.
   Determine absolute quantities of all three targets. A relative deficit alone cannot tell
   a lower numerator from higher comparators. Reserve animals and lock margins, controls, precision,
   exclusions and analysis before opening a test.
3. **Ask when native function fails.** Finding a diminished native light response in a tracked
   viable cell before independently verified loss, followed by return in that same cell, would
   most directly separate potentially reversible dysfunction from disappearance or circuit bypass.
   Cross-sectional RNA cannot establish either timing or reversibility. Measure survival and native
   current separately from downstream performance. Do not merge stages or genotypes.

[Nine hypothesis records](cycle3/HYPOTHESES.md#L1) include primary citations, alternative
explanations, falsifiers, assays, confounding and remaining uncertainty. The project’s
[D01 REFUTED result](RESULT.md#L1), [heterogeneity limits](HETEROGENEITY.md#L17), earlier
[negative register](../phase5/continuation/NEGATIVE_RESULTS.md#L3) and [controls](../../negative-results/controls.tsv#L1)
stand. New negatives are the failure of a portable panel ranking and the failed single-category
necessity claims. Coverage failure, absent calibration and lack of a reserve are unresolved tests,
not null effects. The authors already reported Gnat2 down in their data. Its rediscovery and the
supplied regional calculation are separate from the new sensitivities. No F3, F4 or therapeutic
conclusion follows.
