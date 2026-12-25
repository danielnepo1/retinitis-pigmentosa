# Phase 3 · Which questions deserve the next test?

**None of the ten hypotheses demonstrated a lasting cure of retinitis pigmentosa.** The model allows identifying what would need to be true for each hypothesis to produce a gain. The order below is for investigation, restricted to [ten project questions](../hypotheses/README.md)And it depends on how we deal with the gaps.

## Three different decisions

| Objective | Provisional search order | What would make a difference |
|---|---|---|
| Act on molecular cause | H05, H04 | H05 addresses RNA of **USH2A** in the eligible subgroup of exon 13. H04 seeks to recover functional protein in some changes of **RHO**. Both of them make DNA altered. Permanent genetic correction continues without a candidate demonstrated in this set. |
| Preserve function | H05 first, H01 second, H03 and H04 tied third, then H06, H07 and H02 | For the H05 subgroup, the priority is to test duration and function. For a strategy that can achieve several genotypes with viable cones, we prioritized **H01**. H02 is a question about mechanism and stratification. |
| Recover function after advanced loss | H10, H09, H08 | **H10** search for assisted function in the remaining circuit. For the replacement of photoreceptors, **H09** It comes before H08. The decisive proof is a spatial response attributable to new cells. |

**How the decision changes.** With 100 A thousand sets of weights and assigning the same unknown value of duration and safety to all proposals, H05 led the preservation in 65.5% the sets and H01 ed 34.5%. In recovery, H10 always led under this equality because he received higher scores of functional evidence and scores equal to or higher in the other known dimensions. When it is allowed to differ in length and safety, no first place is guaranteed. These frequencies measure the sensitivity of classification to editorial choices. We don't estimate the odds of treatment or cure.

[Priorities and ranges](priorities.csv) · [Notes, motives and PMIDs](criteria.csv) · [Methods and reproduction](METHOD.md)

## How much does the result depend on assumptions?

The model compares the same initial state with and without a hypothetical change. The index from 0 to 100 represents a simulated functional signal. There is no validated conversion to acuity, daily vision or amount of human cells. Each line shows the median difference in points of the index after **five years**. The brackets cover the central 95% of the scenarios, with no meaning of clinical interval. Positive values indicate higher signal than in the simulated arm without action. Winning from this arm can still mean losing function from the beginning.

| Hypothesis | Persistent action [P2.5 to P97.5] | Transitional action | With additional cost | Dominant uncertainty for the next study |
|---|---:|---:|---:|---|
| H01 · energy | +1.28 [0.15 to 4.87] | +0.59 | −2.01 | Can Glycosis and lactate replace each other? |
| H02 · glia | ≈0 [−0.80 to 0.82] | ≈0 | −3.27 | Is the answer protective or accompanying damage and change of composition? |
| H03 · NAD | +0.36 [0.01 to 3.06] | +0.17 | −2.78 | Is the change in enzyme activity prior to cone loss? |
| H04 · rhodopsin | ≈0 [−0.20 to 0.23] | ≈0 | −3.27 | What's the stability after it reaches the membrane? |
| H05 · RNA | +0.23 [0.003 a 2.29] | +0.12 | −2.91 | What fraction of processed RNA generates durable and functional protein? |
| H06 · iron | ≈0 [−1.50 to 1.63] | ≈0 | −3.28 | When does iron change the direction of response in the epithelium? |
| H07 · channels | +0.03 [0.0004 to 0.29] | +0.02 | −3.22 | Does the CNG channel preserve the connection to the PARP pathway? |
| H08 · glia and replacement | +1.93 [0.0002 to 11.55] | +0.33 | +1.37 | Are there new connections and glial support maintenance? |
| H09 · graft | +4.09 [0.08 to 21.12.] | +0.72 | +3.33 | Does graft survival result in an integrated signal? |
| H10 · assisted vision | +3.06 [0.06 to 16.35] | +0.54 | +2.41 | Does the task improve after controlling training and light? |

H01 to H07 use the intermediate stage. H08 to H10 use the advanced. The comparison between these blocks would be misleading. Even within a block, the size of the gain depends on the mathematical mechanism chosen. H09 and H10 receive a new signal component per construction. H01 and H03 only slow down part of the loss. In H02, H04 and H06 almost zero results in much of admitting **by hypothesis** favorable and unfavorable symmetrical responses. The simulation did not find no effect.

Transient action loses half the amplitude in two years. The cost scenario applies additional continuous loss of 0.02 per year in the circuit per component. These are arbitrary stress tests. In H01, the median margin until the simulated gain is nullified at five years is only 0.0073 per year. The result justifies investigating small and cumulative adverse effects.

[720 short scenarios](scenarios.csv) · [Parameter sensitivity](sensitivity.csv) · [Other equations and time steps](alternatives.csv)

### The question that most changes H01's interpretation

If one between two energy substrates is enough to meet part of the demand, the median gain above is 1.28 point. If both are needed simultaneously, it drops to 0.27. If the component connected to NAD is independent of the simulated energy support, it drops to 0.59. The functional relationship between these pathways deserves verification before prioritizing a combination.

### Five pairs of mechanisms

We compared the joint gain with the sum of the isolated gains in the **even draw parameters**. In the persistent five-year scenario, the results in points were as follows.

| Pair | Median set gain | Median deviation of sum | Interpretation |
|---|---:|---:|---|
| H01 + H03 | +1.69 | −0.073 | Part of the same stress is relieved twice in the simple sum. The interaction passes to +0.005 under NAD component independence. |
| H01 + H05 | +1.75 | +0.0001 | Very small detour. It would only make sense in the H05 subgroup with a cellular reserve. |
| H01 + H06 | +1.35 | ≈0 | Iron response can reduce gain. |
| H02 + H08 | +2.11 | ≈0 | The cost for glia generates results in both directions. |
| H09 + H10 | +8.41 | −0.190 | The two sources compete for the same signal space. Removing this overlap leads to median zero deviation. |

First four pairs in intermediate stage, last in advanced stage. The median difference may differ from the difference between medians. Deviations are properties of equations. They do not demonstrate biological interaction or authorize combinations of interventions. [240 comparisons](interactions.csv)

## What the observed data allow testing

**H02 · A simple explanation for CLRN1 and STAT3.** We mathematically mixed RNA of two cell classes of [healthy atlases](../gene-expression/README.md), varying only the participation of glia. In the reference GSE148077 of Müllerglia and rod, a change sufficient to reproduce the crude ratios of CLRN1 would allow a maximum of **+2.6% ed STAT3** in the set of the four primary contrasts. The observed reasons for STAT3 in organoids indicate increases in **15% to 54%**. In GSE137537, the mixture of macroglia and rod predicts a decrease. However, exchanging rod for ganglionars in this second atlas allows the four pairs of reasons to be reproduced. Therefore, the explanation for composition depends on the classes and the reference. Organoids in maturation differ from adult retinas. The test does not demonstrate activation of the pathway or causal relationship between genes. [64 mixing scenarios](mixtures.csv)

**H04 · Trafficking leaves a gap.** Of 115 substitutions noted as pathogenic in the clipping of the [Manian table and colleagues](https://pubmed.ncbi.nlm.nih.gov/42525778/), 75 were below the experimental cut of 0.70 in the composite score. Among these, 44 received the mark of significance of the response assay to YC-001. When using the distribution of trafficking changes of these 75, the median signal went from −0.029 to +0.030 point between the assumptions of lower and greater stability. The change of direction is imposed by the equation. The isolated trafficking experiment does not determine which side is a variant. In [another study](https://pubmed.ncbi.nlm.nih.gov/28065882/), better transport of P23H coexisted with instability and worsening. [Aggregated frequencies](rho_frequencies.csv) · [Slice sensitivity](rho_scenarios.csv)

**H05 · A measurable goal.** We applied an exponential curve to annual rates of [RUSH2A](https://pubmed.ncbi.nlm.nih.gov/40157442/), in people with changes in USH2A of different types. To store five points more in four years on a scale starting at 100, a median reduction of 19.2% in the continuous rate of loss of the total volume of the visual field would be required. For the central volume, 23.9%. For peripheral, 14.7%. These are thresholds dependent on the measure. The goal is illustrative and the study did not test the effectiveness of correcting RNA or the specific effect of exon 13. [17 rates of origin](rates.csv) · [85 projections](projections.csv)

**H09 and H10 · Accuracy remains limited.** In [two graft receptors](https://pubmed.ncbi.nlm.nih.gov/38065067/), both presented stable graft for two years. The exact binomial interval of 95% ranges from 15.8% to 100%. In [PIONEER](https://pubmed.ncbi.nlm.nih.gov/42842903/), seven out of ten participants had increased sensitivity to light with the device, range from 34.8% to 93.3%. Nine reported adverse eye events. The reduced number of participants and the lack of control limit inferences about safety and benefit. [Clinical series](series.csv) · [Control contrasts](controls.csv)

## Use and limits

The main simulation has exploratory parameters. Calculations with identified source data, including published rate-based thresholds, are in separate analyses. The data do not identify the individual parameters necessary to validate the complete causal chain. No projection provides individual prognosis, prescription or indication of use. The [complete method](METHOD.md) documents the assumptions, origins and way of reproducing the results.
