# Reference genes, panel choice and cell composition in marker-adjusted readings of cone transcripts in mouse retinal degeneration: a reanalysis of public data

Status: INTERNAL DRAFT for critical reading inside the project. Not peer reviewed. Not submitted, deposited or published anywhere.
Authors: not stated in this draft
Affiliations: not stated in this draft
Funding: not stated in this draft
Ethics approval: not stated in this draft; the work reanalyses public animal data and uses no human or patient record
Conflicts of interest: not stated in this draft
Computational assistance: the code, the analyses and this text were produced with an AI coding assistant (Claude Code) under the direction of the repository owner. No person has yet reviewed the text line by line.
Evidence grades: F2 (retrospective reanalysis of data collected by others) for the results on public data; F1 (synthetic) for the simulation, reported in its own paragraph. clinical_n = 0.

## Abstract

Whole-retina RNA from degenerating retinas can mix a change of cell composition with a change of expression per cell. A common correction divides cone
transcripts by cone identity genes. We asked how much such a corrected reading depends on the choice of the reference genes and of the outcome panel.
In 7 contrasts from public whole-retina series, the change between two corrected readings came mostly from the reference in 6 of 7 contrasts.
The two identity genes disagreed in 7 of 9 contexts. In sorted cones, the sign of a six-gene panel depended on the genes kept:
41 of 63 gene subsets were below zero. Gnat2 RNA was lower in 8 of 10 contexts; no context held a light response in the unit of its RNA.
All analyses are exploratory and were run by one party who knew the earlier results. The corrected readings are not stable enough to carry a biological conclusion without
an independent measure of composition.

## Introduction

In retinitis pigmentosa models, rods die first and cones follow. RNA from the whole retina therefore changes for two reasons at once: there are fewer photoreceptors,
and the remaining cells may express genes differently. Single-cell work in the rd10 mouse reports lower cone phototransduction transcripts at an early stage [R1], and
deconvolution methods address composition in bulk retina [R2]. Reports on cone survival and cone function in these models [R3] [R4] [R5] show that a live cone and a
responding cone are different observations. An earlier cycle of this project registered a marker-based rule and called most whole-retina contrasts an artefact of
composition. Here we test how far that reading depends on choices made inside the rule. Prior work was searched before writing; the search and its limits are in
`docs/cycle6/NOVELTY.md` [S7].

## Methods

Data. Public series only, each pinned by digest in the exposure register (`docs/cycle6/EXPOSURE_REGISTER.md`): 5 whole-retina series giving 7 contrasts, and sorted-cone series
(rd1 (FVB) P21 minus BALB/c P21, 6 retinas against 6, and a second model). The reported n counts sample columns per group (animals, retinas, or pooled samples as each series reports — e.g. GSE94534 pools two retinas per sample and GSE3249 does not state animals per replicate); cells and libraries are never counted as animals.

Three readings. Reading A divides the outcome genes by the registered reference. Reading B uses two identity genes as the reference. Reading C widens the outcome panel.
The reference step is the change from A to B and the panel step the change from B to C; the two add up to the total by construction.

Sorted cones. Differences are log2 differences of group means. P values are exact, by full enumeration of the assignments of retinas to groups, with Holm correction inside
each stated family. We recomputed the panel for every subset of its genes and after leaving retinas out.

Plans. Each analysis has a plan written before it ran (`docs/cycle6/PROTOCOLS.md`). All are extensions on data already read, so they are exploratory and post hoc.

Simulation. Synthetic tables with a known truth were made by one module and read by another. They test the reading rule, not biology.

## Results

1. Whole retina. In 7 contrasts, the reference step was the larger one in 6 of 7, and both steps were negative in 7 of 7 [S1].
2. Reading A gave 4 ARTIFACT, 0 SURVIVES and 3 INDETERMINATE; reading B gave 3, 0 and 4; reading C gave 1, 0 and 6 [S1].
3. No step was below 1/20 after correction (any below: false; smallest corrected p 1/5) [S2].
4. The two identity genes, Arr3 and Rxrg, moved in discordant ways in 7 of 9 contexts [S3].
5. Gnat2 RNA was lower in 8 of 10 contexts, and lower relative to the identity genes in 9 of 9 where that could be computed. Pde6c was higher in 4 and lower in 6 of 10 [S3].
6. No context held a cone light response in the unit of its RNA (functional level: BLOCKED_NO_PAIRED_FUNCTION) [S3].
7. Sorted cones (rd1 (FVB) P21 minus BALB/c P21, 6 retinas against 6). Gnat2 differed by -0.960166 (exact p 1/462; after correction 2/77), Pde6c by 3.171557 and Opn1sw by -2.41818 [S4].
8. Of 63 subsets of the six genes, 41 gave a panel difference below zero. Leaving one retina out (12 removals) kept it between -0.230506 and -0.180606, with 0 at or above zero [S4].
9. Between two wild-type groups of different strain and age, Pde6c differed by 2.57486 and Gnat2 by 0.3862. Against that yardstick the Pde6c difference is WITHIN_WILD_TYPE_RANGE and the Gnat2 difference BEYOND_WILD_TYPE_RANGE [S4].
10. In the second sorted model, Gnat2 differed by -1.357951 with 4 against 3 retinas (exact p 2/35) [S4].
11. Separate code recomputed 1498 of 1505 recorded values of the earlier cycle with 0 mismatches; 7 could not be recomputed for lack of access or custody [S5].
12. Simulation (F1, arbitrary units). Two synthetic scenarios with opposite truths, a proportional change in every cell and a pure change of composition, give the same tables. With three against three the rule called ARTIFACT in 1897/2000 tables of the first and 1887/2000 of the second [S6].
13. Prior work. The search holds 21 recorded queries. The 4 claims linked to this proposal are labelled CLOSE_PRIOR_WORK 2, METHOD_KNOWN 1, UNKNOWN 1 [S7].

## Discussion

The corrected reading moves more with the reference than with the outcome panel, and the two genes used as reference often disagree with each other. A ratio to such a
reference cannot separate fewer cones from cones that express less. In sorted cones, where composition matters less, the sign of the panel follows the genes chosen:
an opsin and Pde6c pull in opposite directions. The sign is stable to the choice of retinas, so the instability comes from the panel, not from one outlying animal.

The lower Gnat2 RNA is the most repeatable signal. It is a difference of RNA between groups. It says nothing about the amount or activity of the protein, and no context
links it to a measured response to light. The rise of Pde6c appears where the two groups are different strains, and two wild-type groups of different strain and age differ by a
comparable amount; it should not be described as compensation on these data.

The simulation makes the same point from the other side: the rule cannot tell a global change from a change of composition when both give the same table. This is a property
of the reading, shown on synthetic tables; it adds no biological evidence.

What would change these conclusions: an independent measure of composition in the same samples (counts of labelled cones, or sorted cells), wild-type cones of the strain
of the mutant, and a cone light response in the unit of the RNA.

## Limitations

- Every analysis is exploratory, on data already read, by one party who knew the results. The audit is an internal computational check, not an independent review.
- Groups are small (three to six per group), and exact tests with such groups cannot reach small p values after correction.
- In the sorted-cone series genotype, strain and series change together. No wild-type cone of the mutant's strain is available.
- The series hold no independent measure of cell composition and no function in the same unit.
- Cited papers were read at the extent recorded in the search log (title, abstract or terms in open full text); their data were not reanalysed unless stated.
- The literature search covered PubMed and Europe PMC only. It supports no statement about what has or has not been published elsewhere.
- Mouse models only. Nothing here applies to patients.

## Data and code availability

All inputs are public and pinned by digest. Code: `retina_cycle6/`. Plans: `manifests/cycle6/plans/`. Results: `manifests/cycle6/results/` and `manifests/cycle6/products/`.
Rebuild this draft with `python -m retina_cycle6 report`.

## Figures

- Figure 1. For each whole-retina contrast, readings A, B and C with the reference step and the panel step. Table: `manifests/cycle6/results/panel_sensitivity.csv`.
- Figure 2. Sorted cones: log2 difference by gene, and the share of gene subsets below zero. Table: `manifests/cycle6/results/C6-INFLUENCE-1.json`.
- Figure 3 (F1). Verdicts of the rule on twin synthetic scenarios. Table: `manifests/cycle6/results/C6-MODELS-1.json`.

Figures 1 and 2 are drawn, with the same tables beside them, in the local Explorer (`docs/cycle6/explorer/index.html`, view "Panels and genes").

## Sources of the numbers

- [S1] `manifests/cycle6/results/panel_sensitivity.csv` (F2)
- [S2] `manifests/cycle6/results/C6-PANEL-1.json` (F2)
- [S3] `manifests/cycle6/results/C6-SIGNALS-1.json` (F2)
- [S4] `manifests/cycle6/results/C6-INFLUENCE-1.json` (F2)
- [S5] `manifests/cycle6/results/audit_table.csv` (F2)
- [S6] `manifests/cycle6/results/C6-MODELS-1.json` (F1)
- [S7] `manifests/cycle6/products/O10/novelty_matrix.csv` (search)

## References

[R1] Karademir D et al. Single-cell RNA sequencing of the retina in a model of retinitis pigmentosa reveals early responses to degeneration in rods and cones. BMC Biol, 2022. DOI 10.1186/s12915-022-01280-9. PMID 35413909.
[R2] Guo S et al. DeMixSC: a deconvolution framework that uses single-cell sequencing plus a small benchmark dataset for improved analysis of cell-type ratios in complex tissue samples. bioRxiv, 2023. Preprint. DOI 10.1101/2023.10.10.561733. PMID 37873318.
[R3] Xue Y et al. AAV-Txnip prolongs cone survival and vision in mouse models of retinitis pigmentosa. Elife, 2021. DOI 10.7554/eLife.66240. PMID 33847261.
[R4] Murakami Y et al. Necrotic enlargement of cone photoreceptor cells and the release of high-mobility group box-1 in retinitis pigmentosa. Cell Death Discov, 2015. DOI 10.1038/cddiscovery.2015.58. PMID 27551484.
[R5] Ellis EM et al. Cones and cone pathways remain functional in advanced retinal degeneration. Curr Biol, 2023. DOI 10.1016/j.cub.2023.03.007. PMID 36977418.
