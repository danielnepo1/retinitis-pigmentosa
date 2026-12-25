# C · Müller glia, cycle and functional reserve

**Exploratory review of the aggregates of Phase 5.** The interaction of cycle in the glial lineage contradicted the predicted increase in the RNA panel. Acuity, measured in another system, admits competing explanations. There is no estimate of regeneration or visual benefit in people.

## Scientific data sheet of the adapter

The [protocol 5E/5F](../phase5/PROTOCOLS/GLIA_RNA.md) specifies the comparisons, markers, floors and the role of controls. The [previous RNA protocol](../phase4/PROTOCOLS/RNA.md) sets the pools of PRPF31. We use the [aggregates](../../results/phase5/glia/) with [sources and rights](../../manifests/phase5/glia_sources.csv) and [origin of entries](../../manifests/phase5/glia_inputs.csv). The [original report](../phase5/GLIA_RNA.md) records the preparation of matrices, their limitations and complementary studies. The analysis is retrospective and the reference results were already known.

### 5E · Does the cycle contrast increase in the context of injury?

[Lee et al.](https://pubmed.ncbi.nlm.nih.gov/40133314/) They studied Mice. The fraction per file in percentage points is 100 × positive profiles / retained profiles. For cycle, the panel requires detection of at least two of the four genes Mki67, Top2a, Cdk1 And Pcna. The simple reference maintains the difference between arms observed without injury. The residue is the interaction in percentage points, given by (exposed − control) in d4 minus (exposed − control) in d0. They're cross-sections. The primary hypothesis predicts positive cycle interaction in SMART.

| Drawing and filter | Cycle, pp | Progenitor, pp | Both, pp |
|---|---:|---:|---:|
| SMART · main | −0.354 | +4.037 | 0.000 |
| SMART · strict | −1.379 | +6.942 | 0.000 |
| 10x Main | +3.321 | −4.323 | +0.279 |
| 10x · strict | +6.248 | −0.846 | +0.815 |

In GSE290470, the two d4 control files are given the same weight. Separately, they produce −0.267 and −0.442 pp for cycle in the main filter. Low detection restricts the negative result to the panel and moment observed. In GSE290239, genetic alteration and selection of putativa glia are different. The opposite directions prevent treating this second design as independent confirmation. Both belong to the same study. It is not possible to recover the number of independent animals to build intervals per animal. Prox1 expression does not measure protein transfer.

### 5F · Is the RNA signal uniform?

In organoids [RPGR de Li et al.](https://doi.org/10.6084/m9.figshare.26240633.v5) and [PRPF31](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE307923), each class has CPM = 106 × counting / class library. We require at least 20 cells and 1 CPM in each arm to report log2[(CPM affected + 1)/(CPM control + 1)]. The reference to equality is zero. The comparison uses 12 distinct pools, one per condition and day of each study. Genes and notes repeat pools. Of the 24 contrasts of CLRN1 and STAT3 in Müller, 21 were eligible. The rest of you keep the CPM observed and reason absent.

In RPGR, CLRN1 goes from +1.396 in D150 to −3.045 in D200 by published annotation and from +0.698 to −1.639 by the panel. That contradicts uniformity of direction. In PRPF31, the panel gives −0.329 in D285. D85 control records zero counts below the floor. The small overlap of notes, the confusion between lineage and condition and maturation prevent a causal interpretation. Days between studies are not equivalent stages. We do not infer differentiation, energy flow, survival or integration from these contrasts.

### Function Identifiability

In Lee's panel 7i, the contrast of optomotor acuity between the mean arms in rd10 was +0.0068 in P25, +0.1223 in P35, +0.0398 in P45 and +0.0017 in P60, in the spreadsheet scale. Each difference is the residue in relation to the control. Ages are separated. There are no animal bonds between lines and times. These genetic degeneration data are not matched to acute injury libraries.

**Post-algebraic diagnosis.** Suppose only to test Δ positive contrast Δ is the sum of two unknown contributions, P preservation and I integration of new cells. At each age, the matrix [1, 1] has put 1. The extremes (Δ, 0) and (0, Δ) reproduce the same observation with zero residue per construction, as well as the whole segment between them. It's a saturated fit without external testing. Additivity has not been biologically validated. No portion is measured, and acuity alone does not distinguish the mechanisms. An assisted visual task would also require self-assessment. To discriminate mechanisms, linked data of lineage, survival, destination and functional activity are necessary in the same unit.

## Computer verification

There are no adjusted physiological parameters. The adaptor recalculates from aggregate numerators and denominators and confronts interactions, eligible reasons and differences with the frozen edition, with absolute tolerance of 10⁻¹⁰. Rejects incompatible duplicates and controls. Reproduction tests do not reclassify cells and do not constitute independent biological validation. Descriptive uncertainty includes filters, d4 controls and alternative notes. Absence of independent replication prevents inference by donor or animal.

```sh
python -m unittest discover -s tests/lab -p test_glia_lab.py -v
```
