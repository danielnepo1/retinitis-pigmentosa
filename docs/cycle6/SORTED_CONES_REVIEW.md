# C6-INFLUENCE/1: what the sorted-cone result depends on

Grade F2, exploratory and post hoc. The result of C5-SORTED/1 was known before any of this was planned. Nothing here is an
independent pre-registration, and nothing here changes a verdict: none: this plan gives no verdict and changes none. C5-SORTED/1 stays LOWER, strain-confounded F2.

Contrast: rd1 (FVB) P21 minus BALB/c P21, 6 retinas against 6. Unit: retina. Plan: `manifests/cycle6/plans/C6-INFLUENCE-1.json`.
Result: `manifests/cycle6/results/C6-INFLUENCE-1.json`.

The recorded numbers were first recomputed from the 19 pinned files by separate code: 1081 of 1081 values match
(`docs/cycle6/AUDIT.md`).

## The design cannot separate genotype from strain

genotype, strain and series are the same column. The design matrix (intercept, genotype, strain, series) has rank
2 of 4. Estimable: one difference between the two groups, which is genotype, strain and series together.
No wild-type FVB cone is in these series. This is not a test of the FVB background.

## I1. The mean hides opposite movements of single genes

| Gene | rd1 minus BALB/c (log2) | Contribution to the primary score | Share of the absolute sum |
|---|---|---|---|
| Gnat2 | -0.960 | -0.160 | 12% |
| Cnga3 | +0.096 | +0.016 | 1% |
| Pde6c | +3.172 | +0.529 | 41% |
| Opn1mw | -0.061 | -0.010 | 1% |
| Opn1sw | -2.418 | -0.403 | 31% |
| Guca1b | -1.049 | -0.175 | 14% |

## I2 and I3. The sign depends on which genes are in the panel

Of the 63 non-empty subsets of the six genes, 41 give a primary
difference below zero and 22 do not
(42 below zero on the co-primary scale).

| Panel declared in the plan | Genes | Primary | p (Holm of 10) | Co-primary | p (Holm of 10) |
|---|---|---|---|---|---|
| all_six | Gnat2, Cnga3, Pde6c, Opn1mw, Opn1sw, Guca1b | -0.203 | 5/231 | -0.286 | 5/231 |
| cascade_core | Gnat2, Cnga3, Pde6c | +0.769 | 5/231 | +0.686 | 5/231 |
| without_Opn1sw | Gnat2, Cnga3, Pde6c, Opn1mw, Guca1b | +0.240 | 5/231 | +0.157 | 5/231 |
| without_Pde6c | Gnat2, Cnga3, Opn1mw, Opn1sw, Guca1b | -0.878 | 5/231 | -0.961 | 5/231 |
| without_opsins | Gnat2, Cnga3, Pde6c, Guca1b | +0.315 | 5/231 | +0.232 | 5/231 |

With six retinas against six and complete separation, the exact test gives its smallest p in either direction. The same two
groups are "significantly lower" with one panel and "significantly higher" with another. The p value says that the groups
differ. It does not say in which direction cone phototransduction moved.

## I4. The sign does not depend on which retinas are in

| Removal | Removals | Primary at or above zero | Range of the primary difference |
|---|---|---|---|
| one of each group | 36 | 0 | -0.252 to -0.161 |
| one retina | 12 | 0 | -0.231 to -0.181 |
| two retinas | 66 | 0 | -0.252 to -0.160 |

## I5. Single genes (Holm over the 12 genes of the plan)

| Gene | rd1 minus BALB/c (log2) | p | p (Holm of 12) |
|---|---|---|---|
| Gnat2 | -0.960 | 1/462 | 2/77 |
| Cnga3 | +0.096 | 7/33 | 7/33 |
| Pde6c | +3.172 | 1/462 | 2/77 |
| Opn1mw | -0.061 | 19/231 | 38/231 |
| Opn1sw | -2.418 | 1/462 | 2/77 |
| Guca1b | -1.049 | 1/462 | 2/77 |
| Arr3 | +0.506 | 1/462 | 2/77 |
| Rxrg | -0.340 | 1/231 | 2/77 |
| Rho | -2.777 | 1/462 | 2/77 |
| Gnat1 | -5.218 | 1/462 | 2/77 |
| Pde6b | -3.866 | 1/462 | 2/77 |
| Nrl | -3.495 | 1/462 | 2/77 |

## I6 to I9. Ranks, opsin mix, identity genes, rod carry-over

- Ranks instead of levels: primary p 1/231, co-primary p 1/462.
- Opsin mix (Opn1sw minus Opn1mw, log2): difference -2.357, p 1/462.
  The two groups differ in the balance of the two opsins, which differs between mouse strains and between retinal regions.
- The co-primary score divides by two identity genes that move in opposite directions: Arr3 +0.506,
  Rxrg -0.340. With Arr3 alone the co-primary difference is
  -0.709 (p 1/462);
  with Rxrg alone it is +0.137
  (p 113/462).
- Rod transcripts in the sorted fraction: the rod score differs by -3.839
  (p 1/462). The wild-type libraries carry far more rod RNA, as expected when the
  mutant retina has lost its rods. A difference in carry-over is a difference in what was measured.

## I10. How far apart are two wild-type groups?

C57BL/6J P35 (3 retinas) minus BALB/c P21 (6 retinas): two wild-type groups of one series that differ in strain and age

| Measure | rd1 minus BALB/c | C57BL/6J P35 minus BALB/c P21 | p of the wild-type difference | Reading (rule fixed beforehand) |
|---|---|---|---|---|
| Gnat2 | -0.960 | +0.386 | 2/21 | BEYOND_WILD_TYPE_RANGE |
| Cnga3 | +0.096 | +0.071 | 13/21 | WITHIN_WILD_TYPE_RANGE |
| Pde6c | +3.172 | +2.575 | 1/42 | WITHIN_WILD_TYPE_RANGE |
| Opn1mw | -0.061 | +1.127 | 1/42 | BEYOND_WILD_TYPE_RANGE |
| Opn1sw | -2.418 | -0.048 | 37/42 | BEYOND_WILD_TYPE_RANGE |
| Guca1b | -1.049 | +1.038 | 1/42 | BEYOND_WILD_TYPE_RANGE |
| Arr3 | +0.506 | +0.911 | 1/42 | WITHIN_WILD_TYPE_RANGE |
| Rxrg | -0.340 | +0.379 | 1/6 | BEYOND_WILD_TYPE_RANGE |
| Rho | -2.777 | +1.017 | 23/42 | BEYOND_WILD_TYPE_RANGE |
| Gnat1 | -5.218 | +0.839 | 23/42 | BEYOND_WILD_TYPE_RANGE |
| Pde6b | -3.866 | +0.774 | 9/14 | BEYOND_WILD_TYPE_RANGE |
| Nrl | -3.495 | +0.749 | 23/42 | BEYOND_WILD_TYPE_RANGE |
| primary | -0.203 | +0.858 | 1/42 | BEYOND_WILD_TYPE_RANGE |
| co_primary | -0.286 | +0.213 | 1/21 | BEYOND_WILD_TYPE_RANGE |
| identity | +0.083 | +0.645 | 1/42 | WITHIN_WILD_TYPE_RANGE |
| rod | -3.839 | +0.845 | 4/7 | BEYOND_WILD_TYPE_RANGE |

Reading rule, fixed in the plan before the run: `WITHIN_WILD_TYPE_RANGE` when the wild-type difference has the same sign and
at least half the size of the rd1 difference. Two observations follow. The rise of Pde6c in rd1 is matched by a rise of
similar size between two wild-type groups, so on these data it cannot be told apart from strain or age. And, noticed after
the run and therefore post hoc: the primary score differs between the two wild-type groups by more, in absolute size, than
it differs between rd1 and BALB/c.

## The unit: both groups paired (review comment 5114912198)

The record checked what happens if the two retinas of a mouse are merged in one group at a time. With both groups merged
into {'case': 3, 'control': 3} supposed mice each there are 225 ways to pair and 20 assignments. Every
pairing gives p = 1/10; none is below 1/20. With three mice in each group the smallest two-sided p is 1/10, so no pairing can reach 1/20. If each mouse gave two retinas to both groups, the registered threshold is out of reach.

## Second model (descriptive)

Rho-/- P90 (4) minus C57BL/6J P35 (3). Age and genotype differ together. Descriptive only.

| Gene | Rho-/- minus C57BL/6J (log2) | p | Smallest attainable p |
|---|---|---|---|
| Gnat2 | -1.358 | 2/35 | 2/35 |
| Cnga3 | -0.380 | 4/35 | 2/35 |
| Pde6c | -1.845 | 2/35 | 2/35 |
| Opn1mw | -0.928 | 2/35 | 2/35 |
| Opn1sw | -3.083 | 2/35 | 2/35 |
| Guca1b | -2.124 | 2/35 | 2/35 |
| Arr3 | -0.747 | 4/35 | 2/35 |
| Rxrg | -0.986 | 4/35 | 2/35 |
| Rho | -8.885 | 2/35 | 2/35 |
| Gnat1 | -2.984 | 2/35 | 2/35 |
| Pde6b | -2.783 | 2/35 | 2/35 |
| Nrl | -3.505 | 2/35 | 2/35 |

In this model Pde6c is lower, not higher. The two models do not share a direction for Pde6c.

## What pull request 24 had already published, and what is new here

Already in the record of C5-SORTED/1: the difference of each gene, the six leave-one-gene-out readings, the leave-one-retina-out
readings, and the pairing of one group at a time. New in this plan: the contribution and share of each gene, all 63 gene
subsets, the five declared panels with Holm, the removal of two retinas, ranks, the opsin balance, the two identity genes
taken apart, the rod score, the wild-type yardstick, the rank of the design, and the pairing of both groups at once.

## Summary tokens of the plan

| Token | Value |
|---|---|
| FRAGILE_TO_GENES | {"co_primary": true, "primary": true} |
| MIXED_DIRECTIONS | true |
| OPSIN_DEPENDENT | true |
| STABLE_TO_RETINAS | {"co_primary": true, "primary": true} |

## What can and cannot be said

Can be said: the recorded arithmetic is reproduced; the six-gene mean is lower in the rd1 libraries than in the BALB/c
libraries; that sign is stable to the removal of retinas and is not stable to the choice of genes; it rests on Opn1sw, Gnat2
and Guca1b being lower while Pde6c is much higher.

Cannot be said from these data: that cone phototransduction is reduced by the rd1 mutation; that Pde6c rises as a
compensation; that any of this holds per cell; that it concerns function. Genotype, strain, series and rod carry-over change
together, the unit may be the mouse and not the retina, and RNA in a sorted fraction is not a measure of light response.

What would separate the readings: wild-type cones of the FVB background sorted by the same protocol; the animal of each
retina; counts per cell for the opsin classes; a paired functional measurement.
