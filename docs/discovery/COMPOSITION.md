# D02 · Can cell composition account for the bulk RNA contrast?

**PROPOSED · acquisition BLOCKED.** The [question](../../manifests/discovery/questions.json#L15)
stays open. The [metadata screen](../../manifests/discovery/eligibility.json#L1) found no
verified combination of independent regional counts, bulk RNA and cell-resolved RNA
from the same animals. Neither the equivalence margin nor the sample-size rule has
been set. The calculations below are **synthetic F1, clinical_n = 0**.

## What the screen can resolve

[screen()](../../retina_discovery/composition.py#L111) reads the local metadata receipt
only. Each source gets a list of unverified prerequisites, including the complementary
RNA measurement. Missing means unverified in this targeted review. A series record,
sequencing run or captured cell cannot establish the number of independent animals.

| Source | How to audit the study design | Limit for D02 |
|---|---|---|
| [GSE183206](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183206) | Compare GEO age and genotype with [sample preparation and Fig. S1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/). Both retinas were pooled within each mouse. | OCT used other littermates. [D03](D03_PROTOCOL.md) explores relative RNA within captured classes. It cannot supply independent counts or an absolute per-cell RNA scale. |
| [GSE296646](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296646) | Group the optic cup records by time point and genotype. Distinguish P347S from P23H. | Replication of the P18 rd10 contrast is unverified. Tissue and stage require review. |
| [PRJNA707351](https://www.ebi.ac.uk/ena/browser/view/PRJNA707351) | Compare [ENA library aliases](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJNA707351&result=read_run&fields=study_accession,sample_alias,sample_title&format=tsv) with [single-cell preparation](https://pmc.ncbi.nlm.nih.gov/articles/PMC8639781/). Libraries share animal labels. | PW7 P23H RNA cannot stand in for counts linked to younger samples. |
| [GSE281959](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE281959) | Check age and genotype on each record and [total RNA extraction](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM8633565&targ=self&form=text&view=brief). | Bulk measurements alone cannot distinguish the explanations. Keep the outcomes unopened. |

For GEO, use series metadata with `targ=self&form=text&view=full` and the listed
sample accessions with `targ=self&form=text&view=brief`. No measurement table is
required. The screen neither requests data nor establishes a fresh reserve.
Do not join cohorts by genotype alone or use [D01](PROTOCOL.md) studies as unseen data.

## What would identify a residual?

Extend the [ideal model](DESIGN.md) at a single age and retinal region. Form a
mutant-minus-WT contrast of animal means on the log₂ scale. Use the same panel
and weights as in the [bulk definition](PROTOCOL.md#L11).

**Y = C + R + B + e**

- **Y** is the bulk rod-to-cone panel contrast.
- **C** is the contrast in log₂ regional rod-to-cone number ratio from independent counts.
- **R** is the contrast in the log₂ ratio of panel geometric means of transcript
  abundance per cell in the corresponding classes.
- **B** is the differential log₂ bias in that ratio, such as genotype-dependent capture.
- **e** represents remaining measurement error. The displayed **Y − C − B** is a
  conditional residual **R + e**. Moving an assumed bias by a given amount moves the
  residual by the same amount in the opposite direction.

The factorization assumes positive signals and class-specific genes whose total
abundance scales with cell number times mean abundance per cell. Contamination,
changing marker specificity or regional mismatch may violate it. Inferring cell
numbers from the outcome panel would make the comparison circular.

[analyze()](../../retina_discovery/composition.py#L82) computes the rank and
identifiable terms in the noise-free equations. With only Y and C, adding any
amount to R and subtracting it from B leaves the observations unchanged. Even a
new assay reading R + B repeats the ambiguity. A separately calibrated reading of
B or an independent absolute R can break it. A bound on B only limits the possible
range of R. Replicating bulk alone cannot remove this ambiguity.

## Decision rule to test in simulation

Before a new study, use separate calibration animals to measure repeatability,
marker specificity and differential capture. Include a no-change control and a
known shift. Set a positive tolerance δ justified by biological relevance and
assay precision. Freeze the bounds, sample-size and exclusion rules, paired
interval method, coverage, control thresholds and replication criterion before
opening the independent test. Account for litter and batch. Keep paired
measurements together when estimating uncertainty.

[SyntheticRule](../../retina_discovery/composition.py#L35) takes a fixed δ and
bias range [bₗ, bᵤ]. Given [L, U] for the paired Y − C contrast including
measurement uncertainty, it returns the envelope **[L − bᵤ, U − bₗ]**.
Subtracting independent marginal confidence limits does not guarantee paired
coverage. The routine estimates neither confidence levels nor bias from tissue.

| Synthetic state | Condition |
|---|---|
| BLOCKED | Missing tolerance, paired interval or bias range, or controls did not pass. |
| WITHIN_MARGIN | The entire envelope lies inside the closed band [−δ, δ]. This allows a nonzero residual. |
| OUTSIDE_MARGIN | The envelope lies strictly above or strictly below the band. A reproducible departure would challenge the composition-only model in that setting. |
| INDETERMINATE | All other overlaps, including a wide interval containing the entire band. |

~~~sh
python -m retina_discovery screen D02
python -m unittest discover -s tests/discovery -p test_composition.py -v
~~~

The [tests](../../tests/discovery/test_composition.py) use arbitrary synthetic
values to check boundaries and sensitivity to wider bias ranges. An immutable rule
object does not certify prior registration. None of these calculations decides
D02, distinguishes a causal pathway or tests visual function. Independent
electrical measurements would address a different outcome.
