# Retina Discovery · investigating a failed prediction

A contrast trained in rd10 mouse retina overpredicted the relative loss of rod RNA signal in P23H retina. **Predicting no shift was more accurate.** The result concerns one cross-study prediction. A common pathway, different stages of degeneration and different cell mixtures remain possible. No patient data or treatment guidance.

[Audit and priorities](PLAN.md) · [Frozen protocol](PROTOCOL.md) · [F2 result](RESULT.md) · [Second calculation](REVIEW.md) · [F1 design](DESIGN.md) · [Atlas](NETWORK.md) · [Structure](STRUCTURE.md) · [Next experiments](PRIORITIES.md) · [Checkpoint](CHECKPOINT.md)

## Cycle two · separate follow-ups

[Checkpoint and replay](CYCLE2.md) · [Bulk marker families](HETEROGENEITY.md) · [D02 data requirements](COMPOSITION.md) · [D03 rules](D03_PROTOCOL.md) · [Opposing markers](SELECTIVITY.md)

In Discovery, **Cell RNA** compares alternative filters and **Composition** shows unverified prerequisites and a synthetic example of differential capture bias. D02 remains PROPOSED. D03 uses an exposed source for retrospective exploration only. The original audit and checkpoint describe the first edition. The [cycle two receipt](../../manifests/discovery/cycle2.sha256) supplements the first file inventory.

## Inspect the evidence locally

Use Linux, the [pinned interpreter](../../.python-version) and the [unified requirements](../../ENGLISH_EDITION.md) in an external virtual environment. From the project root run

~~~sh
python -m retina_discovery verify
python -m unittest discover -s tests/discovery -v
python -m retina_discovery relations --node G --question Q12
python -m retina_discovery propose E09
python -m retina_discovery rank
python -m retina_matrix serve --port 3000
~~~

In [Matrix → Discovery](http://127.0.0.1:3000/#discovery), follow D01 to the competing explanations in D02, select a topic and a relation in the atlas, or inspect blocked designs and the research history. The rhodopsin trace is available under Proteins. The other active and completed studies remain in Scientist. `GET /v4/discovery` and `python -m retina_discovery panel` return the same aggregate dossier. The route inherits Matrix access control, runs integrity checks and never reads a private ledger. Verification here confirms file identities, links, arithmetic and the decision rule. It does **not** recompute RNA contrasts or intervals from measurements.

## Reproduce D01 with public originals

Use a fresh directory outside the repository. The commands retrieve the [credited releases](RESULT.md) from GEO. Keep the gzip bytes intact. Check the source conditions and [NOTICE](../../NOTICE) before reuse. No download occurs at application startup or in the test suite.

~~~sh
set -eo pipefail
d=$(mktemp -d)
geo=https://ftp.ncbi.nlm.nih.gov/geo/series
a=$geo/GSE169nnn/GSE169527
b=$geo/GSE334nnn/GSE334684
curl -fsSL "$a/suppl/GSE169527_G764_merged.HTSeq.out.csv.gz" -o "$d/rd10.gz"
python -m retina_discovery predict "$d/rd10.gz" | cmp - manifests/discovery/prediction.json
curl -fsSL "$b/suppl/GSE334684_readcounts.txt.gz" -o "$d/p23h.gz"
python -m retina_discovery replay "$d/rd10.gz" "$d/p23h.gz" | cmp - manifests/discovery/result.json
~~~

For the separate numerical review in the same shell, also retrieve the GEO metadata and the training annotation. This script does not import the engine. It verifies the external inputs, reconstructs both panel digests in memory, recomputes the statistics and checks the numerical review, including the post hoc sensitivity checks.

~~~sh
curl -fsSL "$a/matrix/GSE169527_series_matrix.txt.gz" -o "$d/a.gz"
curl -fsSL "$b/matrix/GSE334684_series_matrix.txt.gz" -o "$d/b.gz"
curl -fsSL https://ftp.ensembl.org/pub/release-67/gtf/mus_musculus/Mus_musculus.NCBIM37.67.gtf.gz -o "$d/gtf.gz"
python scripts/discovery_review.py --rd10 "$d/rd10.gz" --p23h "$d/p23h.gz" \
  --rd10-metadata "$d/a.gz" --p23h-metadata "$d/b.gz" --gtf "$d/gtf.gz"
~~~

A mismatch requires investigation of the input edition or environment. Repeating the analysis cannot restore blindness. The local forecast and protocol commits cited in [REVIEW](REVIEW.md) belong to the original research branch. The aggregate delivery retains the artifacts and their fingerprints. It does not distribute that branch or certify their dates.

## Interfaces and evidence boundaries

| Component | Entry point and contract | Tests in tests/discovery |
|---|---|---|
| Knowledge and causal network | `network.build/query/validate` reuse Origins. Trace hypotheses to the cited experiments. Detect matched-context oppositions, ungrounded claims and same-step loops. | test_network |
| Hypothesis and prioritization | `priorities.propose(edge_id)` drafts a question. `rank()` returns the weighted rationale, missing measurement and status. No automatic registration. | test_priorities |
| Deterministic model and laboratory | `transfer.simulate` maps relative transcript factors to a log₂ shift. `design.analyze` examines the rank and sensitivity of an idealized two-term model across ages. Existing Lab A–C remains the synthetic temporal simulator. | test_design, test_transfer |
| Evidence and validation | `extract.extract` verifies external bytes. `catalog.replay` checks the forecast before opening the target. `transfer.evaluate` scores, resamples and applies the locked rule. Use the CLI for real inputs. | test_transfer, external review |
| Visualization | `catalog.panel` joins aggregate data, scientific limits and provenance. `structure.load` supplies a filtered experimental Cα trace. | test_panel, test_structure, tests/matrix/browser.py |
| Memory and distribution | `history.append` writes a single event to a separate folder. `read_history` checks links and transitions. `revision.updates` restricts the new checksum receipt. | test_history, test_revision |

The first [events](../../manifests/discovery/history) index D01 and D02 retrospectively. They are not evidence of prior registration. Begin new work in a separate directory using a verified copy of the chain. An event links a question and artifact digest. A revision requires a new identifier and a closed predecessor. The allowed paths are PROPOSED → FROZEN → terminal decision, PROPOSED → BLOCKED, and PROPOSED → EXPLORATORY → REPORTED or BLOCKED. Exploratory sources are exposed permanently and can never be reserved as a fresh target. New target series cannot already have been used in this chain. Series IDs alone cannot exclude repeated samples under different accessions. Check BioProjects, animals, batches, aliquots and independent custody before declaring a new reserve. The release dossier has a pinned chain head and explicitly binds D01, D02 and D03 artifacts. A future release must add those bindings for new studies.

The original [English](../../migration/edition.sha256), [Lab](../../manifests/lab/release.json) and [Matrix](../../manifests/matrix/release.json) inventories describe the base. The [additional receipt](../../manifests/discovery/release.sha256) lists changed code, documentation and new artifacts. The checks pin all three original inventories and restrict replacement checksums to the [listed paths](../../retina_discovery/revision.py). Historical data, models, study seals and results cannot be replaced through this layer. The Lab verifier is itself part of Lab's code identity. New simulation identifiers will therefore differ. [Historical replay](../lab/README.md#discovery-release-check) uses the archived verifiers and a separate interpreter. The updated code compares each trajectory and reanalysis in full with that original execution. Use an archived base checkout for direct checks of its old file list. Local receipts do not establish authorship or independent custody.

~~~sh
sha256sum -c manifests/discovery/cycle2.sha256 --quiet
python -m retina_english verify
python -m retina_lab verify
python -m retina_matrix verify
python -m retina_origins verify
python .claude/tools/retina_claims.py
~~~

## Is there already a suitable test for D02?

The [focused PubMed search and methods log](../../manifests/discovery/screen.json) on 26 December 2026 used `(P23H OR rd10) AND (retina OR photoreceptor) AND ("single-cell" OR "single-nucleus" OR "spatial transcriptomics") AND (RNA OR transcriptome)`. Selected full methods in PubMed Central narrow the question. This was a targeted screen and cannot establish absence from the literature.

- [PMID 34799683](https://pubmed.ncbi.nlm.nih.gov/34799683/) · [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8639781/) reports cell-specific changes in phototransduction transcripts in P23H at postnatal week seven (PW7). This makes transcriptional change plausible. Those profiles cannot separate the terms in the younger D01 material.
- [PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/) · [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/) examines rd10 at P21 and early cellular responses. OCT in other littermates does not supply regional cell counts paired to the RNA measurements.
- [PMID 41324324](https://pubmed.ncbi.nlm.nih.gov/41324324/) · [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697692/) uses a Gnat2-deficient background. Gnat2 is part of the prespecified denominator. Do not silently replace it to reuse that comparison.

The next question is how much **residual** RNA imbalance remains after accounting for regional cell counts at the same stage. Recovering cell numbers from the same expression panel would make the test circular. Assess marker specificity, capture bias, repeatability and animal linkage before selecting a new test. Maintain a separate electrical outcome.

Beyond GEO, PubMed and PMC, source checks reached [Ensembl](RESULT.md), [UniProt P08100](https://rest.uniprot.org/uniprotkb/P08100.json), [ClinVar 13013](https://www.ncbi.nlm.nih.gov/clinvar/variation/13013/) via E-utilities, [RCSB 5W0P](https://data.rcsb.org/rest/v1/core/entry/5W0P) and [Reactome visual phototransduction](https://reactome.org/ContentService/data/query/R-HSA-2187338). The human RHO annotation NM_000539.3:c.68C>A (p.Pro23His) and pathway records supply context only. The application needs no live service. These lookups do not establish a human mechanism or a therapy.
