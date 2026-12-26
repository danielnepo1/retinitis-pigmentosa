# D03-E1 · Does the Gnat family drive the class mean?

**F2, post hoc.** We saw [D03](D03_PROTOCOL.md) and [D01-E1](HETEROGENEITY.md) before
choosing this check. Large changes after dropping Gnat2 and many mixed candidates motivate it.
This annex does not alter the D03 rules, estimate D02 or test a new prediction.

## Rule

Using the exact D03 groups, define S in each class as the rd10 minus WT shift in
log₂[Gnat / √(Cnga × Pde6)] using pooled UMI counts for that class per animal.
Use the corresponding three genes in protocol order. This is also the Gnat shift minus
the mean shift of the other two genes. The common library denominator cancels exactly.
Equal multiplicative scaling of all three genes predicts S = 0. A nonzero descriptive S
is compatible with technical bias or shifts in cell subtype as well as differential expression.
Report both classes for every D03 variant. Missing measurements remain missing.
Do not pool genotypes, ages or studies.

As a stress test, start again with primary QC and primary labels. Veto even one detected
marker of the opposite class. Keep primary denominators, the same per-animal floor and
zero rules. Report class summaries, group counts and any unavailable comparisons.
This can exclude cells due to ambient contamination, doublets or real state changes.
It cannot identify which of those processes occurred. No threshold search or new
robustness label is permitted. A loss of coverage is a negative technical result.

## Results

The [aggregate](../../manifests/discovery/selectivity.json) records the following shifts, in log₂ units.

| D03 rule | S in captured rods | S in captured cones |
|---|---:|---:|
| Primary | −0.0431 | −0.9618 |
| Strict QC | −0.0101 | Unavailable |
| Alternative labels | −0.0430 | −0.9609 |
| Alternative denominator | −0.0431 | −0.9618 |
| Opposing marker veto, post hoc | −0.0494 | Unavailable |

The rod panel shift after the veto was −0.7896. The cone comparison failed the coverage requirement.
After seeing that failure, we counted individual opposing markers to locate the loss.
Gngt1 appeared in **167 of 167 WT** and **561 of 570 rd10** primary cone captures.
The veto retained **0 WT** and **7 rd10** cone captures. The underlying [primary flow](../../manifests/discovery/d03_result.json)
counts mutually exclusive assignments. A rod capture can contain both opsins, so opposing gene counts
can overlap. The veto is an extreme restriction. It does not imply absence of cones in the tissue,
prove contamination, or invalidate the source authors' labels.

The relative Gnat2 shift is larger in magnitude than the other cone marker shifts.
The value of S is unchanged by the alternative denominator, by construction. This does not add a replication.

[PMID 35939447](https://pubmed.ncbi.nlm.nih.gov/35939447/) describes Gngt1 as a rod transducin
subunit. This motivates the label check. It does not establish the origin of any molecule in these
droplets. Gngt1, the gamma subunit marker, is distinct from Gnat1 and Gnat2, the alpha subunit
outcomes. [PMID 33367645](https://pubmed.ncbi.nlm.nih.gov/33367645/) describes cell-free RNA capture
in droplet assays. We did not estimate background or correct counts. The processed matrix contains
filtered barcodes and cannot provide an unfiltered empty-droplet reference.

The next useful discriminator is independent cell annotation, background controls and matched spatial
RNA in replicate animals. A persistent relative Gnat2 shift after those controls would weaken a simple
background explanation. Its disappearance with adequate precision would weaken selective regulation.
Do not combine these P21 rd10 estimates with P18 P23H bulk contrasts to infer a mechanism.

[Reproduction and limitations](CYCLE2.md) · [Independent implementation](../../scripts/d03_review.py)
