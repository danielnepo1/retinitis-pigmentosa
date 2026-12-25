# Method of simulations

[Results and interpretation](README.md) · [Sources and initial hypotheses](../hypotheses/README.md)

## 1. Stress model

Question's parole. Given hypothetical trajectories and relationships between mechanisms, what assumptions change the direction of the effect? The functional index units are abstract. The simulated rates and activity scales **were not estimated in patients with a history of**. Specific effect and safety data are missing to identify a human causal model. We avoid using an assay of another disease as an estimate of response in RP.

At each draw, we start five states between 0 and 1. B represents reserve of rod, C reserve of original cones, E pigment epithelium, G glial support and I internal circuit. Each state follows a uniform distribution between the limits below. These intervals and all coefficients of this model are exploratory choices to test dependencies and direction changes. They do not define clinical stages.

| Initial State | B | C | E | G | I |
|---|---|---|---|---|---|
| Initial | 0.65–0.95 | 0.80–0.99 | 0.80–1 | 0.80–1 | 0.90–1 |
| Intermediate | 0.15–0.55 | 0.40–0.80 | 0.55–0.95 | 0.60–0.95 | 0.70–0.98 |
| Advanced | 0–0.10 | 0.01–0.20 | 0.20–0.70 | 0.30–0.85 | 0.30–0.90 |

The loss scale k varies uniformly from 0.03 to 0.16 per year. Five weights w follow Dirichlet(1.1.1.1.1), adding one. The amplitude A is 0.5 if the mechanism is under evaluation and zero otherwise. The indication A1, for example, refers to the H01 arm. Each activity variable in lowercases in the table is uniform from zero to one, independent at the input. The same sample is reused between arms, times and counterfactuals. The model admits heterogeneity without trying to reproduce the frequency of genotypes in the population. Each arm presupposes biological eligibility and sufficient tissue viability. Evaluating it in other stages tests the mathematical limit.

| Component | Equation implemented | Reasons for the question |
|---|---|---|
| h1 | A1 × [1 − (1−glucose)(1−lactate)) | Alternative availability of [glucose](https://pubmed.ncbi.nlm.nih.gov/25957687/) and [lactate](https://pubmed.ncbi.nlm.nih.gov/33847261/) |
| h2 | A2 × (2 × paper_glial − 1) | [STAT3 Signal](https://pubmed.ncbi.nlm.nih.gov/41992230/) with [effects that depend on the context](https://pubmed.ncbi.nlm.nih.gov/34265077/) |
| h3 | A3 × nad | Stress dependent on [SARM1](https://pubmed.ncbi.nlm.nih.gov/32312889/) and [NMNAT1](https://pubmed.ncbi.nlm.nih.gov/33107823/) |
| h4 | A4 × traffic × (2 × stability − 1) | [Residual P23H instability](https://pubmed.ncbi.nlm.nih.gov/28065882/) |
| h5 | A5 × rna × protein | [Altered RNA and residual protein of USH2A](https://pubmed.ncbi.nlm.nih.gov/33895329/) |
| h6 | A6 × (1 − 2 × iron) | [NRF2 protection](https://pubmed.ncbi.nlm.nih.gov/33491671/) and [MERTK context](https://pubmed.ncbi.nlm.nih.gov/41848364/) |
| h7 | A7 × cng × parp | [Dependence of PARP pathway in relation to channel](https://pubmed.ncbi.nlm.nih.gov/35327647/) |
| Effective glia | L = G × (1−A8 × cost_glia), S = limit L + h2(1−L) to [0.1] | [Regeneration barriers](https://pubmed.ncbi.nlm.nih.gov/40133314/) and possible loss of support |
| replacement by glia | U8 = A8 × G × destination × connection × (1−exp(−t/2)) | [Gly-derived neurons in animal models](https://pubmed.ncbi.nlm.nih.gov/28746305/) |
| graft | U9 = A9 × survival × connection × (1−exp(−t/2)) | [Observed survival](https://pubmed.ncbi.nlm.nih.gov/38065067/) and [problem of inferring integration](https://pubmed.ncbi.nlm.nih.gov/38486269/) |
| signal assisted | U10 = A10 × conversation × band | [Retinoic signaling](https://pubmed.ncbi.nlm.nih.gov/39060177/) and [optogenetics](https://pubmed.ncbi.nlm.nih.gov/42842903/) |

The biological side of these relationships has sources. The response equations, weights, maximum effect and inversion points are working hypotheses. For example, the h4 signal is reversed by 0.5 per model choice. A stability threshold of 50% was not measured. The nad parameter is the hypothetically modifiable fraction of the NAD contribution. We don't measure the concentration of NAD in cones.

### Dynamics and outcome

At each half-yearly step, we integrate dX/dt = −rX × X by exponential, freezing the initial states of the step in the risks below. In each temporal profile, the amplitude is evaluated in the middle of the step for losses and at the time of evaluation for U8, U9 and U10.

```text
m = (1 − B)(1 − h1)
d = (0.25 + 0.75 m)(1 − h3)
o = [0.5(1 − B) + 0.5(1 − E)] × (1 − h6)
rB = k [1 + 0.25(1 − E)] × (1 − h4)(1 − h5)(1 − h7)
rC = k [w1(1 − h5) + w2 m + w3 d + w4 o + w5(1 − S)]
rE = 0.4 k (1 − h6)
rG = 0.25 k (1 − B)
rI = 0.2 k (1 − C) + custo
X(t + passo) = X(t) exp(−rX × passo)
F = C + (1 − C)(U8 + U9)
Y = 100 I [F + (1 − F) U10]
```

F represents the reserve with the functional equivalents of replacement. H08 and H09 are not combined. U10 models assisted signal without creating cells. The reduction of the available space to U10 when F increases generates a negative interaction even without biological incompatibility. The replacement variables do not re-feed the risks of the original cells. We do not simulate individual synaptic transmission or a person's visual experience.

The profiles are persistent, transient action with A(t) = A(0) × 2^(−t/2), persistent with an additional cost of 0.02 per year in IR per component, and zero with a amplitude and cost equal to zero. We calculated Y after 1, 5, 10 and 20 years simulated. Long curves are extrapolations of hypothetical relationships.

## 2. Uncertainty, pairs and sensitivities

- Monte Carlo with NumPy PCG64 generator, seed 533561. We start with 10,000 draws per internship and profile. When the largest standard mean error of difference or interaction exceeds 0.10 dot, recalculate with 40 a thousand and, if necessary, 100 A thousand. The initial cost profile required 40 A thousand. The greatest error of the final grid was less than 0.07 point. The control deals with the numerical accuracy of the mean, without validating the model.
- In [scenarios.csv](scenarios.csv), the difference by draw is Δ = Y with action − Y without action. In [interactions.csv](interactions.csv), is ΔAB − ΔA − ΔB. Each comparison is matched in the same draw. The first table also includes the combined arms. Main grid totals 2,250,000 Arm evaluations over time, with reuse of the draws. They are not independent observations.
- `p025` and `p975` are the quantis of 2.5% and 97.5%. `positivo` and `negativo` are fractions with a difference greater than 10−10 or less than −10−10. A positive effect on the entire sample space can be derived from the equation itself. `supera_melhor` is the fraction in which the pair surpasses both isolated components. `referencia` and `com_acao` describe the median arms, `delta_cones` and `delta_bastonetes` are median changes in scale from 0 to 1 and `delta_reposicao` is the median of F−C. `margem_anual` is the median of ln(Y with action. Y without action)/t, the additional continuous rate that would cancel the advantage. Negative value indicates disadvantage.
- [sensitivity.csv](sensitivity.csv) measures correlations of Spearman's posts and conditional medians in the extreme quartiles of the initial states, loss scale and specific activities. Includes persistent 5 and 20-year-old scenarios. These associations describe the equations and distributions chosen.
- [alternatives.csv](alternatives.csv) Use 10,000 draws per stage, persistent profile. We compared seven separate alternatives to the reference. The quarterly step changed the medians by less than 0.043 point. We vary A to 0.25 and 0.75, multiply RC by 1+(1−C), require simultaneous glucose and lactate in h1 by the product of the activities, replace m by 1−B in d to make NAD independent of the effect of H01 and use Y = 100 I × minimum[1, F + (1−C) U10] to remove the overlap to the ceiling.

## 3. Comparisons with real data

**Loss rates.** [rates.csv](rates.csv) transcribes the annual percentage of loss published to [PRPF31](https://pubmed.ncbi.nlm.nih.gov/30582903/), [RHO](https://pubmed.ncbi.nlm.nih.gov/12202526/), [USH2A](https://pubmed.ncbi.nlm.nih.gov/40157442/) and [five genetic groups in supplementary table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10445682.1/jciinsight-8-167546-s046.pdf) of [PMID 37261916](https://pubmed.ncbi.nlm.nih.gov/37261916/). The last source re-analyzes assay cohorts, without restricting to controls. We don't combine cohorts or treat simultaneous measures as replicas.

For each isolated measurement, we normalized the beginning to 100 and applied R(t) = 100 × (1−r)^t with r equal to the fraction rate. This is a scenario of constant proportional loss. Where there is 95% CI, we use an approximate normal likelihood with deviation (upper limit − lower)/3.92 and uniform a priori distribution from zero to one. We directly simulate the posterior truncated with 100 A thousand samples and seed 533563. Uncertainty represents the published mean rate, without modeling individual variation. Where I'm missing, we just show you the timing.

In [projections.csv](projections.csv), `ganho25` is the contrast if the continuous rate −ln(1−r) was 25% lower, keeping the original scale of the relative measurement. For the illustrative target of five additional points, the minimum continuous fraction reduction is 1 − ln[(R+5)/100] / ln(R/100). When R > 95 the goal is impossible only by delaying the loss. The median and the percentage quantis consider only viable draws. We don't convert visual field, amplitude of ERG or area of ellipsoid zone in each other nor infer the cone count from these measurements.

**Mixtures in H02.** [compare.py](compare.py) use medians in CPM Do [Cell phone atlases](../gene-expression/expression.csv) as fixed profiles for G, the glial class, and O, a second class. For the gene j and p fraction of glial RNA, Xj(p) = p Gj + (1−p) Oj. We use the gross ratio of medians of [organoid](../gene-expression/models.csv) for CLRN1, F, no pseudocount. We solved X(p1) = F X(p0) for all initial fractions allowed. The corresponding STAT3 ratio is a fractional linear function. Evaluating it at extremes provides its limits. Compatibility only means that the observed ratio of STAT3 fits in this range. There is no maturation adjustment, measurement error or multiclass composition.

**Assay functional in H04.** The [aggregates](rho_frequencies.csv) come from [supplementary table 1 of Manian and colleagues](https://github.com/octantbio/rho-dms/blob/824c066e9130ae921c8d0bd80c34f12050a6cef8/paper/supplementary-table-1.csv), [article](https://pubmed.ncbi.nlm.nih.gov/42525778/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Come in. 6,612 amino acid substitutions, we selected the Pathogenic brand in the ClinVar column with a star, according to the authors' cutout. We repeated for a composite score below 0.50, 0.70, 0.80 and without cut. We calculated the grouped distribution of the difference between YC-001 and vehicle, limited to the range [0.1] and rounded to 100ths. This is only the positive part of the answer and it loses information. Selecting by the initial score that incorporates the same assay can bias the change. The significance indicated by the authors appears in a column itself and was not used to exclude variants. We're in the middle of a draw. 10 thousand differences with cut-off replacement, equal weights per variant, seed 533565. We replaced only traffic in H04 and varied stability in the persistent intermediate scenario of five years. Frequencies do not represent the prevalence of alleles.

**Controls.** [controls.csv](controls.csv) verifies the reading of contrasts of [jCell](https://clinicaltrials.gov/study/NCT03073733), [RPE65](https://pubmed.ncbi.nlm.nih.gov/28712537/) and [valproate](https://pubmed.ncbi.nlm.nih.gov/29879277/) for the original intervals. The reconstructed symmetrical normal intervals are diagnostics of approximation. In [XIRIUS](https://clinicaltrials.gov/study/NCT03116113), we reconstructed 2/9, 3/8 and 2/8 from the [results in Part 2](../data/values_by_group.csv). We compared the two active arms to the control in percentage points using later Beta(k + 0.5, n − k + 0.5) for each proportion, with 100 A thousand samples and seed 533564. `estimativa` it is the median contrast in this analysis, different from the estimates published in the other controls. Both credibility intervals include zero. The exercise does not replace the official analysis or constitutes prospective validation of the model. [series.csv](series.csv) describes proportions with exact bilateral binomial intervals of Clopper–Pearson in [H09](https://pubmed.ncbi.nlm.nih.gov/38065067/) and [H10](https://pubmed.ncbi.nlm.nih.gov/42842903/).

## 4. Search priority

The classification is editorial, with [notes and reasons](criteria.csv). On each axis, the index is the sum of weighted notes divided by four, expressed in points from 0 to 100. The hypotheses compared by axis were determined by the type of mechanism. The size of Δ does not directly feed the note.

| Criteria | Weight | How to read the notes from 0 to 4 |
|---|---:|---|
| Functional evidence | 25% | Absent, molecular or structural, animal function, exploratory human function, human function confirmed in controlled comparison. Considers the line of research without giving proven effectiveness to the proposed mechanism. |
| Proximity of the cause | 20% | The segment or replacement, shared secondary pathway, specific pathological branch, causal protein or transcript specific to the eligible allele. The maximum RNA score does not denote permanent correction. |
| Durability | 15% | No comparable human estimate of persistence of the proposed benefit. |
| Security | 15% | No comparable safety estimate for each mechanism in the target population. Known events remain explicit. |
| Robustez | 15% | Absent, uncertain direction, convergent results within the program, convergence between experimental studies, independent clinical confirmation. Limited to 1 if less than 75% of the draw is positive in any alternative or reference persistent scenario at five years, except for the quarterly step. We use intermediate stage for H01–H07 and advanced stage for H08–H10. It is an instability filter defined for this exercise, without clinical interpretation. |
| Theoretical coverage | 10% | Undefined, specific variants, genetic subgroup, various genetic mechanisms, or potential independent of the gene if there is still the necessary tissue. |

The two criteria without estimation are bound by 0 to 4. The resulting 30 points of amplitude represent ignorance. We assume neither safety nor persistent benefit. The conditional order assumes equality between these two criteria. For sensitivity, we randomly selected 100,000 weight vectors from a Dirichlet with total concentration 20 and the means above, seed 533562. In [priorities.csv](priorities.csv), `top_lacunas_iguais` is the fraction of profiles in which the hypothesis leads if the two gaps are equal. In `top_min`She gets the worst value in the gaps and all the best competitors. In `top_max` The opposite occurs. They're not likely to succeed in therapy. Exercise does not evaluate possible errors in other grades.

## 5. Local reproduction

Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0. From the root, with assertions enabled and without network, execute the commands below.

```sh
python3 simulations/model.py
python3 simulations/anchors.py
python3 simulations/compare.py
python3 simulations/prioritize.py
python3 simulations/verify.py
```

To re-extract the original frequencies of H04, use supplementary table 1 in the argument `--rho-source` of `compare.py`. The program checks your SHA-256. The tests cover invariance without effect, internal circuit dependence, causal restrictions, numerical stability, grid integrity, projections recalculation and weight sensitivity. These are not clinical efficacy tests.
