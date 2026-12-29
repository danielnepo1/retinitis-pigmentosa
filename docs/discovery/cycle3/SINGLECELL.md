# D03-E2 · Does the choice of cell labels change the conclusion?

**F2, post hoc · Q08 · 28 December 2026 UTC · v1.** The ordering of the rod and
cone panel shifts **reversed** under a second marker rule. Both panel estimates
remained negative. The relative cone Gnat2 contrast S also remained negative in
the two new comparisons. Cell identity and contamination remain unresolved.
The same four mice supplied every comparison.

[Local plan and prior exposure](../../../manifests/discovery/cycle3/singlecell_protocol.json#L2) ·
[Aggregate results](../../../manifests/discovery/cycle3/singlecell.json#L125) ·
[Independent calculation](../../../retina_discovery/c3_singlecell.py#L78)

## Historical reproduction

[Karademir et al., PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/)
already describe reduced Gnat2 in rd10 cones. The [source receipt](../../../manifests/discovery/d03_sources.json#L2)
identifies GEO GSE183206, PRJNA759613, a depth-normalized Cell Ranger 3.0.1
aggregate and its series metadata. We used both original files with their exact
compressed or HDF5 byte digests. They remain external research inputs under
[NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/). We found
no separate license in the two files and assume no redistribution rights.

* [Metadata checks](../../../retina_discovery/c3_singlecell.py#L46) reconcile P21
  mouse retina, genotype, sample title, GSM order and numbered GEO tags with
  HDF5 library and condition attributes. GSM5553304–GSM5553307 map in order to
  tags 1–4, rd10 male, rd10 female, WT male and WT female. GEO writes an
  underscore, actual suffixes use a hyphen. The [study methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/)
  supply the biological link, both retinas pooled per mouse. There are **two
  mice per group**. This checks consistency of the released mapping, without
  authenticating the original tissue.
* [Feature checks](../../../retina_discovery/c3_singlecell.py#L78) require
  unique symbol and Ensembl ID matches for every target and label. The
  [IDs](../../../manifests/discovery/cycle3/singlecell.json#L44) come from the
  release, without an independent reannotation. We checked positive integer
  entries, sparse dimensions, unique coordinates and unique tagged barcodes.
  Integer block sums include all gene expression features. Six targets are
  excluded from QC, with mitochondrial features called by case-insensitive
  `mt-` prefix. The [historical thresholds](../D03_PROTOCOL.md#L22) and
  [opposing marker veto](../SELECTIVITY.md#L18) were unchanged.
* [Independent arithmetic](../../../retina_discovery/c3_singlecell.py#L149)
  pools UMIs within each animal and assigned class. For each gene, form the
  exact rational product of the two same-sex rd10/WT ratios of pooled fractions.
  Each fraction divides gene UMIs by all pooled UMIs, or by non-outcome UMIs
  for the scaling sensitivity. CPM factors cancel. For products a, b, c in
  [protocol order](../D03_PROTOCOL.md#L38), the equal-mouse gene shift for a
  is log₂(a)/2. The panel shift is log₂(abc)/6 and [S](../SELECTIVITY.md#L9)
  is log₂(a²/bc)/4. A common denominator cancels from S. This is an algebraic
  property, with no additional biological observations.
* The calculator imports neither historical numerical implementation.
  [Checks against the records](../../../retina_discovery/c3_singlecell.py#L229)
  agreed exactly for historical counts, missingness, class status, same-sex
  categories and sensitivity flags. The [largest absolute discrepancy](../../../manifests/discovery/cycle3/singlecell.json#L102)
  was 2.22 × 10⁻¹⁵ log₂ units. The negative result for strict-QC cone
  coverage and the veto failure both reproduced. The original D03 direction
  flag remains complete and stable for rods only.

## New sensitivity on exposed data

The protocol was fixed locally after seeing D03, D03-E1 and HDF5 feature
identities, before scoring the new labels. There is no external timestamp
or independent custodian. The [new rule](../../../manifests/discovery/cycle3/singlecell_protocol.json#L19)
requires both Nrl and Nr2e3 for rods, and two or more of Gngt2, Pde6h and
Cngb3 for cones. A vote requires one or more UMIs. Both positives are mixed.
Neither positive is unassigned. A separate comparison keeps only same-class
intersections with the primary rule. Either mixed assignment remains mixed.
Both comparisons retain primary QC, denominators and coverage rules.

These cone markers are distinct from the original assignment genes and
all six outcomes. They are biologically related to the outcomes. See
[Gngt2, the gamma subunit](https://pubmed.ncbi.nlm.nih.gov/35939447/),
[Pde6h](https://pubmed.ncbi.nlm.nih.gov/25739440/) and
[Cngb3](https://pubmed.ncbi.nlm.nih.gov/18665891/). Gngt2 and the outcome
Gnat2 name different genes. The rod rule reuses two primary markers, both
reported to change in degenerating rods in the [source article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/).
These choices stress assignment sensitivity. They do not establish independent
anatomical identity. Disease may change the probability of passing a label
threshold even at identical background levels.

### Relative UMI shifts, rd10 minus WT in log₂ units

| Rule | Rod panel | Cone panel | Rod minus cone | Rod S | Cone S |
|---|---:|---:|---:|---:|---:|
| [D03 primary](../../../manifests/discovery/cycle3/singlecell.json#L279) | −0.8703 | −0.5240 | −0.3463 | −0.0431 | −0.9618 |
| [D03 strict QC](../../../manifests/discovery/cycle3/singlecell.json#L381) | −0.6735 | — | — | −0.0101 | — |
| [D03 restricted assignment](../../../manifests/discovery/cycle3/singlecell.json#L228) | −0.8675 | −0.5032 | −0.3643 | −0.0430 | −0.9609 |
| [D03 alternate scaling](../../../manifests/discovery/cycle3/singlecell.json#L330) | −0.8771 | −0.5282 | −0.3488 | −0.0431 | −0.9618 |
| [D03-E1 veto](../../../manifests/discovery/cycle3/singlecell.json#L428) | −0.7896 | — | — | −0.0494 | — |
| [D03-E2 alternate labels](../../../manifests/discovery/cycle3/singlecell.json#L177) | −0.6322 | −0.9253 | +0.2932 | −0.0253 | −0.8291 |
| [D03-E2 agreement](../../../manifests/discovery/cycle3/singlecell.json#L126) | −0.6173 | −0.4746 | −0.1427 | −0.0248 | −0.9663 |

### Coverage by rule

Every pair below is **WT / rd10**. Both retinas from each animal entered one
library. Group totals were 17,473 / 17,791 captured barcodes. Primary QC
removed 860 / 1,160 and strict QC removed 8,531 / 8,505. The mutually
exclusive counts below partition the QC survivors. The last columns count
animals with adequate coverage, retaining no individual measurements.

| Rule | Rod | Cone | Mixed | Unassigned | Rod mice | Cone mice |
|---|---:|---:|---:|---:|---:|---:|
| Primary or scaling | 15,344 / 10,974 | 167 / 570 | 179 / 666 | 923 / 4,421 | 2 / 2 | 2 / 2 |
| Strict QC | 8,570 / 7,138 | 19 / 133 | 46 / 192 | 307 / 1,823 | 2 / 2 | 0 / 2 |
| Restricted assignment | 15,340 / 10,958 | 166 / 558 | 179 / 666 | 928 / 4,449 | 2 / 2 | 2 / 2 |
| Veto | 13,889 / 8,834 | 0 / 7 | 179 / 666 | 2,545 / 7,124 | 2 / 2 | 0 / 0 |
| Alternate labels | 13,072 / 5,954 | 367 / 1,514 | 158 / 697 | 3,016 / 8,466 | 2 / 2 | 2 / 2 |
| Agreement | 13,034 / 5,851 | 163 / 533 | 265 / 1,072 | 3,151 / 9,175 | 2 / 2 | 2 / 2 |

A dash means the class failed the coverage rule in at least one animal.
Each class required positive pooled counts of all three outcomes and at least
20 captures per mouse, or 50 for strict QC. No substitutions, pseudocounts,
animal exclusions or intervals from barcodes were used. Gngt1 was detected
in [167/167 WT and 561/570 rd10 primary cone captures](../../../manifests/discovery/cycle3/singlecell.json#L73).
Their loss under the veto cannot distinguish background RNA, coexpression
or doublets. No conclusion about cone depletion follows.

### What failed and what remains plausible

The negative cone S survived this particular label challenge. The original
ordering of the class shifts did not. Only 163/367 WT and 533/1,514 rd10
alternate cone calls also met the primary cone rule. The agreement subset
retains most original cone calls, so its similarity to D03 offers little
independent information. Both class definitions changed together. These
comparisons alone cannot identify which assignments account for the reversal.

A [context check](../../../manifests/discovery/cycle3/singlecell.json#L5)
kept all primary-QC captures with Glul, Rlbp1 and Slc1a3 detected. These are
[Müller-associated genes](https://pubmed.ncbi.nlm.nih.gov/18437242/).
Neither photoreceptor labels nor outcomes entered that condition. Both
libraries in each group had at least 20 such captures. Of 98 WT and 297
rd10 captures, 43 and 140 also passed primary rod assignment, 0 and 5
passed primary cone assignment, and 86 and 273 had Gngt1. This candidate
control is an unsafe proxy for a blank. Its marker overlaps cannot estimate
contamination, true doublet frequencies or Müller cell abundance.

Ambient correction remains **BLOCKED**. All estimates above are uncorrected.
The filtered H5 lacks a direct empty-droplet reference. A different algorithm
on these same UMIs cannot establish the true labels. Prioritize matched library
backgrounds with independently established photoreceptor identities, regional
counts and spatial RNA. Loss of the cone S shift with adequate coverage and
precision in such measurements would weaken selective regulation. Its persistence
would challenge a simple assay-specific artifact. No assay here measures absolute
RNA, survival, electrical response or vision. Two mice per arm provide no
reliable population interval for these post hoc contrasts.

## Reproduce

Use the [unified environment](../../../ENGLISH_EDITION.md#L5) and the two
[GEO files](../CYCLE2.md#L63) in one external directory with their original
filenames. The recorded run used Linux x86-64, CPython 3.12.14, h5py 3.15.1
and NumPy 2.3.5. The calculation is deterministic with no random draws.

~~~sh
set -eo pipefail
python3 -m retina_discovery.c3_singlecell "$INPUT_DIR" | cmp - manifests/discovery/cycle3/singlecell.json
python3 -m unittest discover -s tests/discovery -p test_c3_singlecell.py -v
~~~

The [offline tests](../../../tests/discovery/test_c3_singlecell.py#L12)
exercise coverage, zeros, unequal capture counts, common denominators,
missing measurements, QC boundaries, vote exclusions and aggregate consistency.
They cannot rederive estimates from the external matrix. Only the first command
checks the original inputs and recomputes all contrasts. No reads, unfiltered
droplets, externally authenticated annotations or independent animals were checked
by this calculation.
