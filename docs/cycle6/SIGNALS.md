# C6-SIGNALS/1: candidate molecular patterns (O01) and discordant genes (O02)

Grade F2, exploratory, post hoc and descriptive. Verdict: none. Plan: `manifests/cycle6/plans/C6-SIGNALS-1.json`.
Tables: `manifests/cycle6/products/O01/signature_candidates.csv`, `manifests/cycle6/products/O02/compensation_evidence.csv`,
`manifests/cycle6/products/O02/rival_explanations.csv`. Machine record: `manifests/cycle6/results/C6-SIGNALS-1.json`.

Wording used throughout: molecular pattern associated with the group; not a signature of function, of recovery, or a validated biomarker.

## O01. Validity sheet

| Question | Answer |
|---|---|
| Outcome that would be recognised outside RNA | Reduced native light response of cones whose viability is documented |
| What would count | A response measured on cones together with a count of living cones in the same unit |
| Pairing unit | The finest unit at which expression, viability and response were all measured |
| Functional level | `BLOCKED_NO_PAIRED_FUNCTION`: no open contrast used here has a light response in the same unit as the RNA |
| Error outside the sample, with and without the panel | `NOT_ESTIMABLE: one study per model and no outcome outside RNA` |
| Classifier | None trained. The four animals of GSE183206 are not used to train anything |

Contexts, each with its own unit and its own confound:

| Context | Unit | n (cases v controls) | How cones were identified | Viability evidence | Confound |
|---|---|---|---|---|---|
| Sorted cones, rd1 (FVB) P21 minus BALB/c P21 | retina (1,000 sorted cones each) | 6 v 6 | FACS of cones labelled by a viral reporter (H2BGFP); no gene of the outcome selects the cells | cells that took up the virus, kept the reporter and survived dissociation; cone survival in the retina was not counted | genotype, strain and series change together |
| Sorted cones, Rho-/- P90 minus C57BL/6J P35 | retina (1,000 sorted cones each) | 4 v 3 | FACS of cones labelled by a viral reporter (H2BGFP); no gene of the outcome selects the cells | cells that took up the virus, kept the reporter and survived dissociation; cone survival in the retina was not counted | genotype and age change together |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 2 months | replicate; animals per replicate not stated in the record | 3 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 4 months | replicate; animals per replicate not stated in the record | 3 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 6 months | replicate; animals per replicate not stated in the record | 3 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE94534, rd10 vs wild type at P30 | sample of two retinas | 3 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE156533, Rho P23H/WT vs wild-type littermates at P90 | whole retina of one mouse, as the record lists sex per sample | 4 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE200621, rd10 with saline vs wild type at P28 | sample; the record does not say what a sample holds | 3 v 3 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Bulk retina, GSE238216, Rpe65-/- vs wild type at P64, base diet | one retina of one mouse | 4 v 4 | none: whole tissue | not measured | a change in whole retina can be a change in the number of cones |
| Single-cell rd10 against wild type (D03), shared cone calls, stored aggregates | mouse (4, one library each) | 2 v 2 | computational calls from expression | cells that survived dissociation and capture | two mice per group; the calls of cones use marker genes of the same cascade |

### Are Arr3 and Rxrg a stable reference?

| Context | Arr3 (log2) | Rxrg (log2) | Gap | Token |
|---|---|---|---|---|
| Bulk retina, GSE156533, Rho P23H/WT vs wild-type littermates at P90 | +0.745 | +0.361 | +0.384 | REFERENCE_CONCORDANT |
| Bulk retina, GSE200621, rd10 with saline vs wild type at P28 | -0.403 | +0.403 | +0.806 | REFERENCE_DISCORDANT |
| Bulk retina, GSE238216, Rpe65-/- vs wild type at P64, base diet | -2.475 | -0.326 | +2.149 | REFERENCE_DISCORDANT |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 2 months | -1.961 | -0.221 | +1.740 | REFERENCE_DISCORDANT |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 4 months | -1.264 | -0.231 | +1.033 | REFERENCE_DISCORDANT |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 6 months | -1.427 | -0.224 | +1.203 | REFERENCE_DISCORDANT |
| Bulk retina, GSE94534, rd10 vs wild type at P30 | +1.636 | +0.271 | +1.365 | REFERENCE_DISCORDANT |
| Single-cell rd10 against wild type (D03), shared cone calls, stored aggregates | n/a | n/a | n/a | NOT_COMPUTABLE |
| Sorted cones, Rho-/- P90 minus C57BL/6J P35 | -0.747 | -0.986 | +0.238 | REFERENCE_CONCORDANT |
| Sorted cones, rd1 (FVB) P21 minus BALB/c P21 | +0.506 | -0.340 | +0.846 | REFERENCE_DISCORDANT |

Rule fixed in the plan: discordant when the two changes have opposite signs or differ by more than log2(1.5). The two
reference genes are discordant in 7 of the 9 contexts where both can be computed. A value "relative to the
identity genes" therefore depends on which of the two is trusted, and is shown beside the raw value, never instead of it.

### Direction of each candidate across the 10 contexts

| Candidate | Lower | Higher | Not computable | Lower relative to identity | Higher relative to identity | Not computable |
|---|---|---|---|---|---|---|
| Cnga3 | 3 | 4 | 3 | 3 | 3 | 4 |
| Gnat2 | 8 | 2 | 0 | 9 | 0 | 1 |
| Guca1b | 6 | 0 | 4 | 5 | 1 | 4 |
| Opn1mw | 7 | 2 | 1 | 8 | 1 | 1 |
| Opn1sw | 8 | 1 | 1 | 9 | 0 | 1 |
| Pde6c | 6 | 4 | 0 | 7 | 2 | 1 |
| S = G - (C + P)/2 of the Observatory | 6 | 1 | 3 | 6 | 1 | 3 |
| six-gene mean of C5-SORTED/1 | 4 | 2 | 4 | 6 | 0 | 4 |

A context counts once. The contexts differ in model, age, tissue and scale, so the counts are not pooled into a test. Gnat2
was a reference gene of the main bulk reading; the table marks those rows as circular in their source. In whole retina a
lower level can be a loss of cones.

What the table supports: Gnat2 and Opn1sw are lower in most contexts, raw and relative. What it does not support: that any
of these is a sign of reduced function, since function was measured in none of them.

### What would be needed

- a light response measured on cones, in the same unit as the RNA
- a count of living cones in that unit
- at least two independent studies with that outcome
- the animal of every sample

### Synthetic example (F1, separate file)

`manifests/cycle6/products/O01/synthetic_example_F1.json`. Leave-one-study-out error with and without a panel. The model is fitted on the other studies only; the unit of uncertainty is the study. With a true slope of 0.8
the error falls by 0.289 on average and the panel helps in
5 of 6 held-out studies (sign test p 14/64).
With a true slope of zero the change is +0.013 and it helps in
3 of 6 (p 64/64). It says nothing about biology. The numbers are simulated. It shows the evaluation that real data would need: at least two independent studies with one outcome measured outside RNA.

## O02. Why genes of one cascade move in opposite directions

Start: Pde6c against Gnat2.

| Context | Pde6c (log2) | Gnat2 (log2) |
|---|---|---|
| Sorted cones, rd1 (FVB) minus BALB/c | +3.172 | -0.960 |
| Sorted cones, Rho-/- minus C57BL/6J | -1.845 | -1.358 |
| Single-cell rd10 (D03), shared cone calls | -0.226 | -1.119 |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 2 months | -1.766 | -1.479 |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 4 months | -2.246 | -1.569 |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 6 months | -2.504 | -1.774 |
| Bulk retina, GSE94534, rd10 vs wild type at P30 | +0.843 | +0.143 |
| Bulk retina, GSE156533, Rho P23H/WT vs wild-type littermates at P90 | +0.477 | +0.180 |
| Bulk retina, GSE200621, rd10 with saline vs wild type at P28 | +0.577 | -0.187 |
| Bulk retina, GSE238216, Rpe65-/- vs wild type at P64, base diet | -3.066 | -2.288 |

The large rise of Pde6c appears in one contrast only, the one where the two groups are different strains. In the second
sorted model and in the single-cell rd10 data Pde6c is lower. In whole retina it is higher where the retina still holds its
cones at about one month (rd10, P23H) and lower in the Rpe65 models, where both genes fall together.

### Rival explanations, for the sorted rd1 contrast

| Gene | strain or batch | cone subtype mixture | retinal region | rod carry-over in the sorted fraction | depth | compositional effect | remodelling with disease | compensatory response |
|---|---|---|---|---|---|---|---|---|
| Gnat2 | ALIASED | NOT_EXCLUDED | NOT_TESTABLE_HERE | EVIDENCE_AGAINST | EVIDENCE_AGAINST | EVIDENCE_AGAINST | ALIASED | NOT_EXCLUDED |
| Cnga3 | SUFFICIENT_ALONE | NOT_EXCLUDED | NOT_TESTABLE_HERE | NOT_EXCLUDED | EVIDENCE_AGAINST | NOT_EXCLUDED | ALIASED | NOT_EXCLUDED |
| Pde6c | SUFFICIENT_ALONE | NOT_EXCLUDED | NOT_TESTABLE_HERE | EVIDENCE_AGAINST | EVIDENCE_AGAINST | EVIDENCE_AGAINST | ALIASED | NOT_EXCLUDED |
| Opn1mw | ALIASED | ALIASED | NOT_TESTABLE_HERE | EVIDENCE_AGAINST | EVIDENCE_AGAINST | EVIDENCE_AGAINST | ALIASED | NOT_EXCLUDED |
| Opn1sw | ALIASED | ALIASED | NOT_TESTABLE_HERE | EVIDENCE_AGAINST | EVIDENCE_AGAINST | EVIDENCE_AGAINST | ALIASED | NOT_EXCLUDED |
| Guca1b | ALIASED | NOT_EXCLUDED | NOT_TESTABLE_HERE | EVIDENCE_AGAINST | EVIDENCE_AGAINST | EVIDENCE_AGAINST | ALIASED | NOT_EXCLUDED |

Tokens: `SUFFICIENT_ALONE` (the data show that this factor alone gives a change of that sign and at least half that size),
`ALIASED` (changes together with genotype in this design), `NOT_EXCLUDED`, `EVIDENCE_AGAINST`, `NOT_TESTABLE_HERE`.
The evidence behind each cell is in `rival_explanations.csv`. Strain, series and genotype are one column of the design and
are not separated artificially.

### Gnat2

- Observed: A fall was observed in sorted rd1 cones against BALB/c cones (-0.960 log2, six retinas against six). Share of the absolute sum of the six gene differences: 12%.
- Favoured explanation: None can be favoured. Genotype, strain and series are one column of the design.
- Strongest rival: A difference between strains. The wild-type comparison available is C57BL/6J against BALB/c, not FVB.
- Contrary result: None in the second sorted model, where the direction is the same (-1.358). In whole retina, relative to the identity genes, it is lower in 7 of 7 contrasts where it can be computed.
- Inside each group: Spearman correlation with Pde6c across six retinas: +0.37 inside rd1 and -0.83 inside BALB/c (descriptive, n = 6 each).
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

### Cnga3

- Observed: A rise was observed in sorted rd1 cones against BALB/c cones (+0.096 log2, six retinas against six). Share of the absolute sum of the six gene differences: 1%.
- Favoured explanation: A difference between strains or ages: two wild-type groups differ in the same direction by at least half as much.
- Strongest rival: An effect of the rd1 mutation on cones, as remodelling or as a response to injury, which this design cannot separate from strain.
- Contrary result: In Rho-/- against C57BL/6J the gene changes by -0.380, the opposite direction. In whole retina, relative to the identity genes, it is lower in 3 of 4 contrasts where it can be computed.
- Inside each group: Spearman correlation with Pde6c across six retinas: -0.03 inside rd1 and +0.54 inside BALB/c (descriptive, n = 6 each).
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

### Pde6c

- Observed: A rise was observed in sorted rd1 cones against BALB/c cones (+3.172 log2, six retinas against six). Share of the absolute sum of the six gene differences: 41%.
- Favoured explanation: A difference between strains or ages: two wild-type groups differ in the same direction by at least half as much.
- Strongest rival: An effect of the rd1 mutation on cones, as remodelling or as a response to injury, which this design cannot separate from strain.
- Contrary result: In Rho-/- against C57BL/6J the gene changes by -1.845, the opposite direction. In whole retina, relative to the identity genes, it is lower in 6 of 7 contrasts where it can be computed.
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

### Opn1mw

- Observed: A fall was observed in sorted rd1 cones against BALB/c cones (-0.061 log2, six retinas against six). Share of the absolute sum of the six gene differences: 1%.
- Favoured explanation: None can be favoured. Genotype, strain and series are one column of the design.
- Strongest rival: A difference between strains. The wild-type comparison available is C57BL/6J against BALB/c, not FVB.
- Contrary result: None in the second sorted model, where the direction is the same (-0.928). In whole retina, relative to the identity genes, it is lower in 6 of 7 contrasts where it can be computed.
- Inside each group: Spearman correlation with Pde6c across six retinas: +0.77 inside rd1 and +1.00 inside BALB/c (descriptive, n = 6 each).
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

### Opn1sw

- Observed: A fall was observed in sorted rd1 cones against BALB/c cones (-2.418 log2, six retinas against six). Share of the absolute sum of the six gene differences: 31%.
- Favoured explanation: None can be favoured. Genotype, strain and series are one column of the design.
- Strongest rival: A difference between strains. The wild-type comparison available is C57BL/6J against BALB/c, not FVB.
- Contrary result: None in the second sorted model, where the direction is the same (-3.083). In whole retina, relative to the identity genes, it is lower in 7 of 7 contrasts where it can be computed.
- Inside each group: Spearman correlation with Pde6c across six retinas: -0.43 inside rd1 and -0.89 inside BALB/c (descriptive, n = 6 each).
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

### Guca1b

- Observed: A fall was observed in sorted rd1 cones against BALB/c cones (-1.049 log2, six retinas against six). Share of the absolute sum of the six gene differences: 14%.
- Favoured explanation: None can be favoured. Genotype, strain and series are one column of the design.
- Strongest rival: A difference between strains. The wild-type comparison available is C57BL/6J against BALB/c, not FVB.
- Contrary result: None in the second sorted model, where the direction is the same (-2.124). In whole retina, relative to the identity genes, it is lower in 3 of 4 contrasts where it can be computed.
- Inside each group: Spearman correlation with Pde6c across six retinas: -0.49 inside rd1 and +0.20 inside BALB/c (descriptive, n = 6 each).
- What would change the conclusion: Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; a light response per living cone measured in the same unit as the RNA.
- Limit: RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.

## What can be said about compensation

A rise of Pde6c was observed in sorted rd1 cones against BALB/c cones. That is all the data allow. The rise is not described
here as a compensatory response: two wild-type groups of different strain and age differ by a similar amount in the same
direction, the second sorted model and the single-cell rd10 data show a fall, and no measurement links the level of Pde6c to
a better light response or to survival. A correlation across the two groups pooled is not reported, because it can come
entirely from the difference between the group means.
