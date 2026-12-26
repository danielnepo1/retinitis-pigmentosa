# Cycle two · Relative RNA within captured photoreceptor classes

## Decision and starting point

Integration base `b4cdda40f14c38fd26f807b696f5c5aceff90840`. The initial staged tree
`b68acf28cf8602acf58055fc233f71ed422b6af2` passed aggregate verification. The [first checkpoint](CHECKPOINT.md)
records the earlier audit and [failed D01 prediction](RESULT.md). D01 remains REFUTED in that comparison.
This extension adds records to the first edition. A second checksum inventory covers new files and
a limited set of code, test and prose replacements. The first receipt and scientific records stay unchanged.

| Dependency | Acceptance condition | Result and remaining risk |
|---|---|---|
| D01 → [D01-E1](HETEROGENEITY.md) | Reproduce the bulk panels, preserve paired resampling and report the direct age contrast | F2 post hoc. Only the P23H P18 family contrast kept its sign across checks. Age dependence remains unresolved. |
| [D02](COMPOSITION.md) | Verify linked counts, RNA, repeatability and an unexposed cohort before evaluation | PROPOSED. Acquisition BLOCKED. In the synthetic F1 model (clinical_n = 0), expression and differential capture bias remain confounded after measuring counts. |
| [D03](D03_PROTOCOL.md) | Authenticate study and mouse mapping. Analyze classes separately, abstain on inadequate coverage, reproduce by a separate calculation | REPORTED. F2 exploratory, no holdout. The sign persisted across all checks for rods only. |
| [D03-E1](SELECTIVITY.md) | Test common normalization and opposing marker sensitivity separately after seeing D03 | F2 post hoc. The cone comparison becomes unavailable under a single opposing marker veto. |
| Integration | Link the new records, test invalid transitions and serve only group summaries | Matrix → Discovery → Cell RNA and Composition. No uploads, new ledger writes or external requests on page load. |

The question and rules were recorded before computing expression summaries in local tree
`ae7303bf77e7090d5b7b456ff9f2d58259eae902`. This identifies local content, without a trusted
time stamp or independent custody. Published findings and file layout were known. The final patch
carries the files and [byte digests](../../manifests/discovery/d03_sources.json), without the local Git objects.
The [history](../../manifests/discovery/history/000006.json) excludes GSE183206 from future unseen
targets by accession. Accession checks cannot detect an aliased cohort or shared animals across series.
Check BioProject, animal, litter, batch and publication links manually before registering another test.

## What the sample shows

The [processed GEO matrix](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183206)
contains 35,264 barcodes from **2 mice per genotype** at P21. Both retinas were pooled per mouse.
The mitochondrial filter and detection threshold exclude the outcome genes. Mouse-level pseudobulks
receive equal weight. A negative contrast means a lower geometric mean relative RNA signal in rd10.
The [group record](../../manifests/discovery/d03_result.json) has all gene shifts and capture flows.

| D03 comparison | Rod panel | Cone panel | Rod minus cone |
|---|---:|---:|---:|
| Primary | −0.8703 | −0.5240 | −0.3463 |
| Strict QC | −0.6735 | Unavailable | Unavailable |
| Alternative labels | −0.8675 | −0.5032 | −0.3643 |
| Alternative denominator | −0.8771 | −0.5282 | −0.3488 |

All contrasts are log₂ differences of relative counts. Both same-sex primary differences were negative
in each class. They give no estimate of a sex effect. The rod direction persisted when each gene was
omitted. Strict QC left **19 WT cone captures** across the group, below the protocol floor even for one
mouse. Missing is distinct from zero. Removing Gnat2 alone moved the cone contrast to −0.2034.
These results condition on capture and operational labels, with no population interval or claim of
absolute RNA loss in individual cells. They do not estimate retinal cell numbers, survival or vision.

[Karademir et al., PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/) already reported lower
Gnat2 in rd10 cones (Fig. 3C). Their [methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/)
include Seurat clustering, additional QC and doublet filtering. Here the same study supplies input
to a distinct, simple label rule. Agreement in direction is expected to be dependent. The
[opposing marker analysis](SELECTIVITY.md) motivates a test of label specificity. No individual
measurement, barcode, matrix or article text is redistributed. Respect [NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)
and the project's [NOTICE](../../NOTICE).

## Reproduce and inspect

Use the unified [environment](../../ENGLISH_EDITION.md), including the Phase 5 HDF5 dependency.
The raw path is local only. Start at the project root. Keep inputs outside the repository.

~~~sh
set -eo pipefail
python -m retina_discovery verify
python -m retina_discovery screen D02
python -m retina_discovery sensitivity D03
python -m unittest discover -s tests/discovery -v
d=$(mktemp -d)
base=https://ftp.ncbi.nlm.nih.gov/geo/series/GSE183nnn/GSE183206
h=GSE183206_aggr_filtered_counts_matrix.h5
m=GSE183206_series_matrix.txt.gz
curl -fsSL "$base/suppl/$h" -o "$d/$h"
curl -fsSL "$base/matrix/$m" -o "$d/$m"
python -m retina_discovery inspect D03 --input "$d/$h"
python -m retina_discovery analyze D03 --input "$d/$h" | cmp - manifests/discovery/d03_result.json
python -m retina_discovery analyze D03-E1 --input "$d/$h" | cmp - manifests/discovery/selectivity.json
python scripts/d03_review.py --input "$d/$h" --metadata "$d/$m"
sha256sum -c --quiet manifests/discovery/cycle2.sha256
~~~

For D01-E1 use the [D01 inputs](README.md) and the [exploration command](HETEROGENEITY.md).
For D03, `--metadata` overrides the default sibling gzip name. [The loader](../../retina_discovery/single_cell.py)
checks both byte digests, reconciles tag punctuation and HDF5 attributes, sorts sparse indices without
merging duplicates, then applies the existing Phase 5 extension checks. Only the targeted rows become dense.
The first loader attempt rejected out-of-order entries. Sorting within barcode preserved the counts.
[Independent replay](../../scripts/d03_review.py) streams the original columns in their supplied order
without importing the engine. Group counts, coverage and flags matched exactly. All estimated contrasts
agreed within 10⁻¹² log₂ units. This checks arithmetic on the same observations.
`verify` and `GET /v4/discovery` check stored records and identities only.
The [aggregate verifier](../../retina_discovery/catalog.py), [selection checks](../../tests/discovery/test_single_cell.py),
[history checks](../../tests/discovery/test_history.py) and [browser exercise](../../tests/matrix/browser.py)
cover different failure modes. Historical inventory digests remain pinned in [revision.py](../../retina_discovery/revision.py).

## Next executable step

Run `python -m retina_discovery screen D02` before proposing new work. Verify whether an independent
cohort provides paired regional counts and cell-resolved RNA plus background controls. If it does,
separate calibration and test animals and establish repeatability, a bias bound and exclusion rules first.
Otherwise keep D02 open. For the next exploratory analysis, prioritize the sensitivity of Gnat2 to
independent cone labels and background RNA. Seek an independently annotated, stage-matched cohort.
A different time point or genotype would be a separate generalization question. The [eligibility
record](../../manifests/discovery/eligibility.json) explains which metadata still need checking.
No prospective, clinical or therapeutic inference is available.
