# How the base was built

Collection in **24/12/2026**UTC time. Aggregated public data. The search for PubMed and ClinicalTrials.gov was complemented with public APIs for batch processing. The criteria below allow you to play the counts from the files delivered. Live services may change records or associations in a new query.

## Literature

The main consultation of the [PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=retinitis+pigmentosa) used automatic mapping of terms and two input windows to avoid the limit of 9,999 ESearch identifiers. The effective time limit is the query, even when the window indicates the whole year.

| Executed consultation | PMIDs recovered |
|---|---:|
| `retinitis pigmentosa AND 1800:2015[edat]` | 9,972 |
| `retinitis pigmentosa AND 2016:2026[edat]` | 6,617 |
| `("rod cone dystrophy"[tiab] OR "rod-cone dystrophies"[tiab] OR "Usher syndrome"[tiab] OR RPE65[tiab] OR RPGR[tiab] OR USH2A[tiab]) NOT (retinitis pigmentosa)` | 1,970 |
| Retrieveable references from Orphanet and ClinicalTrials.gov still without entry in previous searches, including context | 270 |
| **Total after conference by PMID** | **18,829** |

The first expression was translated by PubMed as `"retinitis pigmentosa"[MeSH Terms] OR ("retinitis"[All Fields] AND "pigmentosa"[All Fields]) OR "retinitis pigmentosa"[All Fields]`. No language or type filter. Includes reviews, chapters, reports, letters, corrections, animal models and peripheral mentions. The entry window differs from the date of the magazine edition. Fifteen items indicate an editorial year after 2026, but were already available in the collection.

[ESarch and EFetch of the NCBI](https://www.ncbi.nlm.nih.gov/books/NBK25501/) They provided the metadata. The PMID sets of each batch were checked. Temporary XML was used to extract identifiers, references and indicators, without reproducing abstracts or full texts on delivery. The index preserves nine entries marked as withdrawn by `Retracted Publication` or `RetractionIn`. They were excluded from the titer count per gene and from the selected synthesis. Other corrections or alerts may not have been detected. [NLM Terms](https://www.ncbi.nlm.nih.gov/home/about/policies/)

## Records and numbers

A [ClinicalTrials.gov v2 API](https://clinicaltrials.gov/data-api/api) was consulted with `query.cond=Retinitis Pigmentosa`, no phase restriction, status, design or country. The version was 2.0.5, with data from 22/12/2026 at 10:00:05, according to the provider. The total reported was equal to the full page of 330 studies. Selected fields are in [collect.py](../scripts/collect.py). For 41 with `hasResults=true`, the results were recovered by NCT and the update dates were checked. The overall situation does not determine access by centre or effectiveness.

- **Studies.** The identification is NCT. `inscritos` may represent an estimate or effective count, as appropriate, `contagem`. The population of an outcome may be smaller. `resultados` only reflects the presence of the result module on the platform. `primarios` gathers measures and deadlines according to the protocol in the recovered version. There was no audit of historical versions or outcome changes.
- **Outcomes and groups.** The key is the NCT plus the outcome number in the result list. There are lines without inferential test, and a single outcome can have several analyses, groups, times and categories. The group table maintains unit, denominator informed when available, measurement, dispersion and limits. The most specific denominator available has priority. There are measurements per group for 89 of 91 primary. [Sirius](https://clinicaltrials.gov/study/NCT05158296?tab=results) and [Celeste](https://clinicaltrials.gov/study/NCT05176717?tab=results) were closed before making such measurements available. The outcome table keeps the analyzed population fields when filled out. Absent fields are not worth zero. The order of the groups does not define the sense of a contrast alone. See the source before interpreting values. All secondary measures or tables of adverse events were not extracted.
- **Links.** Each NCT–PMID pair is unique. `CT_BACKGROUND` indicates context, `CT_RESULT` a result reference and `CT_DERIVED` a bond derived by the record. `PUBMED_NCT` comes from the expression NCT followed by eight digits in the title, abstract or database identifier PubMed. The union is restricted to the collected NCTs and contains 672 pairs. The presence of the NCT may be only mentioned. The absence may result from incomplete indexation. The editorial links of the forms add context, but do not change the automatic counts.
- **Screening.** Among the 218 interventional records, 96 were completed and 36 were completed and randomized. An editorial classification of these 36 was made by title, conditions and outcomes in retina, ocular, psychosocial or transport complication and systemic disease. Mixed cases with retinal objective were maintained. `analyze.py` lists the eight exceptions. A single-reading screening does not replace duplicate selection. The ongoing, interrupted and non-randomized assays were maintained in the broad index.
- **Chips.** Intentional narrative selection of 38 questions and comparisons supported by 45 different PMIDs, 22 NCTs and complementary sources indicated in the lines. Controlled assays, follow-up, natural history studies, mechanisms with plausibility, negative results, risk and differences between initial and confirmatory studies were prioritized. Summary based mainly on abstracts, fields of records and additional documents. There was no double extraction, GRADE classification, formal bias evaluation or meta-analysis. The chips are not independent units. When several identifiers appear in the same line they contextualize the question together, without assuming that every article reports results of each record.

The [Dutch record of LUMEOS](https://onderzoekmetmensen.nl/en/node/52296/pdf) and [evaluation of the RESTOR ICER](https://icer.org/wp-content/uploads/2026/06/ICER_Retinitis-Pigmentosa_Unmasked-Final-Report_061026.pdf) they were used as external sources and distinguished from peer-reviewed articles. A [Anvisa letter](https://www.gov.br/anvisa/pt-br/assuntos/sangue/terapias-avancadas/ensaios-clinicos-autorizados/cartas-de-aprovacao/carta-de-aprovacao-luxturna.pdf/@@download/file) and [FDA fiche](https://www.fda.gov/vaccines-blood-biologics/cellular-gene-therapy-products/luxturna) delimit the Luxturna indication. Health records, coverage, eligibility and local availability are separate issues.

## Genes and functions

[Orphadata, product 6 in English](https://www.orphadata.com/data/xml/en_product6.xml) of 12/14/2026, version 1.15. The selection by name includes “retinitis pigmentosa”, “Usher syndrome” or the exact name “Bardet-Biedl syndrome”. 151 associations were extracted, with 140 distinct symbols. The core [ORPHA 791](https://www.orpha.net/en/disease/detail/791) it has 89 relationships described as germinal causal, seven with specified function loss and two candidates (CA4 and IDH3A). The classification was preserved. The [article on IDH3A](https://pubmed.ncbi.nlm.nih.gov/28412069/) it presents evidence of causality in families, illustrating the need to confront the base with the primary sources. It's not a curated procedure regardless of the level of validity of each gene. PMID 28442540, quoted for AHI1, was not recovered in EFetch and was not replaced. For RPGR and RP2 the XML validation field is empty.

Orphanet's SwissProt code was linked to [UniProtKB](https://rest.uniprot.org/) to obtain the terms of [Gene Ontology](https://geneontology.org/) concerning process, component and function. There are 131 proteins, 93 in the RP core. The five missing in the nucleus are genes of small RNAs. The terms may be incomplete, inferred or shared by other tissues. The grouping in the 13 modules is editorial. The readings of each module explain the pathway or clinical context and do not intend to validate all genes individually.

The symbol count requires exact correspondence, sensitive to capitals, without adjacent letters or numbers, in the main title of each record of the first search. An article may mention several genes. Homonyms, spellings, old names and absence of the symbol in the title introduce error. Do not use this frequency to estimate prevalence, importance, efficacy or degree of certainty.

Adapted data from Orphanet © 2026, [Orphadata](https://www.orphadata.com/), and [UniProt Consortium](https://www.uniprot.org/help/license), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data of [Gene Ontology](https://geneontology.org/docs/go-citation-policy/) They're attributing to Gene Ontology Consortium. Preserve original assignment. [ClinicalTrials.gov conditions](https://clinicaltrials.gov/about-site/terms-conditions). Local classifications and interpretations are not endorsed by the source bases.

## Play and update

CSVs use UTF-8 with GOOD, comma and quotes when necessary. There are internal lists separated by vertical bar or spaces in the tabs' identifier columns. Import PMIDs and NCTs as text. Some textual fields with interpretable beginning as a formula receive apostrophe. For p values, the initial sign of equality is omitted. Source of each record in URL columns.

In the project directory, with Python 3.10 or later and standard library, check the copy delivered and redo the products derived without network.

```sh
python3 scripts/verify.py
python3 scripts/analyze.py
python3 scripts/dashboard.py
python3 scripts/verify.py
```

For a **new edition**, use a separate folder copy with brother directory `fontes` empty. The collection takes advantage of cache files present in this folder. Don't mix dates. The program uses public services, respects call spacing, and may interrupt if the query exceeds a page or PubMed fails to recover any PMID. Split the windows or investigate the warnings before proceeding.

```sh
python3 scripts/collect.py
python3 scripts/link.py
python3 scripts/index.py
python3 scripts/outcomes.py
python3 scripts/analyze.py
python3 scripts/dashboard.py
```

Automatic update covers the tables collected and crossings. Manually update the selection decisions, charts, groupings, date and totals of the panel, status cited, report and tests for another edition. Apply new retraction checks and references before interpreting revised data. To recreate PDF, print `docs/summary.html` in A4, 100% scale, no additional margins, with backgrounds and no browser header.

**What's missing to extend the coverage.** A complete systematic review would require specific consultations of each gene and synonym, additional bases such as Embase and LILACS, other international records, full reading with legitimate access, duplicate review, bias evaluation and continuous tracking of corrections. No individual genomes, retina images, medical records or raw data from assays were collected.
