# Reproduction and quality control

Frozen edition on 12/24/2026 UTC. The scripts use paths relative to the repository. Gross public data is in the sister folders `fontes` and `fase2cache`- Out of Git. Do not publish data from persons, credentials, matrices with individual identifiers or protected texts. Curated files use tab and UTF-8. The calculated tables use comma and decimal point. Open identifiers and symbols as text.

## Check this edition without network

The two commands below use the default Python library. Run from the repository root with the assertions enabled.

```sh
python3 scripts/verify.py
python3 scripts/verify_phase2.py
```

The first one checks the initial collection and extraction of results. The second gives identifiers, exclusion of retractions, citations, local destinations and anchors, links between tables, organoids filters, sensitivity markers, direction in the external test, data correspondence and panel and PDF file. Recalculate 2,837 hypergeometric tests by combinatorial and adjusted values, in addition to overlaps in two limits. These are tests of consistency and computational reproduction, without clinical validation.

The [panel](../Dashboard.html) and the four pages of curatorship can be reconstructed with `python3 scripts/network.py` followed by `python3 scripts/dashboard.py`. Edit the source TSV files before generating their README. For visual verification, we used Chromium with Playwright 1.62.0 and pypdf 6.21.4. The first program tests navigation to 375 and 1,280 pixels without accessing the network. The second prints the [Report HTML](../reports/cross-study-analysis.html) in five pages A4 and gives margins and links.

```sh
python3 scripts/test_dashboard.py
python3 scripts/report.py
```

## Redo the collection in another edition

Use a copy in new folder, with both brother directories empty. The answers are stored locally. Copy old caches to a new edition mix dates and you can re-use a query whose text changed. Update first to [start base](../docs/method.md) if necessary. In Python 3.12, the tested versions of scientific libraries are in the requirements file.

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/expand.py
python3 scripts/sources_phase2.py
python3 scripts/genes.py
python3 scripts/matrices.py
python3 scripts/expression.py
python3 scripts/organoids.py
python3 scripts/screening.py
python3 scripts/rdh12.py
python3 scripts/network.py
python3 scripts/dashboard.py
```

PubMed is consulted by [expressions](../literature/queries.tsv) and by manual selection. The collector refuses truncation of results and confers the PMIDs. In an update, investigate changes, retractions, duplicates, preprints and early publication dates. Review the curatorship, texts, panel, PDF and tests before publishing other totals.

## Methods and provenance

- [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/api) provides 36 selected records, with 25 overlapping to the initial 330. Total 341 NCTs. The set of 36 is directed, without pretense to represent all external assays. The result fields indicate deposit on the platform. Planned and effective participants are discriminated against. Detailed extraction of values per arm from the initial phase remains restricted to its own cutout.
- [Open Targets](https://platform.opentargets.org/) provides the associations consulted with 12 [MONDO identifiers](../other-diseases/conditions.tsv). Endpoints and fields are in [sources_phase2.py](../scripts/sources_phase2.py). [PubChem](https://pubchem.ncbi.nlm.nih.gov/) and [ChEMBL](https://www.ebi.ac.uk/chembl/) They identify molecules. A chemical identity does not inform potency, ocular bioavailability or clinical use.
- [HGNC](https://www.genenames.org/), [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/), [Reactome](https://reactome.org/) via [Enrichr](https://maayanlab.cloud/Enrichr/) and [MSigDB](https://www.gsea-msigdb.org/gsea/msigdb/) They support the genetic panel and the road tests. Versioned URLs of collections in [genes.py](../scripts/genes.py). The repository stores the intersect results without redistributing full libraries. See the conditions of use of each font.
- [CELLxGENE](https://cellxgene.cziscience.com/) provides seven H5AD. [Version list](../gene-expression/matrices.csv) with links, size and SHA-256. Primary whole counts in X or raw/X, Ensembl mapping, sum per person and class, normalization by all counts of that person and class, minimum of 20 cells and two people per summary. The frequency detected is the median among people in the cell fraction with positive count. Regional analysis recalculates filters. The macroglial category is separated from Müller.
- [GEO](https://www.ncbi.nlm.nih.gov/geo/) provides [model matrices](../gene-expression/geo.csv) and [RDH12 series](../gene-expression/rdh12_sources.csv). The scripts check SHA-256. In RP2 and PRPF31, we use counts per million per library and the order of groups of the GEO metadata. In CEP290 We used it. CPM published, only the affected lineage. In RDH12 we use published VST. [Rational and limitations](../gene-expression/README.md).
- The search for context of citations in the scite returned parameter error. Support or rebuttal indices of this platform were not produced. The counterpoints come from the directed reading of the publications, abstracts and records indicated. There was no systematic double review or independent clinical validation.

## Editorial criteria

The primary record and publication may contain different sizes per cohort or moment. We prefer primary outcome, explicit analysis population, comparable control and sufficient follow-up. Data without control, anatomical measurements, secondary signs and analogies are interpreted by themselves. The [set of controls](../negative-results/README.md) verifies whether the classification preserves negative results. We don't estimate cure probabilities. External links and recruitment status may change after collection.
