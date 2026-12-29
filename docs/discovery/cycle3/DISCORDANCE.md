# D03-E3 · Is overlap with primary rod calls necessary for the reversal?

**No, in this arithmetic comparison.** The alternate rod-minus-cone panel
contrast remained positive after excluding all alternate cone calls also
assigned to rods by the primary rule. It remained positive when primary mixed
calls were excluded as well. These checks challenge one narrow explanation for
the [D03-E2 sensitivity](SINGLECELL.md#L3). They cannot distinguish an error
in either label rule from a true shift in the captured cells.

F2 post hoc · v1 · 28 December 2026 UTC · Q08 · no holdout or clinical observations.
[Locked question](../../../manifests/discovery/cycle3/discordance_protocol.json#L3) ·
[Aggregate record](../../../manifests/discovery/cycle3/discordance.json#L14) ·
[Calculator](../../../retina_discovery/c3_discordance.py#L33)

## Which alternate cone calls enter the analysis?

The second rule calls cones on the basis of two or more of Gngt2, Pde6h and
Cngb3 without a concurrent alternate rod call. The [original rule](../D03_PROTOCOL.md#L24)
uses a different set of markers. Both exclude the six outcomes from identity
and QC. Among the alternate cone calls, [primary labels](../../../manifests/discovery/cycle3/discordance.json#L14)
partition the group as follows.

| Genotype | Primary cone | Primary rod | Primary mixed | Primary unassigned | All alternate cones |
|---|---:|---:|---:|---:|---:|
| WT | 163 | 49 | 59 | 96 | 367 |
| rd10 | 533 | 266 | 225 | 490 | 1,514 |

These are counts of captured barcodes. The animal remains the unit of analysis.
The overlap comprises 49/367 WT and 266/1,514 rd10 alternate cone calls also
assigned to primary rods. The second removal leaves only primary cones and
primary unassigned captures among the alternate cones. Neither removal
relabels any capture or changes the alternate rod pool.

## The sign persists in both checks

All entries use the same four P21 mice, two per genotype. Within each assigned
class and animal, pool each gene's UMIs and divide by all pooled UMIs. Compute
log₂ CPM before averaging genes and animals. Estimate rd10 minus WT with
equal animal weights. Use [D03-E1 selectivity](../SELECTIVITY.md#L9) for S.
Require at least 20 captures per class in each animal and positive pooled
counts for each class gene. Both classes cleared both gates in all four mice
in both checks. No imputation or per-barcode interval was used.

| Cone selection | WT / rd10 | Rod shift | Cone shift | Rod minus cone | Cone S |
|---|---:|---:|---:|---:|---:|
| [All alternate](../../../manifests/discovery/cycle3/discordance.json#L77) | 367 / 1,514 | −0.6322 | −0.9253 | +0.2932 | −0.8291 |
| [Exclude primary rods](../../../manifests/discovery/cycle3/discordance.json#L155) | 318 / 1,248 | −0.6322 | −0.9126 | +0.2805 | −0.8277 |
| [Exclude primary rods and mixed](../../../manifests/discovery/cycle3/discordance.json#L194) | 259 / 1,023 | −0.6322 | −0.8475 | +0.2153 | −0.9309 |

The [prediction](../../../manifests/discovery/cycle3/discordance_protocol.json#L7)
required loss of the positive sign if inclusion of primary rod calls was
necessary. Both estimates contradict that necessity. This does not rule out
rod material in the other categories, including unassigned captures. It also
cannot show that the shift belongs to genuine cones. The [agreement comparison](SINGLECELL.md#L78)
changes **both** class pools. It is a different comparison from the two
removals. The largest remaining identification gap is whether RNA-based labels
select different mixtures by genotype. Orthogonal anatomical identities and
library-specific background controls are needed to test that explanation.
The sign check concerns these pooled measurements only. The sample does not
provide a reliable population interval. Correction remains **BLOCKED**.

## Verification and dependencies

D03-E2 aggregate shifts and overlap sizes were known before the local E3 plan.
There is no trusted timestamp or independent custody. This is a separate
implementation in the same workspace. It uses the same [authenticated GEO
files](../../../manifests/discovery/d03_sources.json#L2) from
[Karademir et al.](https://pubmed.ncbi.nlm.nih.gov/35413909/), with the same
[access limits](SINGLECELL.md#L14). No new sequencing, correction or external
comparison was performed.

The [sparse replay](../../../retina_discovery/c3_discordance.py#L107) checks
E2 before tabulating discordance. It recomputes QC by sparse feature exclusion,
counts nonzeros and sums UMIs by column, uses Boolean marker combinations and
calculates fractions on the CPM scale. It imports no E2 calculation. Primary,
alternate and same-class agreement counts, coverage and the triple-marker
context agreed exactly. The [maximum absolute difference](../../../manifests/discovery/cycle3/discordance.json#L34)
across their gene, panel, between-class and S shifts was 1.58 × 10⁻¹⁵ log₂
units. This verifies arithmetic in a shared cohort, without independent
biological replication.

Use Linux x86-64, CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and h5py
3.15.1 as in the [project setup](../../../ENGLISH_EDITION.md#L5). No random
draws. Keep both original files in an external directory.

~~~sh
set -eo pipefail
python3 -m retina_discovery.c3_discordance "$INPUT_DIR" | cmp - manifests/discovery/cycle3/discordance.json
python3 -m unittest discover -s tests/discovery -p test_c3_discordance.py -v
~~~

The [offline checks](../../../tests/discovery/test_c3_discordance.py#L11)
verify count identities, fixed rod estimates, blocked partial contrasts,
control calculations and source receipt integrity. Only external replay checks
all HDF5-based results. No observation of individual cell identity, empty
droplets, electrical function or survival was made.

## D03-E4 v1 · Can a single added category account for the sign?

After E3 we [specified all eight combinations](../../../manifests/discovery/cycle3/subsets_protocol.json#L1).
Hold alternate rods at −0.632167 and keep shared cone calls in every row. Add only alternate cone
captures from the stated primary categories. Four corners were already known or derivable from
E2/E3, including the first row by subtraction. This differs from E2 agreement, which also restricts
rods. The new comparison asks if a positive difference occurs exactly when unassigned captures
are added. The answer is **no** in this grid. This is a local, post hoc F2 check on exposed data.

| Added primary categories | WT / rd10 cones | Cone panel | Rod − cone | Cone S |
|---|---:|---:|---:|---:|
| None | 163 / 533 | −0.4746 | −0.1576 | −0.9663 |
| Unassigned | 259 / 1023 | −0.8475 | +0.2153 | −0.9309 |
| Mixed | 222 / 758 | −0.6641 | +0.0319 | −0.8528 |
| Rod | 212 / 799 | −0.6464 | +0.0142 | −0.9637 |
| Unassigned + mixed | 318 / 1248 | −0.9126 | +0.2805 | −0.8277 |
| Unassigned + rod | 308 / 1289 | −0.8576 | +0.2254 | −0.9325 |
| Mixed + rod | 271 / 1024 | −0.7632 | +0.1310 | −0.8519 |
| All three | 367 / 1514 | −0.9253 | +0.2932 | −0.8291 |

All four mice cleared the E2 coverage gates. Each single addition was sufficient in this
calculation, none necessary. Two results lie close to zero. No confidence in their population signs
is implied. These nested choices share captures, animals and possible error. The sign of S stayed
negative across the grid. It remains compatible with subtype shifts, relative increases of the
comparators or measurement bias. Neither a causal source of contamination nor preferential
biological damage follows. Do not count these as eight replications.

[Dual replay](../../../scripts/c3_subsets.py#L25) constructs inclusions by union using E2 and
by complement using E3. Selected masks agree exactly, pooled shifts to <2.34×10⁻¹⁵ log₂.
[Full group record](../../../manifests/discovery/cycle3/subsets.json#L1) · [commands](../VERIFY.md).
