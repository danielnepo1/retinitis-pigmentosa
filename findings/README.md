# Phase 3 · What is the point of investigating now?

**The most specific question that arose is whether the combination of the site of the change with the particular effect of the exchange helps to separate mechanisms of loss of function in RHO.** The published experiment allows for measuring cellular transport. To confirm the hypothesis, independent measures of stability, signaling and function are lacking over time. The result guides a future comparison. There is no proof of healing or proof of uneditedness.

[Illustrated report](../reports/Phase3.pdf) · [Ten simulations and five pairs](../simulations/README.md) · [Atlas](../mutation-atlas/README.md) · [Statistics](../mathematical-patterns/README.md) · [Reproduction](../validation/phase3.md)

## Two clues to interpret variants

### 1. What belongs to the position and what belongs to the exchange?

We cross the 59 pairs of RHO with [6,612 cell-tested substitutions](https://pubmed.ncbi.nlm.nih.gov/42525778/). For each position, we remove all substitutions that appear anywhere in the pairs and calculate the trafficking mean of the other substitutions in the same position. That mean is the **background**. O **deviation** is the difference between the exchange score observed and the local fund. A lower score indicates worse trafficking. The comparison is exploratory and occurred after the main analysis.

| Mean with equal weight per position | RP, 40 positions | Reference, 55 positions |
|---|---:|---:|
| Score of selected substitutions | 0.476 | 0.996 |
| Background of the other substitutions | 0.657 | 0.944 |
| Deviation from the background | −0.181 | +0.052 |

The total difference of about **−0.520** is divided into −0.287 background and −0.233 deviation. The positions reached by the variants of RP tend to be sensitive to many changes. In addition, the substitutions observed had even lower trafficking than the mean of the others in that position. This direction persists excluding the three positions common to the groups or the window from 45% to 55% of RHO. The division is arithmetic, without causal assignment. The selection of variants, the composition of amino acids and the prior knowledge of their effects may explain part of the signal.

**A limit of H04.** De 59 Alleles of RP, 19 had score ≥ 0.70. Investigating just low trafficking would leave out almost a third of that set. The cut is descriptive. This group differs from the 115 historical records used in the [simulation of H04](../simulations/README.md). Repetitions by position and two variants that produce K296N prevent treating alleles as independent assertions.

[Values per allele](rho_pairs.csv) · [Four Ways to Count](rho_summary.csv) · [Structure and forecast outside the sample](../mathematical-patterns/proteins/README.md)

### 2. A common orientation in the membrane?

In PRPH2 We're watching. 11 variants of RP and a reference in the 40% a 60% protein. In RHO, there were 21 and five in the window from 45% to 55%. This motivated a second intersection, after the choice of windows. Between proteins with identical sequence to UniProt and annotation of external or luminal topological domain, how many substitutions fall in these excerpts, considering **all** the protein?

| Group | Pairs | RP | Reference | Difference |
|---|---:|---:|---:|---:|
| PRPH2 | 22 | 21 | 7 | +14 |
| RHO | 59 | 26 | 15 | +11 |
| Eight other genes combined | 230 | 181 | 180 | +1 |

The grouping didn't generalize. The guidelines are related, but they have different functions. CRB1 and USH2A have such extensive external regions that the comparison hardly distinguishes variants. Genes have different weights. The count includes the same variants used to raise the idea. There's no confirmatory test. [Results per gene](topology.csv) · [Segment limits](segments.csv)

## How crossings change the priority of ten hypotheses

| Question | Consequence for research |
|---|---|
| H01 · energy | Priority for wide protection with viable cones. The threshold inferred in PDE6B organoids missed more than one mean in other genotypes. Measuring function and metabolism in the same units is decisive. |
| H02 · glia | Cell composition may mimic the association CLRN1–STAT3 in some references. Require resolution by cell type and stage before interpreting direction. |
| H03 · NAD | The apparent benefit combined with H01 depends on how equations share metabolic stress. The relationship between these routes remains open. |
| H04 · RHO | Separate trafficking, stability and signalling. Structural prediction was not gained safely in another study. |
| H05 · RNA of USH2A | First molecular question in the eligible subgroup of exon 13. The natural history of USH2A helps to define preservation measures. Neither the number of gene records nor the simulation measure individual eligibility or permanent correction. |
| H06 · iron and epithelium | The signal depends on the initial status assumed. Check the direction of the response in different contexts before grouping results. |
| H07 · channels | The PDE6B pattern did not resist correction for multiple comparisons. The functional dependence of the channel remains more informative than the isolated position. |
| H08 · glia and regeneration | The simulation depends on new connections and the cost of losing glial support. The emergence of cellular markers does not solve these two uncertainties. |
| H09 · graft | First question for cell replacement. Separate survival, integration and spatial contribution to vision. |
| H10 · assisted function | Priority for advanced loss assisted function. Evaluate gain in visual task controlling training and device. The response to light itself does not establish regeneration. |

The [model of priorities](../simulations/METHOD.md) uses explicit notes, evidence and sensitivity to assumptions. We do not use the number of variants as a weight of effectiveness. A very studied gene tends to accumulate more records.

## What was already known?

The functional grouping of RHO has been described [1993](https://pubmed.ncbi.nlm.nih.gov/8253795/). The map of [Manian and collaborators](https://pubmed.ncbi.nlm.nih.gov/42525778/) describes sensitive regions. PRPH2 D2 loop was already known by [concentration of variants](https://pubmed.ncbi.nlm.nih.gov/39930215/) and [different mechanisms in cones and rods](https://pubmed.ncbi.nlm.nih.gov/37466729/). The additional job here is to gather the clippings, measure the decomposition and show when extrapolation fails.

A [search oriented on PubMed](prior_art.tsv) recorded consultations, totals and up to five results by relevance. It does not cover patents, all preprints, all languages, full texts or synonyms. Empty searches can be derived from the chosen terms and indexation.

**Next test that could change the decision.** In another set of RHO assays, separate entire positions before estimating parameters. Compare the prediction of stability and chemical signaling and topology with the forecast that adds background and deviation of trafficking measured. Require lower error in new positions and 95% interval of improvement above zero by resamplement of positions. If the forecast fails or depends on the initial window, withdraw the priority hypothesis. Even a positive result would still need clinical confirmation.
